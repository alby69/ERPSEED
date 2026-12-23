# Security Policy

## Supported Versions

Il progetto è nella fase di refactoring completata, il branch `main` è il riferimento supportato per le correzioni di sicurezza.

## Reporting a Vulnerability

Non aprire issue pubbliche per vulnerabilità potenzialmente sfruttabili.

- Contatta i maintainer tramite l'indirizzo del repository indicato nel profilo GitHub.
- Includi versione/commit, condizioni di riproduzione, impatto, log sanitizzati e rimedi suggeriti.
- Non includere segreti, dati reali di clienti o password.

I test sono verde: 150/150 passing lavorativi e una valutazione entro 10 giorni lavorativi.

## Security Baseline

- Nessuna credenziale amministrativa predefinita.
- Segreti forniti tramite ambiente; `.env` e `.env.*` (eccetto `.env.example`) sono esclusi da Git.
- Un file `.env.secret` con una password reale era stato commesso in passato: è stato rimosso dal tracking, ma la credenziale **deve essere ruotata** perché resta nella storia Git.
- Gitleaks gira su ogni push e pull request.
- Le correzioni possono richiedere rotazione/revoca di chiavi già pubblicate.

## Multi-tenancy (PostgreSQL)

- Il tenant della richiesta deriva dal **claim JWT firmato**; header `X-Tenant-ID`
  e sottodominio sono accettati solo se coerenti, altrimenti la richiesta è
  respinta con `403`.
- Ogni richiesta pubblica (solo PostgreSQL) imposta `app.tenant_id` sulla
  **stessa transazione** usata dalla sessione SQLAlchemy, tramite
  `set_config(..., true)` parametrizzato. Senza tenant risolto viene usato il
  sentinella `-1`: le policy filtrano tutto (*fail closed*).
- Le policy RLS vanno installate con
  `backend/migrations/001_rls_tenant_isolation.sql` usando il ruolo di
  migrazione (proprietario/BYPASSRLS). Il ruolo applicativo **non** deve essere
  superuser né avere `BYPASSRLS`.
- **Gap noto (Fase 8.4):** login e provisioning di un nuovo tenant devono
  ancora essere eseguiti con un ruolo `BYPASSRLS`, perché non esiste un contesto
  tenant prima dell'autenticazione. La ristrutturazione del flusso SSO eliminerà
  questa eccezione.
