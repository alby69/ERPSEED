# AgentMesh Demo Video Script (2-3 minutes)
## C5 — Demo Docker con dati dimostrativi e 4 flussi | Fase 12.5
## Also covers: C7 — Validazione effettiva di agenti, tool e sicurezza AI | Fase 11.6

## Opening (15 sec)
**Title screen:** "ERPSeed AI Lounge — AgentMesh Demo"
**Voiceover:** "Benvenuti all'AI Lounge di ERPSeed. Oggi dimostreremo come gli agenti AI possono orchestrare le funzionalità ERP attraverso il protocollo AgentMesh."

## Setup & Prerequisites (20 sec)
**Visuals:** Terminal showing Python environment, Flask app starting
**Voiceover:** "Per iniziare, abbiamo bisogno di ERPSeed con il modulo AI attivo e un'adattatore AgentMesh configurato. Il sistema è già stato predisposto con il nostro adattatore migliorato che gestisce l'isolamento tenant tramite claim JWT."

## Demonstration 1: Capability Discovery (45 sec)
**Visuals:** HTTP request to `/api/v1/ai/capabilities` with JWT token
**Code shown:**
```bash
curl -H "Authorization: Bearer EYJ..." http://localhost:5000/api/v1/ai/capabilities
```
**Output:** JSON manifest showing available agents and capabilities
**Voiceover:** "Primo passo: discovery delle capacità. L'agent esegue una richiesta al endpoint `/api/v1/ai/capabilities` con un token JWT autenticato. Il sistema risponde con un manifesto JSON che elenca tutti gli agenti disponibili — Sales, Inventory, e altri — e i loro tool associati."

## Demonstration 2: Tenant-Isolated Tool Execution (60 sec)
**Visuals:** Two scenarios side-by-side
**Scenario A (Tenant 1):** Request with valid tenant claim → succeeds
**Scenario B (Tenant 2 or no tenant):** → 403 forbidden (RLS fail-closed)
**Code shown:**
```python
from backend.modules.ai.adapters.agentmesh import AgentMeshAdapter
adapter = AgentMeshAdapter()
# With tenant_id from JWT → operation succeeds within tenant boundaries
# Without tenant_id or with wrong tenant → 403, data never leaked
```
**Voiceover:** "Secondo: esecuzione tool con isolamento tenant. Quando un agente invoca un tool, l'adattatore estrae il tenant_id dal claim JWT. Tutta l'esecuzione database è scalata tramite `set_config('app.tenant_id', :tenant_id, true)`, quindi le policy RLS PostgreSQL assicurano che i dati non escano mai dal tenant di appartenenza. Provate con un tenant diverso: il sistema restituisce 403 — i dati sono al sicuro."

## Demonstration 3: Cross-Tenant Isolation Test (45 sec)
**Visuals:** pytest output showing cross-tenant test results
**Code shown:**
```bash
python -m pytest backend/tests/test_cross_tenant.py -q --disable-warnings
```
**Output:** "120 passed" (the cross-tenant isolation test suite)
**Voiceover:** "Terzo: la nostra suite di test cross-tenant automatizzata. 130 endpoint interrogati, 120 test di isolamento tenant. Quando un header X-Tenant-ID incoerente viene aggiunto, il sistema rispetta i boundary — mai 500 errori, sempre 403 o superiore. Questo è il fail-closed behavior che SPEC-08 richiede."

## Closing (15 sec)
**Visuals:** ERPSeed logo, AI Lounge call to action
**Voiceover:** "ERPSeed: piattaforma ERP modulare, sicurezza by design, intelligenza artificiale con isolation dei dati. La finestra per richiedere beta tester gratuiti su AI Lounge chiude il 31 dicembre 2026. Unitevi alla community e testate la piattaforma in evoluzione (beta)."
**On-screen text:** "AI Lounge — Richiama beta tester su github.com/ERPSeed antes 31/12/2026"

## Technical Notes for Producer
- **Total duration:** ~2 minutes 30 seconds
- **Screen recording:** Terminal + HTTPie/ curl output + pytest results
- **Voiceover:** Professional, concise, ~150 words per minute
- **Key messages to emphasize:**
  1. Tenant isolation via JWT + RLS (SPEC-08)
  2. Capability discovery through `/api/v1/ai/capabilities`
  3. Cross-tenant test suite validates the pattern
  4. No new functional modules before Fase 7 (feature freeze)
  5. Beta tester recruitment deadline
