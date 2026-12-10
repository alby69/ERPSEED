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
- L'outbox transazionale, i consumer (webhook/workflow/audit/cache + read_model /
  sales), il relay schedulato e il catalogo eventi versionati in
  `contracts/events/` sono completi nei blocchi successivi; questo ADR contiene
  le decisioni.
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

- Sales è stato il primo flusso migrato; anche products/purchases/tax usano ora
  eventi + outbox. Il relay resta esplicito (invocato dal handler dopo il
  commit in questa fase; `flask outbox-relay` per la schedulazione periodica).
- La tabella `processed_event`, la consegna at-least-once e l'idempotenza per
  consumer sono trattate nel blocco 3.
- In questa fase il relay è invocato dal handler dopo il commit per i test e il
  flusso sincrono; periodicamente va chiamato `publish_pending`. CLI e
  schedulazione sono nel blocco 5.

### Consumer unificati + `processed_event` (Fase 7.3, terzo blocco)

#### Contesto

`trigger_webhook`, `webhook_triggers`, `WebhookService.trigger_event` e
`WorkflowService.trigger_event` costituivano percorsi paralleli che chiamavano
direttamente webhook e workflow; `WebhookService.trigger_event` ripubblicava
`webhook.triggered` e `WorkflowService.trigger_event` ripubblicava l'evento sul
bus (con `metadata`, che `DomainEvent` non accetta, silenziato da `except`). I
consumer webhook/workflow non ricevevano eventi pubblicati dal resto dell'app,
audit e invalidazione cache non erano collegati. Con consegna at-least-once
dell'outbox serve idempotenza per consumer.

#### Decisione

1. **Un solo percorso di emissione:** `trigger_webhook` (sia
   `backend.core.events.triggers` sia `backend.webhook_triggers` sia il helper
   in `backend.core.services.webhook_service`, che chiamava solo webhook) pubblica
   solo `DomainEvent(event_type=event, payload=data or {})` sul bus canonico.
   `backend.webhook_triggers` usava `from ..webhook_service` /
   `from ..workflow_service`, inesistenti, mascherati da `except`.
   Nessun altro chiama `WebhookService.trigger_event` o
   `WorkflowService.trigger_event` per conto del producer.
2. **I consumer sono solo consumer:** `WebhookService.trigger_event` non
   ripubblica eventi; `WorkflowService.trigger_event` non ripubblica eventi.
3. **Quattro consumer built-in registrati su `"*"`** da `register_core_consumers`
   in `create_app` (`backend/modules/outbox/application/consumers.py`):
   - `webhook`: `WebhookService.trigger_event(event_type, payload, async_mode=True)`;
   - `workflow`: `WorkflowService.trigger_event(event_type, payload, projectId=...)`
     (da `projectId`/`project_id` nel payload);
   - `audit`: scrive `AuditLog` (action da suffisso evento, resource type/id,
     tenant e actor dall'envelope/payload; eventi senza tenant vengono saltati
     per rispettare `audit_logs.tenant_id` non-null e FK `tenants.id`);
   - `cache`: invalidazione totale `cache.clear()`.
   Nessun consumer fa `event_bus.publish` dell'evento ricevuto, evitando loop.
4. **Bus con wildcard:** `EventBus` invoca, oltre ai sottoscrittori di
   `event_type`, i sottoscrittori registrati su `"*"`, con isolamento errori
   già in vigore.
5. **Tabella `processed_event`:** `event_id`, `consumer`, `processed_at`,
   `event_type`, `tenant_id`; unicità `(event_id, consumer)`. `run_once(consumer,
   event, handler)` salta gli eventi già processati da quel consumer, scrive il
   marker solo a handler completato, gestisce insert concorrenti via vincolo
   unico. Eventi senza `event_id` vengono processati senza marker. Le colonne
   restano minime: id, consumer, event_id, processed_at + tracing opzionale.
6. **Rimozione di trigger paralleli:** `async_mode` resta accettato per
   compatibilità ma non apre percorsi fuori dal bus; `trigger_webhook` perde le
   chiamate dirette a webhook/workflow.

#### Conseguenze

- Consumer idempotenti per contratto; i consumer esistenti (`read_model`,
  `sales_inventory`, `sales_invoicing`, webhook, workflow, audit, cache) sono
  avvolti in `run_once`. `sales_inventory` / `sales_invoicing` restano
  sottoscritti agli eventi specifici; gli altri su `"*"`.
- Gli eventi senza tenant non generano righe di audit con tenant inventato;
  `AUDIT_TENANTLESS_EVENTS=skip` (default, warning + skip) o `reject`
  (fallimento senza marker processed). `audit_logs.tenant_id` resta non-null/FK.
- Side effects dei consumer (delivery webhook, esecuzione workflow, audit)
  precedono la scrittura del marker: se il commit del marker fallisce, l'evento
  può essere riconsegnato; la consegna resta at-least-once e i consumer devono
  essere idempotenti. Effetti interni parziali di webhook/workflow richiedono
  review dedicata nei blocchi successivi.
- Bug preesistente corretto: `DomainEvent` non ha `metadata`.
