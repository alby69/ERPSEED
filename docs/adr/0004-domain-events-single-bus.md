# ADR 0004 — Eventi di dominio su un unico bus

- **Stato:** accettato (Fase 7.3, blocchi 1–2)
- **Contesto:** SPEC-05, finding F-06/F-10
- **Data:** 2026-12-10

## Contesto

Il backend aveva tre implementazioni concorrenti di `EventBus`:

1. `backend/kernel/event_bus.py` (bus minimale usato dal composition root);
2. `backend/shared/events/event_bus.py` (singleton globale con logging);
3. `backend/core/event_bus.py` (copia del precedente + pubblicazione Redis opzionale).

Inoltre i service API dei moduli `products`, `sales` e `purchases` istanziavano un
`EventBus()` locale, quindi gli eventi di dominio pubblicati dai command handler
non raggiungevano mai i listener registrati sul bus globale. Lo stesso valeva per
`CompositionRoot`, che creava un bus separato da quello dell'applicazione.

## Decisione

1. **Un solo tipo di evento:** `backend.kernel.event_bus.DomainEvent` è l'unico
   envelope. Contiene i metadati richiesti da SPEC-05 (`event_id`, `version`,
   `tenant_id`, `occurred_at`, `correlation_id`, `causation_id`, `actor`) con
   default, così le sottoclassi esistenti che passano solo `event_type` e
   `payload` restano valide.
2. **Un solo bus in-process:** `backend.kernel.event_bus.EventBus` implementa
   subscribe/unsubscribe/publish con isolamento degli errori (un handler che
   fallisce viene loggato e non blocca gli altri).
3. **Un solo singleton:** `backend.shared.events.event_bus.get_event_bus()`
   restituisce l'istanza di processo; `reset_event_bus()` esiste solo per test e
   bootstrap.
4. **Gli shim restano compatibili:** `backend.shared.events.event` e
   `backend.core.event_bus` riesportano il bus canonico. Il Redis pub/sub del
   vecchio `core/event_bus.py` (mai configurato a runtime) viene rimosso: un
   eventuale fan-out Redis diventa un consumer del bus, non un dispatcher
   parallelo.
5. **Wiring:** `create_app`, `CompositionRoot` e i service API di
   `products`/`sales`/`purchases` usano `get_event_bus()`. I test resettano il
   singleton nel teardown per evitare sottoscrizioni duplicate.

## Conseguenze

- Gli eventi pubblicati dai command handler arrivano finalmente ai listener
  globali (`InventoryListener`, `InvoicingListener`, read model).
- Resta un solo punto in cui aggiungere persistenza, outbox o tracing.
- L'outbox transazionale, i consumer (webhook/workflow/audit/cache) e il catalogo
  eventi versionati in `contracts/events/` sono i blocchi successivi della 7.3;
  questo ADR fissa il contratto su cui poggeranno.
- Il bus è sincrono e in-process: la consegna at-least-once e l'idempotenza
  saranno responsabilità dell'outbox e della tabella `processed_event`.

## Outbox transazionale (Fase 7.3, secondo blocco)

### Contesto

Pubblicare sul bus subito dopo la scrittura dello stato non è sufficiente: se il
processo muore tra commit e publish, l'evento va perso; se il publish precede il
commit e il commit fallisce, viene consegnato un evento per uno stato che non
esiste. Inoltre i repository facevano `commit()` al loro interno, quindi il
command handler non aveva un confine transazionale su cui agganciare l'evento.

### Decisione

1. **Modello `outbox_event`** (`backend/modules/outbox`): `id`, `tenant_id`,
   `aggregate`, `event_type`, `event_version`, `payload`, `occurred_at`,
   `published_at`, `correlation_id`, `causation_id`, `actor`. Il payload è JSON;
   `published_at IS NULL` identifica gli eventi da recapitare.
2. **Scrittura nella stessa transazione:** `OutboxService.record(event, aggregate)`
   aggiunge solo la riga alla sessione corrente, senza commit. Il chiamante
   possiede il confine transazionale.
3. **Relay esplicito:** `OutboxService.publish_pending(limit)` pubblica le righe
   non ancora pubblicate sul bus canonico e le marca con `published_at`,
   ottenendo consegna *at-least-once*. Il relay è l'unico punto che parla con il
   bus per conto dell'outbox.
4. **Repository senza commit implicito:** `SalesOrderRepository.create/update/
   delete/confirm/cancel` accettano `commit: bool = True`. Il command handler usa
   `commit=False`, registra gli eventi, esegue un unico `commit()` e poi chiama il
   relay. Su errore fa `rollback()`, quindi stato ed evento spariscono insieme.
5. **Tenant nell'envelope:** se l'evento legacy non valorizza `tenant_id` ma lo
   porta nel payload, `record` lo copia nella colonna per abilitare query e
   partizionamento per tenant.

### Conseguenze

- Sales è il primo flusso migrato; products/purchases restano sul publish diretto
  e vanno portati allo stesso schema nei blocchi successivi.
- Idempotenza dei consumer e tabella `processed_event` non sono ancora
  implementate: il relay può recapitare due volte lo stesso `event_id`, quindi i
  consumer devono essere progettati idempotenti.
- Un job schedulato (o un comando `flask outbox relay`) dovrà chiamare
  periodicamente `publish_pending`; in questa fase il relay è invocato dal
  handler dopo il commit, così i test e il flusso sincrono restano deterministici.
