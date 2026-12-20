"""Genera la tabella Markdown dei registri a partire dal JSON di estrai_registri.py.

Uso:
    python tools/tabella_registri.py tools/registri_inyj_58_57.json > docs/registri_inyj_v40.md
"""

from __future__ import annotations

import json
import sys

# Classificazione per gruppo (secondo livello del percorso).
GRUPPI = {
    "HCOutputConfig": "installatore",
    "LCOutputConfig": "installatore",
    "LVOutputConfig": "installatore",
    "InputSupply": "installatore",
    "AdvanceFilterConfig": "installatore",
    "O3Config": "installatore",
    "FilterConfig": "installatore",
    "TimeOut": "installatore",
    "MiscCfg": "installatore",
    "WaterTemperatureControl": "installatore",
    "SpaPackInternalOptions": "installatore",
    "SlaveHCOutputConfig": "slave",
    "SlaveLCOutputConfig": "slave",
    "RealTimeTemp": "stato",
    "MiscStatus": "stato",
    "DeviceStatus": "stato",
    "FilterStatus": "stato",
    "SWMStatus": "stato",
    "RegulationStatus": "stato",
    "ErrorMessages": "errore",
    "InthermStatus": "errore",
    "PackInfo": "identità",
    "UserDemands": "utente",
    "RemoteCommands": "utente",
}

# Eccezioni per registro: (categoria, nota).
ECCEZIONI: dict[str, tuple[str, str]] = {
    "ConfigNumber": ("identità", "numero di configurazione"),
    "SetpointG": ("utente", "temperatura impostata (termostato, già esposta)"),
    "TempUnits": ("installatore", "unità °C/°F, usata per convertire le temperature"),
    "MinSetpointG": (
        "installatore",
        "limite min termostato, già letto da geckolib (punto 3)",
    ),
    "MaxSetpointG": (
        "installatore",
        "limite max termostato, già letto da geckolib (punto 3)",
    ),
    "EconType": ("installatore", "tipo di programma economico (punto 2)"),
    "FiltFreq": ("utente", "cicli di filtrazione al giorno (punto 1)"),
    "FiltStart": ("utente", "ora inizio filtrazione (punto 1)"),
    "FiltDur": ("utente", "durata filtrazione (punto 1)"),
    "FiltDur2": ("utente", "durata secondo ciclo? da verificare (punto 1)"),
    "EconStart": ("utente", "ora inizio programma economico (punto 2)"),
    "EconDur": ("utente", "durata programma economico (punto 2)"),
    "EconProgAvailable": (
        "installatore",
        "programma economico disponibile e tipo (punto 2)",
    ),
    "UDProgEcon": ("utente", "programma economico abilitato dall'utente? (punto 2)"),
    "EconControlableManually": ("installatore", "eco attivabile a mano (punto 2)"),
    "PumpTimeOut": ("installatore", "spegnimento automatico pompa, minuti (punto 5)"),
    "LightTimeOut": ("installatore", "spegnimento automatico luce, minuti (punto 5)"),
    "KeypadBacklightColor": ("utente", "colore retroilluminazione (già esposto)"),
    "DealerLockSupport": ("installatore", "blocco rivenditore: non toccare"),
    "QuietState": ("utente", "standby / svuotamento / ammollo (già esposto)"),
    "UdP1": ("utente", "comando pompa 1 (già esposto)"),
    "UdLi": ("utente", "comando luce (già esposto)"),
    "UdPumpTime": ("utente", "minuti rimasti pompa? (punto 5)"),
    "UdLightTime": ("utente", "minuti rimasti luce? (punto 5)"),
    "UdQuietTime": ("utente", "minuti rimasti standby? (punto 5)"),
    "LockMode": ("utente", "blocco tastiera (già esposto)"),
    "EconActive": ("utente", "eco attivo (già esposto)"),
    "ProgEconActive": ("stato", "programma economico in corso (punto 2)"),
    "DealerLockStatus": ("installatore", "blocco rivenditore: solo lettura"),
    "DealerLockSeed": ("installatore", "blocco rivenditore: solo lettura"),
    "DealerLockKey": ("installatore", "blocco rivenditore: MAI scrivere"),
    "FilterAccess": (
        "utente",
        "filtrazione comandata da remoto o dal pannello (punto 1)",
    ),
    "RemoteFiltAction": ("utente", "avvia/ferma filtrazione da remoto (punto 1)"),
    "RemoteFiltDur": ("utente", "durata filtrazione da remoto (punto 1)"),
    "RemoteFiltDurPerDay": ("utente", "filtrazione al giorno da remoto (punto 1)"),
    "EconomyAccess": ("utente", "eco comandato da remoto o dal pannello (punto 2)"),
    "RemoteEconAction": ("utente", "avvia/ferma eco da remoto (punto 2)"),
    "RemoteEconDur": ("utente", "durata eco da remoto (punto 2)"),
    "RemoteConfigIndex": ("installatore", "cambia configurazione scheda: MAI scrivere"),
    "RemoteNbOfPhases": ("installatore", "cambia fasi di alimentazione: MAI scrivere"),
    "RemoteBreakerIndex": (
        "installatore",
        "cambia interruttore/fusibili: MAI scrivere",
    ),
    "Hours": ("stato", "ore di funzionamento? da verificare"),
    "PackLogTrig": ("identità", "livello del log della scheda"),
    "Heating": ("stato", "riscaldamento in corso (già esposto)"),
    "CheckFlo": ("errore", "controllare il flusso (punto 4)"),
    "OverTemp": ("errore", "significato NON confermato (punto 4)"),
    "TempNotValid": ("errore", "sonda non valida (punto 4)"),
    "StickDetected": ("errore", "relè incollato? da verificare (punto 4)"),
    "SwmRisk": ("stato", "rischio gelo (modalità invernale)"),
    "SwmActive": ("stato", "modalità invernale attiva (già esposta)"),
    "Clean": ("stato", "filtro in pulizia (già esposto)"),
    "Purge": ("stato", "filtro in spurgo (già esposto)"),
    "CP": ("stato", "pompa di circolazione (già esposta)"),
    "O3": ("stato", "ozono (già esposto)"),
    "P1": ("stato", "stato pompa 1 (già esposto)"),
    "RhWaterTemp": ("stato", "temperatura acqua sonda"),
    "DisplayedTempG": ("stato", "temperatura mostrata (già esposta)"),
    "RealSetPointG": ("stato", "temperatura impostata effettiva"),
}

# Uscite che la scheda inYJ probabilmente non ha collegate (da verificare dal vivo).
ASSENTI = {
    "UdP2",
    "UdP3",
    "UdP4",
    "UdP5",
    "UdBL",
    "UdL120",
    "UdAux",
    "UdL120Time",
    "UdAuxTime",
    "P2",
    "P3",
    "P4",
    "P5",
    "BL",
    "L120",
    "SLV_HEATER",
}

NOTE_CATEGORIA = {
    "utente": "Comandi e impostazioni da utente: candidati a entità scrivibili, ma solo col via di Gianni.",
    "stato": "Stato in tempo reale: solo lettura.",
    "errore": "Errori e diagnostica del riscaldatore: solo lettura (punto 4, errori separati).",
    "installatore": "Configurazione da installatore: **solo lettura, mai scrivere** (fusibili, correnti, fasi, uscite).",
    "identità": "Identificazione della scheda e della tastiera: solo lettura, utile in diagnostica.",
    "slave": "Seconda scheda (spa doppia, Master/Slave): probabilmente non presente.",
}
ORDINE = ["utente", "stato", "errore", "installatore", "identità", "slave"]


def categoria(r: dict) -> tuple[str, str]:
    if r["chiave"] in ECCEZIONI:
        return ECCEZIONI[r["chiave"]]
    parti = r["percorso"].split("/")
    gruppo = parti[1] if len(parti) > 2 else parti[0]
    if (
        gruppo.startswith("Slave")
        or r["chiave"].startswith("Slave")
        or r["chiave"].startswith("SOut")
    ):
        return "slave", ""
    nota = "uscita probabilmente assente" if r["chiave"] in ASSENTI else ""
    return GRUPPI.get(gruppo, "?"), nota


def valori(r: dict) -> str:
    v = [x for x in (r["valori"] or []) if x]
    if not v:
        return ""
    testo = ", ".join(dict.fromkeys(v))
    return testo if len(testo) <= 70 else testo[:67] + "…"


def main() -> None:
    righe = json.load(open(sys.argv[1], encoding="utf-8"))
    per_cat: dict[str, list] = {c: [] for c in ORDINE}
    for r in righe:
        cat, nota = categoria(r)
        per_cat.setdefault(cat, []).append((r, nota))

    out = [
        "# Registri della scheda inYJ (SpaPack v40.00, Config 58, Log 57)",
        "",
        "Generata da `tools/estrai_registri.py` e `tools/tabella_registri.py` sui pacchetti",
        "di geckolib (`inyj-cfg-58.py`, `inyj-log-57.py`). Nessuna lettura dalla spa:",
        "posizioni e tipi vengono dalla libreria, la classificazione è mia e va confermata.",
        "",
        "- **Blocco**: `cfg` = configurazione, `log` = stato. **Pos**: byte nel blocco di stato; **bit** se è un flag.",
        "- **Accesso**: `RW` = la libreria lo considera scrivibile, `R` = sola lettura.",
        "- **Usato da**: moduli di geckolib o dell'integrazione che citano il registro (`const` = ha una costante).",
        "",
        "| Categoria | Registri | Significato |",
        "|:--|--:|:--|",
    ]
    for c in ORDINE:
        out.append(f"| {c} | {len(per_cat[c])} | {NOTE_CATEGORIA[c]} |")
    out.append(f"| **totale** | **{len(righe)}** | |")

    for c in ORDINE:
        out += [
            "",
            f"## {c.capitalize()} ({len(per_cat[c])})",
            "",
            NOTE_CATEGORIA[c],
            "",
            "| Registro | Gruppo | Blocco | Pos | Bit | Tipo | Accesso | Valori | Usato da | Note |",
            "|:--|:--|:--|--:|--:|:--|:--|:--|:--|:--|",
        ]
        for r, nota in sorted(
            per_cat[c], key=lambda x: (x[0]["blocco"], x[0]["percorso"])
        ):
            gruppo = r["percorso"].split("/")[-2]
            bit = "" if r["bit"] is None else str(r["bit"])
            acc = "RW" if r["accesso"] else "R"
            usi = ", ".join(r["usato_da"])
            out.append(
                f"| `{r['chiave']}` | {gruppo} | {r['blocco']} | {r['pos']} | {bit} | {r['tipo']} "
                f"| {acc} | {valori(r)} | {usi} | {nota} |"
            )
    print("\n".join(out))


if __name__ == "__main__":
    main()
