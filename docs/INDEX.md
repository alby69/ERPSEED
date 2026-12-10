# Indice Documentazione ERPSEED

> **Entry point unico** per documentazione, architettura, sviluppo, uso, API, roadmap e contratti.
>
> **Lingua:** documentazione tecnica e architettura in italiano; [USER_MANUAL](USER_MANUAL.md) in inglese per utenti internazionali. **Stato:** Fase 7.3 completata; Fase 7.4+ in [ROADMAP](ROADMAP.md); stato verificato in [CHANGELOG](../CHANGELOG.md).

## Scegli il percorso

| Obiettivo | Percorso |
|-----------|----------|
| Usare ERPSeed | [Guida rapida](GETTING_STARTED.md) → [Manuale utente](USER_MANUAL.md) |
| Sviluppare backend | [Guida sviluppatore](DEVELOPER_GUIDE.md) → [Architettura](ARCHITECTURE.md) → [API](API.md) |
| Sviluppare frontend | [Frontend](FRONTEND_GUIDE.md) → [API](API.md) |
| Creare un modulo | [Scaffold + CQRS](DEVELOPER_GUIDE.md#creare-un-nuovo-modulo-e-scaffolding) → [Layout](ARCHITECTURE.md#layout-moduli) |
| Lavorare sugli eventi | [Eventi](ARCHITECTURE.md#comunicazione-tra-moduli) → [ADR 0004](adr/0004-domain-events-single-bus.md) → `../contracts/events/README.md` |
| Integrare AI / AgentMesh | [AgentMesh](AGENTMESH.md) → [Capabilities](API.md#capabilities-agentmesh-apiv1aicapabilities) |
| Integrare API esterne | [API Reference](API.md) → [Webhooks](API.md#webhooks-webhooks) → [Workflows](API.md#workflows-workflows) |
| Capire roadmap e decisioni | [Roadmap](ROADMAP.md) → [Specifica enterprise](TECHNICAL_SPEC_ENTERPRISE.md) → [ADR](adr) |

## Panoramica e architettura

- [README root](../README.md): progetto, quick start, feature, stack
- [ARCHITECTURE.md](ARCHITECTURE.md): backend/frontend, confini, CQRS, eventi, sicurezza, event bus
- [ROADMAP.md](ROADMAP.md): Fase 7+, stato attuale, prossimi blocchi, criteri
- [TECHNICAL_SPEC_ENTERPRISE.md](TECHNICAL_SPEC_ENTERPRISE.md): specifiche `SPEC-xx`, finding `F-xx`, contratti, acceptance, baseline originale e stato corrente
- [SCAFFOLD_ENGINE_PROPOSAL.md](SCAFFOLD_ENGINE_PROPOSAL.md): Fase 6 scaffolding, stato e riferimenti; **non** sostituisce la Fase 7.4 fonte schema unica

## Guide operative

- [GETTING_STARTED.md](GETTING_STARTED.md): Docker, locale, `.env`, database, test, troubleshooting
- [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md): Git, convenzioni, moduli, CQRS, testing, migration, pattern
- [FRONTEND_GUIDE.md](FRONTEND_GUIDE.md): React, componenti, form, RBAC, responsive, testing
- [USER_MANUAL.md](USER_MANUAL.md): concetti, builder, wizard, AI, moduli ERP, utility

## API e integrazione

- [API.md](API.md): auth, users, projects, dynamic API, builder, sales, webhook, workflow, AI, ERP, errori, pagination, versioning
- [AGENTMESH.md](AGENTMESH.md): capability, command/query, Mesh, governance, stato
- `../backend/openapi.json`: OpenAPI generato; Swagger `http://localhost:5000/swagger-ui`

## Contratti eventi versionati

- [Contratti eventi](../contracts/events/README.md)
- Schema per evento: `../contracts/events/<event_type>@1.json`
- [Test di contratto](../backend/tests/test_event_contracts.py)
- [ADR 0004](adr/0004-domain-events-single-bus.md): bus unico, envelope, outbox, `processed_event`, consumer, policy tenant

## Changelog

- [CHANGELOG root](../CHANGELOG.md): Keep a Changelog; **non** duplicare qui lo storico
- `git log`: commit e dettaglio implementazione

## Architetture Decision Records (ADR)

[docs/adr/](adr) contiene decisioni accettate. Attualmente:
- [ADR 0003 — Fonte unica dello schema](adr/0003-schema-fonte-unica.md)
- [ADR 0004 — Eventi di dominio su un unico bus + outbox + consumer](adr/0004-domain-events-single-bus.md)

Per aggiungere ADR: contesto, decisione, alternative, conseguenze, verifica; numero progressivo; aggiornare questo indice quando la navigazione cambia.

## Audit e archivio (non documentazione corrente)

- [audit/AUDIT_BASELINE.md](audit/AUDIT_BASELINE.md): baseline Fase 7.0, **storica**; metriche correnti in verifiche commit / ROADMAP
- `audit/IMPORT_BOUNDARY_BASELINE.json`: baseline macchina per controllo confini (oggi `0` violazioni)
- [ARCHIVE/COMPLETED_PHASES.md](ARCHIVE/COMPLETED_PHASES.md): Fasi 0-5
- [ARCHIVE/ROADMAP_Q3-Q4_2026.md](ARCHIVE/ROADMAP_Q3-Q4_2026.md): roadmap Q3-Q4 2026 + Fase 6 dichiarata, da intendersi storica
- [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md): **stato funzionale dei 24 blocchi ERP**, separato dalla roadmap enterprise; non seconda roadmap attiva

## Mappa documenti

```text
README.md
└── docs/INDEX.md
    ├── Guida / Avvio      → GETTING_STARTED
    ├── Architettura       → ARCHITECTURE · ADR · contracts/events
    ├── Roadmap            → ROADMAP · TECHNICAL_SPEC_ENTERPRISE · IMPLEMENTATION_PLAN
    ├── Sviluppo           → DEVELOPER_GUIDE · FRONTEND_GUIDE · SCAFFOLD_ENGINE_PROPOSAL
    ├── Uso                → USER_MANUAL
    ├── API / AI           → API · AGENTMESH
    └── Archivio / Audit   → ARCHIVE · audit
```

---

> Ultimo aggiornamento: 10 Dicembre 2026 · [README root](../README.md) · [Changelog](../CHANGELOG.md)
