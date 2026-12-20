"""Costruisce l'app Canti di Natale: motore del canzoniere + canti in chiaro."""
import json, re, shutil, sys
from pathlib import Path

REPO = Path(sys.argv[1])        # clone di labarena/canti (motore)
APP = Path(sys.argv[2])         # cartella dell'app natale (con canti/*.cho)
for f in ["app.js", "stile.css", "tastiera.js", "pdf.js", "jspdf.umd.min.js", "index.html"]:
    shutil.copy(REPO / f, APP / f)

def patch(path, coppie):
    p = APP / path
    s = p.read_text(encoding="utf-8")
    for vecchio, nuovo in coppie:
        if vecchio not in s:
            raise SystemExit(f"{path}: non trovo {vecchio[:70]!r}")
        s = s.replace(vecchio, nuovo)
    p.write_text(s, encoding="utf-8")

# --- app.js -------------------------------------------------------------
SALVA_NATALE = r"""/**
 * Libretto di Natale: i canti stanno in chiaro in canti.js (che l'app legge) e in canti/NN-nome.cho
 * (comodi da modificare sul PC). Il salvataggio aggiorna tutti e due su GitHub.
 */
async function salvaCantoNatale(id, testo, messaggio) {
  if (!(await sbloccaModifiche())) return false;
  avviso("Salvataggio…");
  try {
    const attuale = await leggiDaGitHub("canti.js");
    const js = decodifica(attuale.byte);
    const elenco = JSON.parse(js.slice(js.indexOf("["), js.lastIndexOf("]") + 1));
    const i = elenco.findIndex(c => c.file === id);
    let cho = null;
    if (testo === null) {
      if (i >= 0) { cho = elenco[i].cho; elenco.splice(i, 1); }
    } else if (i >= 0) {
      elenco[i].testo = testo;
      cho = elenco[i].cho;
    } else {
      const ultimo = Math.max(0, ...elenco.map(c => parseInt((/(\d+)-[^/]*$/.exec(c.cho || "") || [])[1] || "0", 10)));
      cho = `canti/${String(ultimo + 1).padStart(2, "0")}-${id}.cho`;
      elenco.push({ file: id, cho, testo });
    }
    const nuovo = "// Canti di Natale: generato da strumenti/genera-canti.py a partire da canti/*.cho, " +
      "oppure dall'app (✎ Modifica). Non modificare a mano.\nwindow.CANTI = " + JSON.stringify(elenco, null, 1) + ";\n";
    await github("contents/canti.js", {
      method: "PUT",
      body: JSON.stringify({ message: messaggio, content: aBase64(codifica(nuovo)), sha: attuale.sha }),
    });
    if (cho) {
      const percorso = "contents/" + cho.split("/").map(encodeURIComponent).join("/");
      let sha = null;
      try { sha = (await github(percorso)).sha; } catch (e) { if (!/404/.test(e.message)) throw e; }
      if (testo === null) {
        if (sha) await github(percorso, { method: "DELETE", body: JSON.stringify({ message: messaggio, sha }) });
      } else {
        await github(percorso, {
          method: "PUT",
          body: JSON.stringify({ message: messaggio, content: aBase64(codifica(testo)), ...(sha ? { sha } : {}) }),
        });
      }
    }
    impostaCanti(elenco);
    avviso("Salvato ✓ (sugli altri telefoni arriva entro un paio di minuti)");
    return true;
  } catch (e) {
    avviso(`Non salvato: ${e.message}`);
    return false;
  }
}

"""
patch("app.js", [
    ('"canti-prefs"', '"natale-prefs"'),
    ('"canti-chiave"', '"natale-chiave"'),
    ('"canti-scalette"', '"natale-scalette"'),
    ('"canti-ultima-scaletta"', '"natale-ultima-scaletta"'),
    ('"canti-elenco-nascosto"', '"natale-elenco-nascosto"'),
    ('document.title = "Chi canta prega due volte"', 'document.title = "Canti di Natale"'),
    ('" · Chi canta prega due volte"', '" · Canti di Natale"'),
    # nuova direttiva {spartito: 4} o {spartito: file.pdf#3}
    ('case "key": meta.key = valore; break;',
     'case "key": meta.key = valore; break;\n        case "spartito": meta.spartito = valore; break;'),
    ('  document.title = m.title + " · Canti di Natale";',
     '  const sp = $("spartito");\n'
     '  sp.hidden = !m.spartito;\n'
     '  if (m.spartito) {\n'
     '    const [file, pagina] = /^\\d+$/.test(m.spartito) ? ["Spartiti Canti di Natale.pdf", m.spartito] : m.spartito.split("#");\n'
     '    sp.href = encodeURI(file.trim()) + (pagina ? "#page=" + pagina.trim() : "");\n'
     '  }\n'
     '  document.title = m.title + " · Canti di Natale";'),
    # l'elenco segue l'ordine del libretto, non l'alfabeto
    ('CANTI = tutti.filter(c => !c.meta.preghiera)\n    .sort((a, b) => a.meta.title.localeCompare(b.meta.title, "it"));',
     'CANTI = tutti.filter(c => !c.meta.preghiera);'),
    # libretto in sola lettura: niente "Scrivi la melodia"
    ('  // online la melodia si cambia, come tutto il resto, solo con ✎ Modifica del canto\n  if (sito.attivo) {',
     '  // online la melodia si cambia, come tutto il resto, solo con ✎ Modifica del canto\n  if (sito.attivo || window.NATALE) {'),
    ('if (!sito.attivo && !canto.blocchi.some(b => b.tipo === "melodia")) {',
     'if (!window.NATALE && !sito.attivo && !canto.blocchi.some(b => b.tipo === "melodia")) {'),
    # anche qui l'app si installa e funziona senza rete
    ('    impostaCanti(window.CANTI);   // versione locale: canti in chiaro da canti.js',
     '    impostaCanti(window.CANTI);   // versione locale: canti in chiaro da canti.js\n'
     '    if (window.NATALE && "serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js");\n'
     '    // libretto di Natale: testi in chiaro, ma ✎ Modifica e + Canto salvano su GitHub con la password\n'
     '    if (window.NATALE && location.protocol === "https:") { sito.meta = { repo: "labarena/natale" }; document.body.classList.add("online"); }'),
    ('async function salvaCanto(id, testo, messaggio) {\n',
     'async function salvaCanto(id, testo, messaggio) {\n  if (window.NATALE) return salvaCantoNatale(id, testo, messaggio);\n'),
    ('function riapri(id) {', SALVA_NATALE + 'function riapri(id) {'),
])
# tag del libretto di Natale
s = (APP / "app.js").read_text(encoding="utf-8")
inizio = s.index("const GRUPPI_TAG = [")
fine = s.index("];", inizio) + 2
s = s[:inizio] + '''const GRUPPI_TAG = [
  ["Lingua", ["Italiano", "Inglese", "Spagnolo", "Polacco"]],
  ["Genere", ["Tradizionale", "Moderno"]],
  ["Carattere", ["Festoso", "Dolce"]],
];''' + s[fine:]
(APP / "app.js").write_text(s, encoding="utf-8")

# --- pdf.js -------------------------------------------------------------
patch("pdf.js", [
    ('"canti-pdf-scelte"', '"natale-pdf-scelte"'),
    ('doc.text("Chi canta prega due volte", PDF.L / 2, 92', 'doc.text("Canti di Natale", PDF.L / 2, 92'),
    ('doc.text("Sant\'Agostino", PDF.L / 2, 112', 'doc.text("Il libretto per cantare insieme", PDF.L / 2, 112'),
    ('("Chi canta prega due volte" + (titolo', '("Canti di Natale" + (titolo'),
])

# --- index.html ---------------------------------------------------------
COPERTINA = (APP / "copertina.svg").read_text(encoding="utf-8")
patch("index.html", [
    ("<title>Chi canta prega due volte</title>", "<title>Canti di Natale</title>"),
    ('<link rel="icon" href="icone/icona-192.png">', '<link rel="icon" href="icone/icona-192.png">\n<script>window.NATALE = true;</script>'),
    ('<h1><a href="#" id="torna-copertina" title="Torna alla copertina">Chi canta prega due volte</a><small>Sant’Agostino</small></h1>',
     '<h1><a href="#" id="torna-copertina" title="Torna alla copertina">Canti di Natale</a><small>Il libretto per cantare insieme</small></h1>'),
    ('''    <p class="solo-locale avviso-locale">Copia sul PC: le modifiche online si fanno dal
      <a href="https://labarena.github.io/canti/" target="_blank" rel="noopener">sito</a>.</p>
''', ""),
    ('''      <h2>Chi canta prega due volte</h2>
      <p class="citazione">Sant’Agostino</p>
      <img src="icone/copertina.jpg" alt="Due figure, uno sposo e una sposa, con una fiamma e delle note musicali" width="900" height="869">
      <p class="copertina-aiuto solo-desktop">Scegli un canto dall’elenco oppure cerca per titolo o per parole del testo.</p>''',
     '''      <h2>Canti di Natale</h2>
      <p class="citazione">Il libretto per cantare insieme</p>
      ''' + COPERTINA + '''
      <p class="copertina-aiuto">Testi con accordi per chitarra, nelle stesse tonalità degli spartiti per pianoforte.
        Con <b>−</b> e <b>+</b> cambi tonalità, con <b>Do / C</b> la notazione; 🎼 apre lo spartito.</p>
      <p class="copertina-aiuto solo-desktop">Scegli un canto dall’elenco oppure cerca per titolo o per parole del testo.</p>'''),
    ('<a id="youtube" target="_blank" rel="noopener" hidden>▶ Ascolta su YouTube</a>',
     '<a id="youtube" target="_blank" rel="noopener" hidden>▶ Ascolta su YouTube</a>\n        <a id="spartito" target="_blank" rel="noopener" hidden>🎼 Spartito per pianoforte</a>'),
    ('''    <h1>Chi canta prega due volte</h1>
    <p class="citazione">Sant’Agostino</p>
    <img src="icone/copertina.jpg" alt="" width="900" height="869">''',
     '''    <h1>Canti di Natale</h1>
    <p class="citazione">Il libretto per cantare insieme</p>'''),
    ('<script src="app.js"></script>', '<script src="canti.js"></script>\n<script src="app.js"></script>'),
])

# --- stile.css: piccole aggiunte -----------------------------------------
with open(APP / "stile.css", "a", encoding="utf-8") as f:
    f.write('''
/* === Canti di Natale ==================================================== */
.copertina-pagina svg { display: block; width: 100%; height: auto; border-radius: 6px; }
#esporta-tag, .chip-nuovo, .chip-x { display: none !important; }
#spartito { color: var(--rubrica); text-decoration: none; white-space: nowrap; }
#spartito:hover { text-decoration: underline; }
@media print { #spartito { display: none !important; } }
''')

# --- canti.js: i canti in chiaro, nell'ordine del libretto ---------------
canti = []
for p in sorted((APP / "canti").glob("*.cho")):
    canti.append({"file": re.sub(r"^\d+-", "", p.stem), "cho": f"canti/{p.name}", "testo": p.read_text(encoding="utf-8")})
(APP / "canti.js").write_text(
    "// Canti di Natale: generato da strumenti/costruisci.py a partire da canti/*.cho. Non modificare a mano.\n"
    "window.CANTI = " + json.dumps(canti, ensure_ascii=False, indent=0) + ";\n", encoding="utf-8")
print(len(canti), "canti")
