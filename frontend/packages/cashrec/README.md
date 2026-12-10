# @erpseed/cashrec

Pacchetto autonomo CashRec estratto da ERPSeed. Contiene engine di riconciliazione, parser, storico, report Excel, configurazioni e web worker. Nessuna dipendenza da Flask, Frontend ERPSeed o route applicative.

```js
import { JSReconciliationEngine, JSExcelReporter } from '@erpseed/cashrec';
```

Subpath: `@erpseed/cashrec/config`, `/engine`, `/history`, `/parser`, `/reporter`, `/worker`.
