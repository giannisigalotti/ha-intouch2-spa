"""Estrae i registri di una scheda Gecko dai pacchetti generati di geckolib.

Uso:
    python tools/estrai_registri.py inyj 58 57 > registri.json

Legge i moduli <pack>-cfg-<cfg>.py e <pack>-log-<log>.py senza collegarsi
alla spa e stampa un elenco JSON con un elemento per registro.
"""

from __future__ import annotations

import importlib
import json
from pathlib import Path
import re
import sys

from geckolib.const import GeckoConstants

TIPI = {
    GeckoConstants.SPA_PACK_STRUCT_BYTE_TYPE: "byte",
    GeckoConstants.SPA_PACK_STRUCT_WORD_TYPE: "word",
    GeckoConstants.SPA_PACK_STRUCT_TIME_TYPE: "ora",
    GeckoConstants.SPA_PACK_STRUCT_BOOL_TYPE: "bool",
    GeckoConstants.SPA_PACK_STRUCT_ENUM_TYPE: "enum",
}


def tipo(acc: object) -> str:
    """Tipo leggibile; la temperatura è una word con conversione propria."""
    if type(acc).__name__ == "GeckoTempStructAccessor":
        return "temp"
    return TIPI.get(acc.accessor_type, acc.accessor_type)


def carica(pack: str, parte: str, versione: int) -> dict:
    """Restituisce gli accessori di un modulo cfg o log."""
    modulo = importlib.import_module(f"geckolib.driver.packs.{pack}-{parte}-{versione}")
    classe = modulo.GeckoConfigStruct if parte == "cfg" else modulo.GeckoLogStruct
    return classe(None).accessors


def usi_nel_codice(radici: list[Path]) -> dict[str, list[str]]:
    """Per ogni stringa tra virgolette nei sorgenti, i file che la citano."""
    usi: dict[str, set[str]] = {}
    for radice in radici:
        for file in radice.rglob("*.py"):
            if "packs" in file.parts:
                continue
            testo = file.read_text(encoding="utf-8")
            for parola in set(re.findall(r"[\"']([A-Za-z0-9_]+)[\"']", testo)):
                usi.setdefault(parola, set()).add(file.stem)
    return {k: sorted(v) for k, v in usi.items()}


def main() -> None:
    pack, cfg, log = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    base = Path(__file__).resolve().parent.parent
    usi = usi_nel_codice(
        [
            base / "geckolib" / "src" / "geckolib",
            base / "gecko-home-assistant" / "custom_components" / "gecko",
        ]
    )
    righe = []
    for parte, versione in (("cfg", cfg), ("log", log)):
        for chiave, acc in carica(pack, parte, versione).items():
            righe.append(
                {
                    "blocco": parte,
                    "chiave": chiave,
                    "percorso": acc.path,
                    "pos": acc.pos,
                    "lunghezza": acc.length,
                    "tipo": tipo(acc),
                    "bit": acc.bitpos,
                    "valori": acc.items,
                    "accesso": acc.read_write,
                    "usato_da": usi.get(chiave, []),
                }
            )
    json.dump(righe, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
