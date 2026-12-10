# Frontend Developer Guide

## Stack

- **Framework:** React 19 + Vite
- **UI:** Ant Design (`antd`); optional Bootstrap legacy, prefer Ant Design `Flex`, `Space`, `Row`, `Col` for new code
- **Charting:** `@ant-design/charts` (standard); adapters e chart libraries esistenti non vanno aggiunte senza necessità
- **State:** React Context + hooks + Zustand + TanStack Query
- **Forms:** React Hook Form + Zod + `@hookform/resolvers`; validazione server obbligatoria
- **API:** `apiFetch`, TanStack Query, JWT
- **i18n:** `react-i18next`, `it/translation.json`, `en/translation.json`

## Avvio

```bash
cd frontend
npm install
npm run dev
```

`VITE_API_URL` base backend, default `http://localhost:5000`. Sono usate anche `VITE_API_BASE_URL` / `VITE_BACKEND_URL` in punti specifici; per nuovo codice preferire `VITE_API_URL`. Non inserire segreti con prefisso `VITE_`, vengono esposti al client.

Scripts: `npm run dev`, `npm run build`, `npm run lint`, `npm run test:run`, `npm run test:e2e`, `npm run preview`, `npm run generate:api`. E2E Playwright va dalla radice `frontend`, non da `frontend/src`.

## Struttura

```text
frontend/src/
├── assets/
├── components/
│   ├── archetypes/      # FormArchetype, TableArchetype, GridArchetype
│   ├── charts/          # adapter charting
│   ├── core/            # CommandPalette, ComponentRenderer, ArchetypeRegistry, InlineEditableTable...
│   ├── ui/              # KanbanView, PivotTable, ContextualDrawer, KnowledgeDrawer...
│   ├── workflow/
│   └── ...              # GenericCrudPage, DataTable, Sidebar, AppHeader
├── context/
├── hooks/               # useCommandPalette, useColumnManager, useResponsive, useCrudData
├── lib/                  # shim legacy; CashRec canonico @erpseed/cashrec
├── locales/
├── pages/               # 50+ pagine ERP, VisualBuilder, CashRec...
├── stores/
├── theme/tokens.js
├── App.jsx
├── ProjectLayout.jsx
└── utils.js             # apiFetch + formattatori
```

Design tokens `frontend/src/theme/tokens.js` + `ConfigProvider`. **Non** duplicare palette/spacing/radius ad hoc in nuovi componenti. Nuovi componenti React seguono pattern esistenti; props esplicite; accessibilità keyboard + ARIA + contrasti; label i18n. **Nessuna logica di dominio nel frontend** per rendering/totali quando backend offre calcolo; totali documento Fase 7.5 sono backend + rendering; CashRec vive nel pacchetto `@erpseed/cashrec`.

## Componenti e UX

### Contestuali
- `KanbanView`: colonne trascinabili/raggruppate per stati
- `PivotTable`: aggregazioni dinamiche
- `ContextualDrawer`: inspezione/modifica entità collegate
- `KnowledgeDrawer`: aiuto contestuale, `?` in `AppHeader`
- `InlineEditableTable`: righe ordine/preventivo, sconti, imponibile, IVA, totale
- `ProductLookupInput`: prodotto debounced, SKU, barcode, prezzi listino

**Decisione documentale:** `InlineEditableTable` è in `frontend/src/components/ui`, non `components/core`. **Calcolo totali** Fase 7.5 va backend `/api/v1/documents/preview-totals`, non nuove formule in tabella.

### Field-Level RBAC e colonne
`GenericCrudPage` interroga `/api/v1/users/permissions`, `hidden_fields`, permessi ruolo; nasconde/maschera colonne e campi. **Nascondersi nel client non sostituisce** autorizzazione server. `ColumnSettingsButton` / `useColumnManager` per colonne; preferenze local storage; reset.

### Command Palette
`components/core/CommandPalette.jsx`, `useCommandPalette`; `Ctrl+K` / `Cmd+K`; ricerca `/api/v1/global/search?q=`, pagine e record, navigazione. Shortcut `Ctrl+S` / `Cmd+S`, `Esc`. Non registrare shortcut duplicati nelle pagine.

## Responsive
`useResponsive()` breakpoint `lg` `992px`. `GenericCrudPage` rende `Card` espandibili + skeleton quando `isMobile`. Sidebar `ProjectLayout` breakpoint `lg`. Testare desktop + mobile + keyboard.

## Testing
- Unit/component Vitest + React Testing Library `npm run test:run`
- Test file `__tests__`, accanto componenti o progetto per covention esistente
- E2E Playwright `npm run test:e2e`
- Full backend checks in [DEVELOPER_GUIDE](DEVELOPER_GUIDE.md#testing)
- Regressioni i18n, permessi, empty/error/loading, responsive
- Non testare solo rendering snapshot; testare comportamento richiesto
- Verifica `git diff`, non includere cambi `backend/openapi.json` generati senza scope

---

> [Indice](INDEX.md) · [API](API.md) · [Changelog](../CHANGELOG.md)
