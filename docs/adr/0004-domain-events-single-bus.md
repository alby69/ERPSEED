# ADR 0004 — Eventi di dominio su un unico bus

- **Stato:** accettato (Fase 7.3, primo blocco)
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
