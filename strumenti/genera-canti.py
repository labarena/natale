"""Rigenera canti.js dai file canti/*.cho (l'ordine dei file è l'ordine del libretto).

Uso, dalla cartella dell'app:  python strumenti/genera-canti.py
"""
import json, re
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
canti = [{"file": re.sub(r"^\d+-", "", p.stem), "cho": f"canti/{p.name}", "testo": p.read_text(encoding="utf-8")}
         for p in sorted((APP / "canti").glob("*.cho"))]
(APP / "canti.js").write_text(
    "// Canti di Natale: generato da strumenti/costruisci.py a partire da canti/*.cho. Non modificare a mano.\n"
    "window.CANTI = " + json.dumps(canti, ensure_ascii=False, indent=0) + ";\n", encoding="utf-8")
print(len(canti), "canti in canti.js")
