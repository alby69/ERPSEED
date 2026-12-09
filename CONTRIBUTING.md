# Contributing to ERPSEED

## Before Starting

- Leggi `docs/ROADMAP.md`, `docs/TECHNICAL_SPEC_ENTERPRISE.md` e `docs/DEVELOPER_GUIDE.md`.
- Rispetta il feature freeze fino al termine della Fase 7.
- Non introdurre un secondo bus eventi, generatore schema o meccanismo di plugin.

## Workflow

1. Crea una branch dal branch `main`.
2. Aggiungi prima un test che riproduca il comportamento richiesto.
3. Mantieni le modifiche piccole e coerenti con la struttura esistente.
4. Esegui i test mirati e i controlli architetturali pertinenti.
5. Apri una pull request con impatto, test e rischi.

## Security

Non aprire issue pubbliche per vulnerabilità. Usa `SECURITY.md`.

## Validation

```bash
python scripts/check_import_boundaries.py
python -m pytest -q backend/tests/test_bootstrap_admin.py
```
