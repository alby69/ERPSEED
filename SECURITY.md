# Security Policy

## Supported Versions

Durante la fase Enterprise, il branch `main` è il riferimento supportato per le correzioni di sicurezza.

## Reporting a Vulnerability

Non aprire issue pubbliche per vulnerabilità potenzialmente sfruttabili.

- Contatta i maintainer tramite l'indirizzo del repository indicato nel profilo GitHub.
- Includi versione/commit, condizioni di riproduzione, impatto, log sanitizzati e rimedi suggeriti.
- Non includere segreti, dati reali di clienti o password.

Il progetto fornirà un riscontro entro 5 giorni lavorativi e una valutazione entro 10 giorni lavorativi.

## Security Baseline

- Nessuna credenziale amministrativa predefinita.
- Segreti forniti tramite ambiente; `.env` è escluso da Git.
- Gitleaks gira su ogni push e pull request.
- Le correzioni possono richiedere rotazione/revoca di chiavi già pubblicate.
