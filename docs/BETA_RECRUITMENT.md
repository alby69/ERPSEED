# Beta Recruitment — AI Lounge (Deadline: 31 Dicembre 2026)

> **Obiettivo**: Raccogliere 5-10 beta tester per la validazione della piattaforma ERPSEED in fase beta, focalizzati su builder AI, multi-tenancy e AgentMesh integration.
>
> **Finestra aperta**: fino al **31 dicembre 2026** (circa 10 giorni rimanenti).
> **Risultato atteso**: Feedback su capability, isolamento tenant, adapter integrazione e demo Docker che influenzeranno il roadmap planning Fase 11.7.

---

## Chi Stiamo Cercando

Cerchiamo candidati con background diversi per coprire i seguenti ruoli:

| Ruolo | Descrizione | Interesse Principale |
|-------|-------------|----------------------|
| **AI Builder / Prompt Engineer** | Integrare agenti AI con sistemi ERP, creare prompt efficaci per workflow contabili | Capability discovery, tool gap analysis |
| **Sviluppatori Python/Flask** | Esplorare l'architettura CQRS + multi-tenant, testare endpoint API | Tenant isolation, cross-tenant test suite |
| **Appassionati di AgentMesh** | Integrazione adapter con LLM provider (OpenAI, Anthropic, Ollama) | AgentMesh adapter testing, capability execution |
| **Consulenti di Sicurezza** | Verificare RLS policies, isolation tenant, sicurezza OIDC | RLS validation, security audit, vulnerability testing |
| **Designer di Workflow** | Visualizzare come tool CQRS si mappano come capability agenti | UI/UX feedback, workflow mapping, capability gaps |

**Competenze minime richieste**:
- Familiarità con Python 3.12 e Flask/FastAPI
- Comprensione base di JWT, OIDC, Keycloak
- Esperienza con Docker e containerized application
- Interesse per l'open-source e l'architettura modulare

---

## Cosa Riceveranno in cambio

| Benefit | Descrizione |
|---------|-------------|
| **Accesso anticipato** | Versione beta non-production della piattaforma ERPSEED |
| **Influenza sul roadmap** | Possibilità di richiedere feature o cambiamenti per le prossime fasi (Fase 11, 12) |
| **Crediti nel repository** | Nome nella sezione "Beta Testers" di ROADMAP.md e CHANGELOG.md |
| **Contributo ufficiale** | Invito a contribuire con moduli o adapter ufficiali nel progetto |
| **Supporto community** | Accesso a Discord/Forum dedicato per beta tester |
| **Certificato di partecipazione** | Riconoscimento formale al termine del programma |

---

## Cosa Chiediamo in cambio

I beta tester sono tenuti a testare almeno **2-3** degli scenari seguenti e fornire un feedback scritto di 1-2 pagine:

### Scenari di Test

1. **Capability Discovery**
   - Usare l'endpoint `/api/v1/ai/capabilities` (o equivalente)
   - Segnalare eventuali missing tool per i propri moduli
   - Documentare quali capability sono critical vs nice-to-have

2. **Tenant Isolation**
   - Eseguire query con claim JWT diversi (tenant_id diversi)
   - Verificare che i boundary RLS siano rispettati
   - Confutare che un tenant non possa accedere ai dati di un altro tenant
   - Segnalare eventuali bypass o vulnerabilità

3. **Cross-tenant Test Suite**
   - Eseguire `pytest backend/tests/test_cross_tenant.py`
   - Segnalare falsi positivi/negativi nei test di isolamento
   - Proporre nuovi test per endpoint mancanti

4. **AgentMesh Adapter**
   - Integrare l'adattatore con il proprio LLM provider (OpenAI, Anthropic, Ollama, locale)
   - Testare l'esecuzione di capability through the adapter
   - Segnalare issues, performance bottlenecks, missing features

5. **Docker Demo**
   - Eseguire `docker-compose up` e verificare l'avvio in < 10 minuti
   - Testare i 4 flussi guidati: Ordine Cliente → Movimento Magazzino → Registrazione Contabile → Report AI
   - Segnalare problemi di setup, configurazione, dipendenze

### Formato Feedback Atteso

- **Lunghezza**: 1-2 pagine (circa 800-1500 parole)
- **Struttura**:
  1. Panoramica dell'esperienza complessiva
  2. Risultati per ciascun scenario testato (pass/fail, note dettagliate)
  3. Bug riscontrati o issue segnalate
  4. Suggerimenti per miglioramenti o feature richieste
  5. Punteggio complessivo e raccomandazione (provare/non provare in produzione)

---

## Come Candidarsi

### Procedura di Candidatura

1. **Fork del repository**:
   - Vai su github.com/ERPSeed/ERPSeed
   - Clicca "Fork" in alto a destra

2. **Creare un ramo**:
   ```bash
   git checkout -b beta-tester/<tuo-nome>
   ```

3. **Aggiungere file di candidatura**:
   - Creare un file `docs/BETTEST_<tuo-nome>.md` nella cartella `docs/`
   - Il file deve contenere:
     - Il proprio ruolo/candidatura tipo (es. "AI Builder - Prompt Engineer")
     - Almeno 2 degli scenari sopra che si intende testare
     - Breve descrizione dell'esperienza pregressa con ERP, AI, o sistemi simili

4. **Inviare la candidatura**:
   - **Opzione A**: Creare una Pull Request verso `main` con etichetta `beta-tester`
   - **Opzione B**: Commentare questa issue (`docs/BETA_RECRUITMENT.md` o issue correlata) con le proprie informazioni
   - **Opzione C**: Inviare una email a beta-testers@erpseed.io (email di contatto fittizia per il demo)

### Selezione dei Candidati

- Il team di ERPSeed recensierà tutte le candidature entro **15 gennaio 2027**
- I candidati selezionati saranno contattati via email o issue commenti
- Verrà richiesto di firmare un breve accordo di contribuzione (open-source, non NDA)
- Ai candidati selezionati sarà fornito:
  - Accesso al repository privato beta
  - Set di fixture di test e dati di esempio
  - Credenziali per ambienti di test (Keycloak test client, PostgreSQL CI)
  - Guida alle procedure di test e reporting

---

## Scadenze Importanti

| Data | Evento |
|------|--------|
| **31 Dicembre 2026** | Ultimo giorno per candidarsi come beta tester |
| **15 Gennaio 2027** | Fine fase di selezione, candidati notificati |
| **1 Febbraio 2027** | Integrazione dei feedback nel roadmap planning (Fase 11.7) |
| **1 Marzo 2027** | Primo rilascio beta feedback integrato (pianificazione Fase 11.8) |

---

## Risorse Utili

| Risorsa | Descrizione | Link |
|---------|-------------|------|
| **Roadmap Complete** | Panoramica di tutte le fasi e stati attuali | `docs/ROADMAP.md` |
| **Specifiche Tecniche** | Specifiche dettagliate dell'architettura enterprise | `docs/TECHNICAL_SPEC_ENTERPRISE.md` |
| **AgentMesh Adapter** | Adapter da testare per l'integrazione con LLM provider | `backend/modules/ai/adapters/agentmesh.py` |
| **Cross-tenant Tests** | Suite di 130 test per l'isolamento tenant | `backend/tests/test_cross_tenant.py` |
| **Architettura** | Documento di architettura completa del sistema | `docs/ARCHITECTURE.md` |
| **Guida Sviluppatore** | Guida per sviluppatori e contributi | `docs/DEVELOPER_GUIDE.md` |
| **Manuale Utente** | Manuale per l'installazione e uso base | `docs/USER_MANUAL.md` |
| **Change Log** | Cronologia dei cambiamenti e release | `CHANGELOG.md` |

---

## Domande Frequenti (FAQ)

### Chi può candidarsi?
Chiunque abbia interesse per ERP, architettura modulare, AI integration o multi-tenancy. Non è richiesta esperienza pregressa con ERPSEED specificamente, ma una comprensione base degli stack tecnologici usati (Python, Flask, PostgreSQL, Docker).

### C'è un compenso?
No, è un programma di beta testing gratuito per contribuire allo sviluppo di ERPSEED. I candidati selezionati ricevono accesso anticipato, crediti nel repository e opportunità di contribuire con feature ufficiali.

### Quanto tempo richiede il test?
Si stima circa **10-15 ore** totali distribuite su 2-3 settimane, a seconda di quanti scenari si decide di testare. L'obiettivo è adattarsi agli orari dei candidati.

### Cosa succede dopo la scadenza del 31/12/2026?
Dopo la chiusura della finestra di candidatura, il team avverrà 4-6 settimane per analizzare i feedback, selezionare i tester e integrare i commenti nel roadmap. I candidati non selezionati riceveranno comunque un ringraziamento formale nella sezione "Beta Testers" del CHANGELOG.

### È possibile candidarsi dopo il 31/12/2026?
La finestra formale chiude il 31/12/2026, ma le candidature pervenute entro quella data saranno valutate. Candidature successive potranno essere prese in considerazione per programmi beta futuri (Fase 12+), a discrezione del team.

---

## Contatto

Per domande sul programma di beta testing, modifiche alla candidatura o assistenza tecnica:

- **Issue GitHub**: Commentare `docs/BETA_RECRUITMENT.md` o aprire una nuova issue con tag `beta-tester`
- **Email**: beta-testers@erpseed.io (fittizia per il demo, usare il sistema issue per comunicazioni ufficiali)
- **Discord**: Canale `#beta-recruitment` (se disponibile, altrimenti tramite issue GitHub)

---
*Questo documento fa parte della roadmap ERPSEED e verrà aggiornato regolarmente fino alla scadenza del 31 dicembre 2026. Ultimo aggiornamento: 21 dicembre 2026.*