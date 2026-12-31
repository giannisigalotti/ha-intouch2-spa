# in.touch2 Spa

[English](README.md)

Integrazione di Home Assistant per le spa Gecko con il modulo **in.touch2**.
Solo in locale: parla con la spa sulla rete di casa, senza cloud e senza
account. È basata su [geckolib](https://github.com/gazoodle/geckolib), come
l'[integrazione gecko](https://github.com/gazoodle/gecko-home-assistant)
originale, e può prenderne le entità (vedi sotto).

Funziona con tutte le schede che geckolib supporta: crea le entità solo per
quello che la scheda collegata ha davvero.

![La card: pannello intero, pannello compatto e un altro modello su una pedana di legno](docs/img/hero.png)

Il disegno 3D è animato: lo giri con un dito, le bolle salgono con la velocità
della pompa e puoi scegliere il colore delle luci.

![La spa 3D che gira, con le bolle e i colori delle luci che cambiano](docs/img/animation.gif)

## Requisiti

- Una spa (minipiscina, idromassaggio) con un sistema di controllo **Gecko
  Alliance** e il modulo **in.touch2**, il modulo Wi-Fi/radio usato dall'app
  Gecko *in.touch2*. Molti marchi usano schede Gecko (per esempio Wellis).
- Il modulo in.touch2 raggiungibile sulla stessa rete locale di Home Assistant.
- Home Assistant 2026.10 o successivo.

L'integrazione usa **[geckolib](https://github.com/gazoodle/geckolib)**, la
libreria Python di gazoodle che parla il protocollo di in.touch2; Home
Assistant la installa da sola (versione fissata in `manifest.json`). Non
funziona con in.touch 3 o altri moduli Gecko solo cloud, che geckolib non
supporta.

## Cosa offre

- **Tutto quello che offre l'integrazione gecko:** pompe e blower, luci,
  termostato con i preset WaterCare, scaldacqua, modalità economica e standby,
  blocco e retroilluminazione della tastiera, tasti del pannello, promemoria,
  sensori della connessione, programma del sistema ad acqua salata Onzen (sola
  lettura). I comandi passano dagli stessi oggetti di geckolib.
- **Errori separati:** un sensore di problema per ogni errore che la scheda
  segnala (fusibile termico, sonde, surriscaldamento, relè bloccati…) invece
  di un unico testo.
- **Programma di filtrazione** (sola lettura): cicli al giorno, ora di inizio,
  durata, se è sospeso per uso o per surriscaldamento.
- **Programma economico** (sola lettura): ora di inizio, durata, se è
  abilitato e se è in corso.
- **Intervallo del termostato più stretto** (facoltativo, nelle opzioni): una
  temperatura minima e massima dentro i limiti della spa.
- **Una card per la dashboard** con la spa in 3D (vedi sotto), caricata
  dall'integrazione.
- **Sicurezza:** i registri da installatore (alimentazione, interruttori,
  uscite, blocco del rivenditore) non diventano mai entità scrivibili; i
  sensori nuovi leggono soltanto.
- **Diagnostica** per le segnalazioni, senza indirizzo IP né identificativi
  della spa.

## Installazione

La card fa parte dell'integrazione: installando l'integrazione si installa
anche la card, non c'è altro da scaricare.

### Con un clic (My Home Assistant)

Con qualsiasi versione (Marketplace dalla 2026.11, oppure [HACS](https://hacs.xyz)),
questo pulsante apre il tuo Home Assistant sulla pagina di questo repository,
pronto per il download (la prima volta chiede l'indirizzo del tuo Home Assistant):

[![Apri il tuo Home Assistant e questo repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=giannisigalotti&repository=ha-intouch2-spa&category=integration)

Premi **Scarica**, poi riavvia Home Assistant. Dopo il riavvio questo secondo
pulsante avvia la configurazione:

[![Apri il tuo Home Assistant e avvia la configurazione dell'integrazione.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=intouch2_spa)

### Marketplace, a mano (Home Assistant 2026.11 o successivo)

1. *Impostazioni → Marketplace*. Alla prima apertura leggi e accetta l'avviso.
2. *Aggiungi dal collegamento*, *Collegamento GitHub*
   `https://github.com/giannisigalotti/ha-intouch2-spa`, poi *Aggiungi*. Se te
   lo chiede, come *Tipo* scegli *Integrazione*.
3. Apri **in.touch2 Spa**, scegli *Installa* e riavvia Home Assistant.

### HACS, a mano (Home Assistant 2026.10 e precedenti, repository personalizzato)

1. HACS → ⋮ → *Archivi digitali personalizzati* → aggiungi
   `https://github.com/giannisigalotti/ha-intouch2-spa`, categoria
   *Integrazione*.
2. Scarica **in.touch2 Spa** e riavvia Home Assistant.

### Manuale, da una copia locale

1. Scarica l'ultima release dalla
   [pagina delle Release](https://github.com/giannisigalotti/ha-intouch2-spa/releases)
   (Source code, zip) e decomprimila sul computer.
2. Copia la cartella `custom_components/intouch2_spa` dentro la cartella
   `custom_components` della configurazione di Home Assistant (quella con
   `configuration.yaml`). Usa il componente Samba o SSH, oppure File editor. Se
   la cartella `custom_components` non esiste, creala.
3. Riavvia Home Assistant.

Per aggiornare a mano, sostituisci l'intera cartella `intouch2_spa` con quella
nuova e riavvia.

### Aggiungere la card a una dashboard

Dopo il riavvio apri una dashboard → *Modifica* → *Aggiungi card* →
**in.touch2 Spa** e scegli la spa e il modello. Se la card non è nell'elenco,
ricarica la pagina (nell'app companion: Impostazioni → App companion → Debug →
Reimposta la cache del frontend). Tutte le opzioni sono nella
[guida alla card](docs/card.it.md).

## Configurazione

Impostazioni → Dispositivi e servizi → *Aggiungi integrazione* →
**in.touch2 Spa**. Inserisci l'indirizzo IP del modulo in.touch2 (conviene
fissarlo nel router): l'integrazione trova la spa a quell'indirizzo. Se
rispondono più spa, scegli quale.

Opzioni (⋮ → *Configura*): sensore di ping, temperatura impostabile minima e
massima.

## Passare dall'integrazione gecko

Le due integrazioni non possono parlare con la stessa spa nello stesso
momento dallo stesso Home Assistant: il modulo in.touch2 confonde le due
connessioni. Questa integrazione può invece **prendere** le entità di gecko,
con i loro ID, nomi, icone, stanze e storico: dashboard e automazioni
continuano a funzionare.

1. Fai un backup di Home Assistant.
2. Aggiungi questa integrazione per la stessa spa (vedi *Configurazione*).
3. Disattiva la voce di gecko: Impostazioni → Dispositivi e servizi → Gecko →
   ⋮ → *Disattiva*.
4. Apri le opzioni di questa integrazione, scegli *Prendi le entità
   dell'integrazione Gecko* e conferma.

Le entità che questa integrazione aveva creato per le stesse cose vengono
tolte; le altre prendono il nome e la stanza del dispositivo di gecko. La voce
di gecko resta disattivata e si può eliminare.

## Card per la dashboard

L'integrazione serve la card `custom:intouch2-spa-card` e la carica nel
frontend: non c'è altro da installare. Si trova tra le card come
**in.touch2 Spa**, con l'editor visuale.

- **Spa in 3D** disegnata nel codice (niente foto), da girare col dito. La
  luce mostra lo stato e il colore veri, l'acqua ribolle con la velocità della
  pompa, sale il vapore quando riscalda.
- Nel disegno 3D ci sono solo vasche **Wellis** (è la spa dell'autore); l'integrazione
  e tutti i comandi funzionano con qualsiasi spa che usa un modulo in.touch2,
  di qualunque marca.
- Il **modello** si sceglie nelle impostazioni della card, non si ricava mai
  dalla scheda: 36 modelli Wellis più una vasca rotonda generica (misure e posti
  dalle pagine del costruttore, ordine dei posti approssimato).
  Anche il **colore della fiancata**, il **pavimento** (pietra, pedana in
  legno, piastrelle chiare, prato, cemento) e l'**ambiente** (giardino di
  sera, stanza interna).
- **Pannello di controllo:** temperatura con − / +, riscaldamento, errori,
  WaterCare, pompe, luce, eco, standby, tastiera, filtrazione e promemoria.
- **Sezioni e tasti** si spengono e si riordinano; si può aggiungere qualsiasi
  entità come tasto.
- **Pannello compatto:** un tasto passa dal pannello intero a uno compatto
  (temperatura, − / + e icone dei comandi, con o senza disegno); ogni
  dispositivo ricorda la scelta.
- **Leggera sul telefono:** il codice 3D (three.js, circa 130 KB compressi) si
  scarica solo quando il disegno è visibile; il disegno rallenta quando nulla
  si muove e si ferma fuori dallo schermo.

![Alcuni dei 36 modelli Wellis, visti dall'alto](docs/img/models.png)

![Stanza piastrellata con fiancata teak](docs/img/card-room-teak.png)

La guida completa, con le immagini e tutte le opzioni, è in
[docs/card.it.md](docs/card.it.md).

Se dopo un aggiornamento la card non si trova, ricarica la pagina (nell'app:
Impostazioni → App companion → Debug → Reset frontend cache).

## Note

- Progetto non affiliato a Gecko Alliance né a Wellis. "in.touch2" è un
  prodotto di Gecko Alliance; i nomi dei modelli appartengono ai produttori.
- Il protocollo di geckolib è stato ricostruito dal suo autore osservando il
  modulo: questa integrazione non scrive sulla spa nulla oltre a quello che fa
  già l'integrazione gecko.

## Altre integrazioni
Le altre integrazioni per Home Assistant dello stesso autore sono elencate nel [profilo GitHub](https://github.com/giannisigalotti).

## Licenza

MIT, vedi [LICENSE](LICENSE). geckolib, una dipendenza installata da Home
Assistant, è GPL-3.0, come la registrazione di prova in `tests/snapshots`.
