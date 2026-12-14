"""
Modelli archetipici per ERPE.

Questi sono i mattoncini base del sistema:
- Soggetto: entità anagrafica principale
- Ruolo: ruoli che un soggetto può avere (cliente, fornitore, etc.)
- Indirizzo: informazioni geografiche
- Contatto: canali di contatto
"""

from .comune import Comune
from .contatto import Contatto, SoggettoContatto
from .indirizzo import Indirizzo, SoggettoIndirizzo, Via
from .ruolo import Ruolo, SoggettoRuolo
from .soggetto import Soggetto

__all__ = [
    "Soggetto",
    "Ruolo",
    "SoggettoRuolo",
    "Indirizzo",
    "SoggettoIndirizzo",
    "Via",
    "Comune",
    "Contatto",
    "SoggettoContatto",
]
