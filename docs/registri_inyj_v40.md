# Registri della scheda inYJ (SpaPack v40.00, Config 58, Log 57)

Generata da `tools/estrai_registri.py` e `tools/tabella_registri.py` sui pacchetti
di geckolib (`inyj-cfg-58.py`, `inyj-log-57.py`). Nessuna lettura dalla spa:
posizioni e tipi vengono dalla libreria, la classificazione è mia e va confermata.

- **Blocco**: `cfg` = configurazione, `log` = stato. **Pos**: byte nel blocco di stato; **bit** se è un flag.
- **Accesso**: `RW` = la libreria lo considera scrivibile, `R` = sola lettura.
- **Usato da**: moduli di geckolib o dell'integrazione che citano il registro (`const` = ha una costante).

| Categoria | Registri | Significato |
|:--|--:|:--|
| utente | 33 | Comandi e impostazioni da utente: candidati a entità scrivibili, ma solo col via di Gianni. |
| stato | 29 | Stato in tempo reale: solo lettura. |
| errore | 20 | Errori e diagnostica del riscaldatore: solo lettura (punto 4, errori separati). |
| installatore | 86 | Configurazione da installatore: **solo lettura, mai scrivere** (fusibili, correnti, fasi, uscite). |
| identità | 26 | Identificazione della scheda e della tastiera: solo lettura, utile in diagnostica. |
| slave | 34 | Seconda scheda (spa doppia, Master/Slave): probabilmente non presente. |
| **totale** | **228** | |

## Utente (33)

Comandi e impostazioni da utente: candidati a entità scrivibili, ma solo col via di Gianni.

| Registro | Gruppo | Blocco | Pos | Bit | Tipo | Accesso | Valori | Usato da | Note |
|:--|:--|:--|--:|--:|:--|:--|:--|:--|:--|
| `KeypadBacklightColor` | MiscCfg | cfg | 43 | 4 | enum | RW | OFF, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE | keypad_backlight | colore retroilluminazione (già esposto) |
| `EconDur` | SpaPackInternalOptions | cfg | 10 |  | ora | RW |  |  | durata programma economico (punto 2) |
| `EconStart` | SpaPackInternalOptions | cfg | 8 |  | ora | RW |  |  | ora inizio programma economico (punto 2) |
| `FiltDur` | SpaPackInternalOptions | cfg | 6 |  | ora | RW |  |  | durata filtrazione (punto 1) |
| `FiltDur2` | SpaPackInternalOptions | cfg | 23 |  | ora | RW |  |  | durata secondo ciclo? da verificare (punto 1) |
| `FiltFreq` | SpaPackInternalOptions | cfg | 3 |  | byte | RW |  |  | cicli di filtrazione al giorno (punto 1) |
| `FiltStart` | SpaPackInternalOptions | cfg | 4 |  | ora | RW |  |  | ora inizio filtrazione (punto 1) |
| `UDProgEcon` | SpaPackInternalOptions | cfg | 82 | 0 | bool | RW |  |  | programma economico abilitato dall'utente? (punto 2) |
| `SetpointG` | WaterTemperatureControl | cfg | 1 |  | temp | RW |  | const | temperatura impostata (termostato, già esposta) |
| `LockMode` | DeviceStatus | log | 310 |  | enum | RW | UNLOCK, PARTIAL, FULL | const | blocco tastiera (già esposto) |
| `EconActive` | RegulationStatus | log | 281 | 2 | bool | RW |  | const | eco attivo (già esposto) |
| `EconomyAccess` | RemoteCommands | log | 262 | 2 | enum | RW | INTERNAL, REMOTE |  | eco comandato da remoto o dal pannello (punto 2) |
| `FilterAccess` | RemoteCommands | log | 262 | 0 | enum | RW | INTERNAL, REMOTE |  | filtrazione comandata da remoto o dal pannello (punto 1) |
| `RemoteEconAction` | RemoteCommands | log | 267 |  | enum | RW | IDLE, STOP, START, NEW, ACTIVE |  | avvia/ferma eco da remoto (punto 2) |
| `RemoteEconDur` | RemoteCommands | log | 268 |  | ora | RW |  |  | durata eco da remoto (punto 2) |
| `RemoteFiltAction` | RemoteCommands | log | 263 |  | enum | RW | IDLE, STOP, START, NEW, ACTIVE |  | avvia/ferma filtrazione da remoto (punto 1) |
| `RemoteFiltDur` | RemoteCommands | log | 264 |  | ora | RW |  |  | durata filtrazione da remoto (punto 1) |
| `RemoteFiltDurPerDay` | RemoteCommands | log | 266 |  | byte | RW |  |  | filtrazione al giorno da remoto (punto 1) |
| `QuietState` | UserDemands | log | 257 |  | enum | RW | NOT_SET, DRAIN, SOAK, OFF | const | standby / svuotamento / ammollo (già esposto) |
| `UdAux` | UserDemands | log | 370 |  | enum | RW | OFF, ON |  | uscita probabilmente assente |
| `UdAuxTime` | UserDemands | log | 369 |  | byte | RW |  |  | uscita probabilmente assente |
| `UdBL` | UserDemands | log | 258 | 1 | enum | RW | OFF, ON |  | uscita probabilmente assente |
| `UdL120` | UserDemands | log | 308 |  | enum | RW | OFF, ON | light | uscita probabilmente assente |
| `UdL120Time` | UserDemands | log | 306 |  | byte | RW |  |  | uscita probabilmente assente |
| `UdLi` | UserDemands | log | 307 |  | enum | RW | OFF, HI | const, light | comando luce (già esposto) |
| `UdLightTime` | UserDemands | log | 305 |  | byte | RW |  |  | minuti rimasti luce? (punto 5) |
| `UdP1` | UserDemands | log | 259 | 0 | enum | RW | OFF, LO, HI |  | comando pompa 1 (già esposto) |
| `UdP2` | UserDemands | log | 259 | 2 | enum | RW | OFF, LO, HI |  | uscita probabilmente assente |
| `UdP3` | UserDemands | log | 259 | 4 | enum | RW | OFF, LO, HI |  | uscita probabilmente assente |
| `UdP4` | UserDemands | log | 259 | 6 | enum | RW | OFF, LO, HI |  | uscita probabilmente assente |
| `UdP5` | UserDemands | log | 258 | 0 | enum | RW | OFF, HI |  | uscita probabilmente assente |
| `UdPumpTime` | UserDemands | log | 303 |  | byte | RW |  |  | minuti rimasti pompa? (punto 5) |
| `UdQuietTime` | UserDemands | log | 304 |  | byte | RW |  |  | minuti rimasti standby? (punto 5) |

## Stato (29)

Stato in tempo reale: solo lettura.

| Registro | Gruppo | Blocco | Pos | Bit | Tipo | Accesso | Valori | Usato da | Note |
|:--|:--|:--|--:|--:|:--|:--|:--|:--|:--|
| `BL` | DeviceStatus | log | 260 | 1 | enum | R | OFF, ON | async_facade, blower, const | uscita probabilmente assente |
| `CP` | DeviceStatus | log | 260 | 2 | enum | R | OFF, ON | const | pompa di circolazione (già esposta) |
| `L120` | DeviceStatus | log | 260 | 4 | enum | R | OFF, ON | light | uscita probabilmente assente |
| `MSTR_HEATER` | DeviceStatus | log | 260 | 5 | enum | R | OFF, ON |  |  |
| `O3` | DeviceStatus | log | 260 | 3 | enum | R | OFF, ON | const | ozono (già esposto) |
| `P1` | DeviceStatus | log | 261 | 0 | enum | R | OFF, HIGH, LOW | async_facade, const, pump | stato pompa 1 (già esposto) |
| `P2` | DeviceStatus | log | 261 | 2 | enum | R | OFF, HIGH, LOW | async_facade, const | uscita probabilmente assente |
| `P3` | DeviceStatus | log | 261 | 4 | enum | R | OFF, HIGH, LOW | async_facade, const, pump | uscita probabilmente assente |
| `P4` | DeviceStatus | log | 261 | 6 | enum | R | OFF, HIGH, LOW | async_facade, const | uscita probabilmente assente |
| `P5` | DeviceStatus | log | 260 | 0 | enum | R | OFF, HIGH | async_facade, const | uscita probabilmente assente |
| `SLV_HEATER` | DeviceStatus | log | 260 | 6 | enum | R | OFF, ON |  | uscita probabilmente assente |
| `CPOT` | FilterStatus | log | 274 | 2 | bool | R |  |  |  |
| `Clean` | FilterStatus | log | 273 | 0 | bool | R |  | const | filtro in pulizia (già esposto) |
| `FiltSuspendByUD` | FilterStatus | log | 273 | 3 | bool | R |  |  |  |
| `FiltSuspendedByErr` | FilterStatus | log | 273 | 5 | bool | R |  |  |  |
| `FiltSuspendedByOT` | FilterStatus | log | 273 | 4 | bool | R |  |  |  |
| `Purge` | FilterStatus | log | 273 | 2 | bool | R |  | const | filtro in spurgo (già esposto) |
| `Hours` | MiscStatus | log | 256 |  | byte | R |  |  | ore di funzionamento? da verificare |
| `Menu` | MiscStatus | log | 319 |  | enum | R | NORMAL, InstallerOpt, DealerOpt, AccessoryOpt, ConfigSelect, StickBank |  |  |
| `RhWaterTemp` | RealTimeTemp | log | 317 |  | temp | R |  | const | temperatura acqua sonda |
| `DisplayedTempG` | RegulationStatus | log | 277 |  | temp | R |  | const | temperatura mostrata (già esposta) |
| `Heating` | RegulationStatus | log | 260 | 5 | enum | R | Heating | const, heater, simulator_action | riscaldamento in corso (già esposto) |
| `ProgEconActive` | RegulationStatus | log | 281 | 1 | bool | R |  |  | programma economico in corso (punto 2) |
| `RealSetPointG` | RegulationStatus | log | 275 |  | temp | R |  | const | temperatura impostata effettiva |
| `SwmActive` | SWMStatus | log | 282 | 6 | bool | R |  | const | modalità invernale attiva (già esposta) |
| `SwmAdc` | SWMStatus | log | 355 |  | word | R |  |  |  |
| `SwmPurge` | SWMStatus | log | 282 | 5 | bool | R |  |  |  |
| `SwmPurgeSusp` | SWMStatus | log | 282 | 3 | bool | R |  |  |  |
| `SwmRisk` | SWMStatus | log | 313 |  | enum | R | NO, LO, MED, HI, EXTREME | const | rischio gelo (modalità invernale) |

## Errore (20)

Errori e diagnostica del riscaldatore: solo lettura (punto 4, errori separati).

| Registro | Gruppo | Blocco | Pos | Bit | Tipo | Accesso | Valori | Usato da | Note |
|:--|:--|:--|--:|--:|:--|:--|:--|:--|:--|
| `AmbiantOHLevel2` | ErrorMessages | log | 282 | 1 | bool | R |  |  |  |
| `HeaterStuck` | ErrorMessages | log | 284 | 5 | bool | R |  |  |  |
| `KinPumpOff` | ErrorMessages | log | 283 | 2 | bool | R |  |  |  |
| `P1HStuck` | ErrorMessages | log | 284 | 3 | bool | R |  |  |  |
| `P2HStuck` | ErrorMessages | log | 284 | 4 | bool | R |  |  |  |
| `RegOverHeat` | ErrorMessages | log | 283 | 3 | bool | R |  |  |  |
| `RelayStuck` | ErrorMessages | log | 284 | 6 | bool | R |  |  |  |
| `ThermFuseErr` | ErrorMessages | log | 274 | 3 | bool | R |  |  |  |
| `ThermistanceErr` | ErrorMessages | log | 282 | 0 | bool | R |  |  |  |
| `RhFloDetected` | InthermStatus | log | 280 | 0 | bool | R |  |  |  |
| `RhHrKinNoFlo` | InthermStatus | log | 309 | 0 | bool | R |  |  |  |
| `RhHwHL` | InthermStatus | log | 283 | 0 | bool | R |  |  |  |
| `RhNoFloXTries` | InthermStatus | log | 309 | 1 | enum | R | RhNoFloXTries |  |  |
| `RhRegProbeErr` | InthermStatus | log | 283 | 1 | bool | R |  |  |  |
| `RhRegSlope` | InthermStatus | log | 283 | 4 | bool | R |  |  |  |
| `inTCipDelay` | InthermStatus | log | 311 |  | word | R |  |  |  |
| `StickDetected` | MiscStatus | log | 274 | 6 | bool | R |  |  | relè incollato? da verificare (punto 4) |
| `CheckFlo` | RegulationStatus | log | 280 | 2 | bool | R |  |  | controllare il flusso (punto 4) |
| `OverTemp` | RegulationStatus | log | 274 | 1 | bool | R |  |  | significato NON confermato: acceso anche con la spa regolare (punto 4) |
| `TempNotValid` | RegulationStatus | log | 279 | 2 | bool | R |  | const | sonda non valida (punto 4) |

## Installatore (86)

Configurazione da installatore: **solo lettura, mai scrivere** (fusibili, correnti, fasi, uscite).

| Registro | Gruppo | Blocco | Pos | Bit | Tipo | Accesso | Valori | Usato da | Note |
|:--|:--|:--|--:|--:|:--|:--|:--|:--|:--|
| `CpOffTimeDuringOT` | AdvanceFilterConfig | cfg | 60 |  | byte | RW |  |  |  |
| `CpOnTimeDuringOT` | AdvanceFilterConfig | cfg | 59 |  | byte | RW |  |  |  |
| `DrainMode` | AdvanceFilterConfig | cfg | 78 |  | enum | RW | NA, P1, CP |  |  |
| `FiltOnTimeDuringOT` | AdvanceFilterConfig | cfg | 61 |  | byte | RW |  |  |  |
| `FiltSuspendTime` | AdvanceFilterConfig | cfg | 62 |  | byte | RW |  |  |  |
| `OTTriggerG` | AdvanceFilterConfig | cfg | 58 |  | byte | RW |  |  |  |
| `CpUsage` | FilterConfig | cfg | 27 |  | enum | RW | STANDARD, ALWAYS_ON |  |  |
| `FiltInterface` | FilterConfig | cfg | 32 |  | enum | RW | PurgeOnly, FiltCP, FiltP1, FiltP1DurOnly |  |  |
| `OtOption` | FilterConfig | cfg | 57 |  | enum | RW | Disabled, AlwaysEnabled, WithSPOver95F |  |  |
| `PurgeSpeed` | FilterConfig | cfg | 81 | 2 | enum | RW | Lo, Hi |  |  |
| `Out1` | HCOutputConfig | cfg | 12 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `Out1Cur` | HCOutputConfig | cfg | 36 |  | byte | RW |  |  |  |
| `Out2` | HCOutputConfig | cfg | 13 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `Out2Cur` | HCOutputConfig | cfg | 37 |  | byte | RW |  |  |  |
| `Out3` | HCOutputConfig | cfg | 14 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `Out3Cur` | HCOutputConfig | cfg | 38 |  | byte | RW |  |  |  |
| `OutHtRCur` | HCOutputConfig | cfg | 40 |  | byte | RW |  |  |  |
| `OutHtr` | HCOutputConfig | cfg | 16 |  | enum | RW | NA, P1H, HTR |  |  |
| `Direct1Fuse` | InputSupply | cfg | 86 |  | enum | RW | F1, F2, F3, Line1, Line2 |  |  |
| `F1Current` | InputSupply | cfg | 98 |  | byte | RW |  |  |  |
| `F1Line` | InputSupply | cfg | 104 |  | enum | RW | Line1, Line2 |  |  |
| `F2Current` | InputSupply | cfg | 99 |  | byte | RW |  |  |  |
| `F2Line` | InputSupply | cfg | 105 |  | enum | RW | Line1, Line2 |  |  |
| `F3Current` | InputSupply | cfg | 100 |  | byte | RW |  |  |  |
| `F3Line` | InputSupply | cfg | 106 |  | enum | RW | Line1, Line2 |  |  |
| `InputCurrent` | InputSupply | cfg | 53 |  | byte | RW |  |  |  |
| `InputMenu` | InputSupply | cfg | 74 |  | enum | RW | Standard, DualPack |  |  |
| `MaxNumberOfPhases` | InputSupply | cfg | 26 |  | byte | RW |  |  |  |
| `NbPhases` | InputSupply | cfg | 52 |  | byte | RW |  |  |  |
| `Out1Fuse` | InputSupply | cfg | 83 |  | enum | RW | F1, F2, F3, Line1, Line2 |  |  |
| `Out2Fuse` | InputSupply | cfg | 84 |  | enum | RW | F1, F2, F3, Line1, Line2 |  |  |
| `Out3Fuse` | InputSupply | cfg | 85 |  | enum | RW | F1, F2, F3, Line1, Line2 |  |  |
| `OutHtrFuse` | InputSupply | cfg | 87 |  | enum | RW | F1, F2, F3, Line1, Line2 |  |  |
| `UL_CE` | InputSupply | cfg | 51 |  | enum | RW | UL, CE |  |  |
| `Direct` | LCOutputConfig | cfg | 15 |  | enum | RW | NA, CP |  |  |
| `DirectCur` | LCOutputConfig | cfg | 39 |  | byte | RW |  |  |  |
| `LightInts` | LVOutputConfig | cfg | 80 |  | byte | R |  |  |  |
| `OutLi` | LVOutputConfig | cfg | 79 |  | enum | R | LI |  |  |
| `AmbiantOHTrigADC` | MiscCfg | cfg | 64 |  | word | RW |  |  |  |
| `BlowerKeyOption` | MiscCfg | cfg | 81 | 5 | enum | RW | FreePumpKey, LastPumpKey |  |  |
| `BreakerChange` | MiscCfg | cfg | 43 | 3 | enum | RW | NO_RESTRICTION, PASSWORD_PROTECTED |  |  |
| `ConfigChange` | MiscCfg | cfg | 43 | 2 | enum | RW | NO_RESTRICTION, PASSWORD_PROTECTED |  |  |
| `CustomKeyEnabled` | MiscCfg | cfg | 43 | 1 | bool | RW |  |  |  |
| `CustomerID` | MiscCfg | cfg | 44 |  | enum | RW | Generic, Hydropool, EndlessPools, Wellis, Alps, Artesian, Arctic, B… |  |  |
| `DealerLockSupport` | MiscCfg | cfg | 47 | 0 | bool | RW |  |  | blocco rivenditore: non toccare |
| `HeaterSoftStart` | MiscCfg | cfg | 81 | 6 | bool | RW |  |  |  |
| `HeaterSoftStop` | MiscCfg | cfg | 81 | 7 | bool | RW |  |  |  |
| `InfoMsgConfig` | MiscCfg | cfg | 45 | 2 | enum | RW | HIDE_DETAILED_MSG, SHOW_ALL_MSG |  |  |
| `KeypadBacklightEdit` | MiscCfg | cfg | 43 | 7 | enum | RW | Disable, Enable |  |  |
| `KeypadOptions4` | MiscCfg | cfg | 46 |  | byte | RW |  |  |  |
| `KeypadTherapySupport` | MiscCfg | cfg | 43 | 0 | bool | RW |  |  |  |
| `Pump1UserAccess` | MiscCfg | cfg | 81 | 1 | enum | RW | BothSpeeds, HighSpeedOnly |  |  |
| `QuickOffKeyEnable` | MiscCfg | cfg | 45 | 0 | bool | RW |  |  |  |
| `SelfCleanMsg` | MiscCfg | cfg | 81 | 4 | bool | RW |  |  |  |
| `TimeFormat` | MiscCfg | cfg | 34 |  | enum | RW | NA, AmPm, 24h |  |  |
| `O3Pump` | O3Config | cfg | 29 |  | enum | RW | CP, P1 |  |  |
| `O3SuspendTime` | O3Config | cfg | 63 |  | byte | RW |  |  |  |
| `O3Type` | O3Config | cfg | 30 |  | enum | RW | Standard, Toggle |  |  |
| `O3Usage` | O3Config | cfg | 28 |  | enum | RW | Filter, Always |  |  |
| `CleanupOnCustomKey` | SpaPackInternalOptions | cfg | 72 | 3 | bool | RW |  |  |  |
| `EconControlableManually` | SpaPackInternalOptions | cfg | 72 | 2 | bool | RW |  |  | eco attivabile a mano (punto 2) |
| `EconProgAvailable` | SpaPackInternalOptions | cfg | 71 |  | enum | RW | NA, STANDARD, OUTSIDE_FILTER |  | programma economico disponibile e tipo (punto 2) |
| `MasterSlave` | SpaPackInternalOptions | cfg | 73 |  | enum | RW | Master, Slave |  |  |
| `MultiKeyOption` | SpaPackInternalOptions | cfg | 76 |  | enum | RW | NoBlowerOnI2C, BlowerOnI2C |  |  |
| `OffOnCustomKey` | SpaPackInternalOptions | cfg | 72 | 1 | bool | RW |  |  |  |
| `SoakOnCustomKey` | SpaPackInternalOptions | cfg | 72 | 0 | bool | RW |  |  |  |
| `AuxTimeOut` | TimeOut | cfg | 48 |  | byte | RW |  |  |  |
| `L120TimeOut` | TimeOut | cfg | 56 |  | byte | RW |  |  |  |
| `L120Timer` | TimeOut | cfg | 81 | 0 | enum | RW | Shared, Own |  |  |
| `LightTimeOut` | TimeOut | cfg | 55 |  | byte | RW |  |  | spegnimento automatico luce, minuti (punto 5) |
| `PumpTimeOut` | TimeOut | cfg | 54 |  | byte | RW |  |  | spegnimento automatico pompa, minuti (punto 5) |
| `CooldownTime` | WaterTemperatureControl | cfg | 35 |  | byte | RW |  |  |  |
| `EconType` | WaterTemperatureControl | cfg | 70 |  | enum | RW | Standard, Night |  | tipo di programma economico (punto 2) |
| `FlowDetector` | WaterTemperatureControl | cfg | 25 |  | enum | RW | inFlo, NotInstalled, PressureSwitch |  |  |
| `HeaterPump` | WaterTemperatureControl | cfg | 31 |  | enum | RW | CP, P1 |  |  |
| `MaxSetpointG` | WaterTemperatureControl | cfg | 68 |  | temp | RW |  | const | limite max termostato, già letto da geckolib (punto 3) |
| `MinSetpointG` | WaterTemperatureControl | cfg | 66 |  | temp | RW |  | const | limite min termostato, già letto da geckolib (punto 3) |
| `NoHeatPeriod` | WaterTemperatureControl | cfg | 77 |  | byte | RW |  |  |  |
| `ProbeLocation` | WaterTemperatureControl | cfg | 81 | 3 | enum | RW | IntoPiping, IntoTub |  |  |
| `TempUnits` | WaterTemperatureControl | cfg | 33 |  | enum | RW | F, C | const | unità °C/°F, usata per convertire le temperature |
| `DealerLockKey` | DeviceStatus | log | 367 |  | word | RW |  |  | blocco rivenditore: MAI scrivere |
| `DealerLockSeed` | DeviceStatus | log | 365 |  | word | R |  |  | blocco rivenditore: solo lettura |
| `DealerLockStatus` | DeviceStatus | log | 364 |  | enum | R | UNLOCK, PARTIAL, FULL |  | blocco rivenditore: solo lettura |
| `RemoteBreakerIndex` | RemoteCommands | log | 272 |  | byte | RW |  |  | cambia interruttore/fusibili: MAI scrivere |
| `RemoteConfigIndex` | RemoteCommands | log | 270 |  | byte | RW |  |  | cambia configurazione scheda: MAI scrivere |
| `RemoteNbOfPhases` | RemoteCommands | log | 271 |  | byte | RW |  |  | cambia fasi di alimentazione: MAI scrivere |

## Identità (26)

Identificazione della scheda e della tastiera: solo lettura, utile in diagnostica.

| Registro | Gruppo | Blocco | Pos | Bit | Tipo | Accesso | Valori | Usato da | Note |
|:--|:--|:--|--:|--:|:--|:--|:--|:--|:--|
| `ConfigNumber` | ConfigStructure | cfg | 0 |  | byte | RW |  | const | numero di configurazione |
| `KeypadID` | PackInfo | log | 358 |  | word | R |  |  |  |
| `KeypadRel` | PackInfo | log | 361 |  | byte | R |  |  |  |
| `KeypadRev` | PackInfo | log | 360 |  | byte | R |  |  |  |
| `KeypadType` | PackInfo | log | 357 |  | enum | R | K200, K400, K85, K8, K4, K5, K600LE, K100, K800, K600HE, K300, INVA… |  |  |
| `PackBootID` | PackInfo | log | 285 |  | word | R |  |  |  |
| `PackBootRel` | PackInfo | log | 288 |  | byte | R |  |  |  |
| `PackBootRev` | PackInfo | log | 287 |  | byte | R |  |  |  |
| `PackConfID` | PackInfo | log | 297 |  | word | R |  | async_spa, const |  |
| `PackConfRel` | PackInfo | log | 300 |  | byte | R |  | const |  |
| `PackConfRev` | PackInfo | log | 299 |  | byte | R |  | const |  |
| `PackConfigLib` | PackInfo | log | 295 |  | byte | R |  | async_spa |  |
| `PackCoreID` | PackInfo | log | 291 |  | word | R |  | const |  |
| `PackCoreRel` | PackInfo | log | 294 |  | byte | R |  | const |  |
| `PackCoreRev` | PackInfo | log | 293 |  | byte | R |  | const |  |
| `PackFuse1Rating` | PackInfo | log | 290 | 7 | enum | R | 25A, 30A |  |  |
| `PackLogTrig` | PackInfo | log | 316 |  | enum | RW | Restricted, Full |  | livello del log della scheda |
| `PackMemRange` | PackInfo | log | 290 | 0 | enum | R | 16K, 32K, 48K, 64K |  |  |
| `PackNoInFlo` | PackInfo | log | 290 | 6 | bool | R |  |  |  |
| `PackNumberOfConf` | PackInfo | log | 301 |  | word | R |  |  |  |
| `PackRegion` | PackInfo | log | 290 | 2 | enum | R | UL, CE |  |  |
| `PackStatusLib` | PackInfo | log | 296 |  | byte | R |  | async_spa |  |
| `PackType` | PackInfo | log | 289 |  | enum | R | Unknown, inXE, MasIBC, MIA, DJS4, inClear, inXM, K600, inTerface, i… | async_spa, const, simulator |  |
| `PackXeCEAccOnFuse2` | PackInfo | log | 290 | 5 | bool | R |  |  |  |
| `PackXeOutputs` | PackInfo | log | 290 | 4 | enum | R | 5OP, 3OP |  |  |
| `PackXeP22BL` | PackInfo | log | 290 | 3 | enum | R | BL, P22 |  |  |

## Slave (34)

Seconda scheda (spa doppia, Master/Slave): probabilmente non presente.

| Registro | Gruppo | Blocco | Pos | Bit | Tipo | Accesso | Valori | Usato da | Note |
|:--|:--|:--|--:|--:|:--|:--|:--|:--|:--|
| `SlaveConfig` | SpaPackInternalOptions | cfg | 75 |  | byte | RW |  |  |  |
| `SlaveAmbiantOHLevel2` | ErrorMessages | log | 353 | 1 | bool | R |  |  |  |
| `SlaveHtrStuck` | ErrorMessages | log | 350 | 5 | bool | R |  |  |  |
| `SlaveKinPumpOff` | ErrorMessages | log | 351 | 2 | bool | R |  |  |  |
| `SlaveMissingErr` | ErrorMessages | log | 354 | 0 | bool | R |  |  |  |
| `SlaveP1HStuck` | ErrorMessages | log | 350 | 3 | bool | R |  |  |  |
| `SlaveP2HStuck` | ErrorMessages | log | 350 | 4 | bool | R |  |  |  |
| `SlaveRegOverHeat` | ErrorMessages | log | 351 | 3 | bool | R |  |  |  |
| `SlaveRelayStuck` | ErrorMessages | log | 350 | 6 | bool | R |  |  |  |
| `SlaveThermFuseErr` | ErrorMessages | log | 352 | 3 | bool | R |  |  |  |
| `SlaveThermistanceErr` | ErrorMessages | log | 353 | 0 | bool | R |  |  |  |
| `SlaveFloDetected` | InthermStatus | log | 314 | 0 | bool | R |  |  |  |
| `SlaveHLErr` | InthermStatus | log | 351 | 0 | bool | R |  |  |  |
| `SlaveKinNoFloErr` | InthermStatus | log | 315 | 0 | bool | R |  |  |  |
| `SlaveNoFloErr` | InthermStatus | log | 315 | 1 | bool | R |  |  |  |
| `SlaveRegProbeErr` | InthermStatus | log | 351 | 1 | bool | R |  |  |  |
| `SlaveRegSlope` | InthermStatus | log | 351 | 4 | bool | R |  |  |  |
| `SlaveOverTemp` | RegulationStatus | log | 352 | 1 | bool | R |  |  |  |
| `SlaveSwmActive` | SWMStatus | log | 353 | 6 | bool | R |  |  |  |
| `SlaveSwmPurge` | SWMStatus | log | 353 | 5 | bool | R |  |  |  |
| `SOut1` | SlaveHCOutputConfig | log | 320 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `SOut1Cur` | SlaveHCOutputConfig | log | 327 |  | byte | RW |  |  |  |
| `SOut2` | SlaveHCOutputConfig | log | 321 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `SOut2Cur` | SlaveHCOutputConfig | log | 328 |  | byte | RW |  |  |  |
| `SOut3` | SlaveHCOutputConfig | log | 322 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `SOut3Cur` | SlaveHCOutputConfig | log | 329 |  | byte | RW |  |  |  |
| `SOut4` | SlaveHCOutputConfig | log | 323 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `SOut4Cur` | SlaveHCOutputConfig | log | 330 |  | byte | RW |  |  |  |
| `SOut5` | SlaveHCOutputConfig | log | 324 |  | enum | RW | NA, P1H, P1L, P2H, P2L, P3H, P3L, P4H, P4L, P5, BLO, CP, O3, L120, … |  |  |
| `SOut5Cur` | SlaveHCOutputConfig | log | 331 |  | byte | RW |  |  |  |
| `SOutHtr` | SlaveHCOutputConfig | log | 326 |  | enum | RW | NA, HTR |  |  |
| `SOutHtrCur` | SlaveHCOutputConfig | log | 333 |  | byte | RW |  |  |  |
| `SDirect` | SlaveLCOutputConfig | log | 325 |  | enum | RW | NA, CP |  |  |
| `SDirectCur` | SlaveLCOutputConfig | log | 332 |  | byte | RW |  |  |  |
