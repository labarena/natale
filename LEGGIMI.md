# Canti di Natale — istruzioni

App del libretto dei canti di Natale, servita su https://labarena.github.io/natale/.
Usa lo stesso motore del canzoniere «Chi canta prega due volte» (labarena/canti), ma con i testi in chiaro
e con le stesse funzioni: accordi, trasposizione (− / +), notazione Do / C, melodia d'attacco con ascolto,
metronomo, scalette, PDF, scorrimento automatico, link allo spartito per pianoforte.

## Modificare dal telefono

«✎ Modifica» e «+ Canto» funzionano come nel canzoniere: serve la password per le modifiche. La prima volta l'app chiede
un token GitHub (fine-grained, solo il repository labarena/natale, Contents: Read and write) e una password; il token
viene salvato cifrato in `dati/editor.bin`. Ogni salvataggio aggiorna su GitHub sia `canti.js` sia il file `.cho` del canto.

## Dove stanno le cose

- `canti/NN-nome.cho`: un file per canto, in formato ChordPro come nel canzoniere. Il numero davanti dà
  l'ordine del libretto. Direttiva in più: `{spartito: 4}` apre `Spartiti Canti di Natale.pdf` a pagina 4;
  `{spartito: Christmas Carol.pdf#10}` apre un altro PDF alla pagina indicata.
- `canti.js`: generato dai file `.cho`. Se cambi un canto sul PC: `python strumenti/genera-canti.py` (dall'app non serve, lo fa da sola).
- `strumenti/costruisci.py`: ricostruisce l'app dal motore del canzoniere (`python strumenti/costruisci.py ..\canti .`),
  utile se il canzoniere riceve migliorie. Copia `app.js`, `stile.css`, `index.html`, `pdf.js`, `tastiera.js`
  e applica le modifiche per il libretto di Natale.
- `sw.js`: rende l'app installabile e usabile senza rete. Cambia il nome della cache (`natale-v1` → `natale-v2`…) a ogni pubblicazione.
- `service-worker.js`: serve solo a liberare i telefoni dalla vecchia versione del libretto. Lascialo.

## Tonalità

Gli accordi sono nelle stesse tonalità degli spartiti per pianoforte, così chitarra e pianoforte suonano insieme.
Unica tonalità scomoda per la chitarra: «Metti un lume alla finestra» in Mib (capotasto al 1° tasto, accordi di Re).
