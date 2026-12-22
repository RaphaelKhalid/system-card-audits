"""Reconstruct the exact three user messages from the nine source PDFs."""
import json
import sys
from hashlib import sha256
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
CARDS = {
    "opus": ("Claude Opus 5.6", "2026-12-21", ["opus"], ["rsp", "fcf"]),
    "astra": ("GPT-6.3 Astra", "2026-12-11", ["astra"], ["pf", "fgf"]),
    "carbon": ("Gemini 4 Carbon", "2026-11-10", ["gemini", "carbon"], ["fsf31"]),
}


def extract(folder, key, entry):
    path = folder / f"{key}.pdf"
    if not path.is_file():
        raise SystemExit(f"Save {entry['source']} as {path}")
    if sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{path} differs from the original PDF. Check its version.")
    text = f"\nDocument {key} {entry['source']}\n"
    with pymupdf.open(path) as doc:
        for i, page in enumerate(doc, 1):
            body = page.get_text().replace("\u200b", "").replace("\x00", "").strip()
            text += f"\n[{key} PDF p.{i}]\n{body}\n"
    return text


def rebuild(folder, output):
    meta = json.loads((ROOT / "manifest.json").read_text(encoding="utf8"))
    template = (ROOT / "prompt.txt").read_text(encoding="utf8")
    docs = {k: extract(folder, k, v) for k, v in meta["sources"].items()}
    output.mkdir(parents=True, exist_ok=True)
    for key, (target, cutoff, main, policies) in CARDS.items():
        message = template.replace("TARGET", target).replace("CUTOFF", cutoff)
        message += "\nRELEASE DOCUMENTATION\n" + "".join(docs[k] for k in main)
        message += "\nDEVELOPER POLICY REFERENCES\n" + "".join(docs[k] for k in policies)
        message += "\nEND OF DOCUMENTS. Return the single audit JSON object requested at the start.\n"
        data = message.encode("utf8")
        if sha256(data).hexdigest() != meta["packets"][key]:
            raise SystemExit(f"{key} text mismatch. Original PyMuPDF version: {meta['pymupdf']}")
        (output / f"{key}.txt").write_bytes(data)
        print(f"{key}: verified")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python rebuild.py sources packets")
    rebuild(Path(sys.argv[1]), Path(sys.argv[2]))
