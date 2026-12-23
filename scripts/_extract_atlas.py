"""One-shot extractor. Reads the cached ATLAS 2026.10 YAML and writes mitre_atlas.json."""

import json
import re
from pathlib import Path

SRC = Path(
    r"C:\Users\ghost\.grok\agent-host-daemon\projects\C-Users-ghost-Documents-NETRA\agent-tools\86f8389d-14d3-406a-b622-45c1afc9b43f.txt"
)
OUT = Path(__file__).resolve().parents[1] / "data" / "taxonomy" / "mitre_atlas.json"

TACTIC = {
    "AML.T0000": "Reconnaissance",
    "AML.T0001": "Reconnaissance",
    "AML.T0002": "Resource Development",
    "AML.T0003": "Reconnaissance",
    "AML.T0004": "Reconnaissance",
    "AML.T0005": "AI Attack Adaptation",
    "AML.T0006": "Reconnaissance",
    "AML.T0007": "Discovery",
    "AML.T0008": "Resource Development",
    "AML.T0010": "Initial Access",
    "AML.T0011": "Execution",
    "AML.T0012": "Initial Access",
    "AML.T0013": "Discovery",
    "AML.T0014": "Discovery",
    "AML.T0015": "Defense Evasion",
    "AML.T0016": "Resource Development",
    "AML.T0017": "Resource Development",
    "AML.T0018": "AI Attack Adaptation",
    "AML.T0020": "Resource Development",
    "AML.T0021": "Resource Development",
    "AML.T0024": "Exfiltration",
    "AML.T0025": "Exfiltration",
    "AML.T0029": "Impact",
    "AML.T0031": "Impact",
    "AML.T0034": "Impact",
    "AML.T0035": "Collection",
    "AML.T0036": "Collection",
    "AML.T0037": "Collection",
    "AML.T0040": "AI Model Access",
    "AML.T0041": "AI Model Access",
    "AML.T0042": "AI Attack Staging",
    "AML.T0043": "AI Attack Staging",
    "AML.T0044": "AI Model Access",
    "AML.T0046": "Impact",
    "AML.T0047": "Impact",
    "AML.T0048": "Impact",
    "AML.T0049": "Initial Access",
    "AML.T0050": "Execution",
}


def clean_description(raw: str) -> str:
    text = raw.strip()
    if text.startswith("'") or text.startswith('"'):
        text = text[1:]
    text = text.replace("''", "'")
    if text.endswith("'"):
        text = text[:-1]
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()


def main() -> None:
    body = SRC.read_text(encoding="utf-8").split("\ntechniques:\n", 1)[1]
    parts = re.split(r"\n (?=AML\.T)", "\n" + body)
    rows = []
    seen = set()
    for part in parts:
        match = re.match(r"(AML\.T\d+)(\.\d+)?:", part)
        if not match or match.group(2):
            continue
        technique_id = match.group(1)
        number = int(technique_id.split("T")[1])
        if number > 50 or technique_id in seen:
            continue
        if "\n description:" not in "\n" + part:
            continue
        seen.add(technique_id)
        name = re.search(r"name: (.+)", part).group(1).strip()
        desc_match = re.search(
            r"description: (.*?)\n (?:references|platforms|attack-reference|id|maturity):",
            part,
            re.S,
        )
        if not desc_match:
            raise SystemExit(f"no description for {technique_id}")
        rows.append(
            {
                "id": technique_id,
                "name": name,
                "tactic": TACTIC.get(technique_id, "ATLAS"),
                "description": clean_description(desc_match.group(1)),
            }
        )
    rows.sort(key=lambda row: row["id"])
    present = {row["id"] for row in rows}
    payload = {
        "catalog": "MITRE ATLAS",
        "version": "2026.10",
        "source": "https://atlas.mitre.org/",
        "note": "Parent techniques from AML.T0000 through AML.T0050 in ATLAS 2026.10. Identifiers that catalog does not define are listed in missing_ids and are not invented.",
        "missing_ids": [f"AML.T{n:04d}" for n in range(51) if f"AML.T{n:04d}" not in present],
        "techniques": rows,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"wrote {len(rows)} techniques")


if __name__ == "__main__":
    main()
