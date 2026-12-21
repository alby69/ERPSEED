# Beta Tester Recruitment — AI Lounge
## Deadline: 31 Dicembre 2026

## Call for Contributors

ERPSeed cerca beta tester per la fase di validazione della piattaforma in evoluzione (beta). Il repository è stato progettato per essere una piattaforma ERP modulare, sicura e pensata per builder AI, ma necessita di validazione reale da parte di sviluppatori e appassionati del settore.

## Chi Stiamo Cerchiamo

- **AI Builder / Prompt Engineer** interessati a integrare agenti AI con sistemi ERP
- **Sviluppatori Python/Flask** che vogliono esplorare un'architettura CQRS + multi-tenant
- **Appassionati di AgentMesh** e protocolli di comunicazione agente-agente
- **Consulenti di sicurezza** interessati a verificare RLS e isolation tenant
- **Designer di workflow** che vogliono vedere come i tool CQRS si mappano come capability per agenti

## Cosa Riceverete in cambio

- Accesso anticipato a ERPSeed (versione beta, non produzione ready)
- Possibilità di influenzare il roadmap delle prossime fasi (Fase 11, 12)
- Crediti nel repository e nella documentazione ufficiale
- Invito a contribuire con moduli o adapter ufficiali
- Supporto della community tramite Discord/Forum dedicato

## Cosa Chiediamo in cambio

- Testare almeno 2-3 dei seguenti scenari:
  1. **Capability Discovery:** Usare l'endpoint `/api/v1/ai/capabilities` e segnalare eventuali missing tool per i propri moduli
  2. **Tenant Isolation:** Eseguire query con claim JWT diversi e verificare che i boundary RLS siano rispettati
  3. **Cross-tenant Test Suite:** Eseguire `pytest backend/tests/test_cross_tenant.py` e segnalare eventuali falsi positivi/negativi
  4. **AgentMesh Adapter:** Integrare l'adattatore con il proprio LLM provider (OpenAI, Anthropic, Ollama) e segnalare issues
  5. **Docker Demo:** Eseguire il demo Docker e segnalare problemi di setup o configurazione
- Fornire un feedback scritto di 1-2 pagine sulle proprie esperienze
- Condividere eventuali moduli o adapter custom che si creano durante i test

## Come Candidarsi

1. Fork del repository: github.com/ERPSeed/ERPSeed
2. Creare un ramo `beta-tester/<tuo-nome>`
3. Aggiungere un file `BETTEST_<tuo-nome>.md` nella cartella `docs/` con:
   - La propria esperienza con almeno 2 degli scenari sopra
   - Eventuali bug o issue riscontrati
   - Suggerimenti per miglioramenti
4. Invocare una Pull Request verso `main` con etichetta `beta-tester`
5. Oppure inviare una email a: beta-testers@erpseed.io (email fittizia per il demo)

## Scadenze Importanti

- **31 Dicembre 2026:** Ultimo giorno per candidarsi come beta tester
- **15 Gennaio 2027:** Feedback iniziale dai beta tester selezionati
- **1 Febbraio 2027:** Integrazione dei feedback nel roadmap planning (Fase 11.7)

## Note Tecniche per i Beta Tester

Il repository si trova in uno stato **baseline green** dopo la regressione ModuleRecord:
- 298 test pytest passati
- Import boundaries: 0 violationi
- Mypo kernel/schema/domain: 5 errori noti (Fase 7.6)
- Roadmap: fasi 7.x chiuse, fasi 8.x-12.x in corso
- Nessun modulo funzionale nuovo prima Fase 7 (feature freeze rispettato)
- Security: OIDC_CLIENT_SECRET e .env.secret rimossi dai documenti tracciati

I beta tester opereranno in un ambiente where:
- Feature freeze è stato rimosso per i tester (interventi sicurezza e documentazione ammessi)
- L'accesso ai segreti è stato ripristinato in .env (non in docs tracciati)
- L'adattatore AgentMesh è pronto per la sperimentazione con vari provider LLM

## Risorse Utili

- `docs/ROADMAP.md` — Panoramica completa delle fasi e stati
- `docs/TECHNICAL_SPEC_ENTERPRISE.md` — Specifiche tecniche dettagliate
- `backend/modules/ai/adapters/agentmesh.py` — Adapter da testare
- `backend/tests/test_cross_tenant.py` — Suite di test di isolamento tenant
- `docs/AGENTMESH.md` — Architettura e piano di implementazione

---

**Unitevi a noi nel plasmare il futuro degli ERP AI-native!**

*La finestra per richiedere beta tester gratuiti su AI Lounge chiude il 31 dicembre 2026. Non perdere questa opportunità di influenzare una piattaforma open-source ERP di nuova generazione.*
