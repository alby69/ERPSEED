# Indice Documentazione ERPSEED

> **Entry point unico** per tutta la documentazione del progetto ERPSEED.
>
> **Policy Linguistica**: La documentazione tecnica e di architettura è in italiano (IT). Il manuale utente ([USER_MANUAL.md](USER_MANUAL.md)) è in inglese (EN) per supportare gli utenti aziendali internazionali, in linea con il supporto i18n (EN/IT) della piattaforma.

---

## 📋 Panoramica e Architettura

| Documento | Contenuto | Target |
|-----------|-----------|--------|
| [README.md](../README.md) | Presentazione progetto, features, stack, avvio | Tutti |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architettura di sistema, pattern (CQRS, Multi-Tenant), struttura repository | Sviluppatori |
| [ROADMAP.md](ROADMAP.md) | Roadmap enterprise 2026–2028: consolidamento, sicurezza e piattaforma | Team |
| [TECHNICAL_SPEC_ENTERPRISE.md](TECHNICAL_SPEC_ENTERPRISE.md) | Specifica tecnica, finding e criteri di accettazione per la roadmap enterprise | Sviluppatori / Team |
| [SCAFFOLD_ENGINE_PROPOSAL.md](SCAFFOLD_ENGINE_PROPOSAL.md) | Specifica architetturale e motore "Schema-as-Code" (Fase 6) | Sviluppatori / Team |

## 🚀 Guide Operative

| Documento | Contenuto | Target |
|-----------|-----------|--------|
| [GETTING_STARTED.md](GETTING_STARTED.md) | Guida all'avvio rapido: Docker, setup locale (backend/frontend) e risoluzione problemi | Tutti |
| [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) | Guida per sviluppatori backend: workflow branch Git, creazione moduli, refactoring, testing, debug | Sviluppatori BE |
| [FRONTEND_GUIDE.md](FRONTEND_GUIDE.md) | Guida per sviluppatori frontend: React, Vite, Ant Design, Command Palette, componenti e state management | Sviluppatori FE |
| [USER_MANUAL.md](USER_MANUAL.md) | Manuale utente: concetti chiave, uso delle applicazioni, builder visivo e tutorial | Utenti finali |

## 📡 Riferimento API e Integrazione Agentica

| Documento | Contenuto | Target |
|-----------|-----------|--------|
| [API.md](API.md) | Riferimento completo degli endpoint REST, autenticazione JWT, paginazione, versionamento e Capabilities AgentMesh | Sviluppatori / Integratori |
| [AGENTMESH.md](AGENTMESH.md) | Architettura ERP distribuito agentico, integrazione AgentMesh e manifesto `/capabilities` | Sviluppatori AI / System Architects |

## 📝 Changelog e Tracciamento Modifiche

| Documento | Contenuto | Target |
|-----------|-----------|--------|
| [CHANGELOG.md](../CHANGELOG.md) | Changelog di prodotto e delle release dell'applicazione | Tutti |

## 📐 Piani di Implementazione & Archivio

| Documento | Contenuto | Target |
|-----------|-----------|--------|
| [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) | Piano e stato di avanzamento dei 24 blocchi funzionali ERP | Team / Stakeholder |
| [ARCHIVE/COMPLETED_PHASES.md](ARCHIVE/COMPLETED_PHASES.md) | Archivio storico delle fasi di sviluppo completate (Fasi 0-5) | Maintainers |
| [ARCHIVE/ROADMAP_Q3-Q4_2026.md](ARCHIVE/ROADMAP_Q3-Q4_2026.md) | Roadmap precedente, con obiettivi Q3-Q4 2026 e Fase 6 dichiarati completati | Maintainers |

---

## Mappa delle Dipendenze tra Documenti

```
README.md (root)
└── docs/INDEX.md (Entry Point Unico)
    ├── Panoramica & Architettura
    │   ├── ARCHITECTURE.md
    │   ├── ROADMAP.md
    │   │   └── TECHNICAL_SPEC_ENTERPRISE.md
    │   └── SCAFFOLD_ENGINE_PROPOSAL.md
    ├── Guide Operative
    │   ├── GETTING_STARTED.md
    │   ├── DEVELOPER_GUIDE.md
    │   ├── FRONTEND_GUIDE.md
    │   └── USER_MANUAL.md
    ├── API & AgentMesh
    │   ├── API.md
    │   └── AGENTMESH.md
    └── Piani Esecutivi & Archivio
        ├── IMPLEMENTATION_PLAN.md
        ├── ARCHIVE/COMPLETED_PHASES.md
        └── ARCHIVE/ROADMAP_Q3-Q4_2026.md
```

---

> Ultimo aggiornamento: 9 Dicembre 2026 | [Torna all'Indice](INDEX.md)
