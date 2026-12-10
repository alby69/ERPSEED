# Contratti eventi versionati

Ogni evento di dominio pubblico ha un file `<event_type>@<version>.json` con uno
schema JSON per il `payload`, i metadati `x-event-type`, `x-event-version` e il
campo `version` dell'envelope. Gli envelope condividono i campi SPEC-05:
`id`, `type`, `version`, `tenant_id`, `occurred_at`, `correlation_id`,
`causation_id`, `actor`, `payload`.

Breaking change = nuovo file `<event_type>@<version+1>.json` e `version`
aggiornato sull'evento; i contratti `@1` restano per un periodo di coesistenza.
Addizioni opzionali compatibili restano sullo stesso `@1`; `additionalProperties`
resta `true` salvo contratti con whitelist esplicita.

I test in `backend/tests/test_event_contracts.py` verificano:
- validità strutturale JSON Schema e versioning per contratto;
- presenza di un contratto `@1` per ogni event type statico pubblicato;
- payload prodotti dai domini che validano contro lo schema.
