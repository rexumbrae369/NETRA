"""OWASP LLM Top 10 & MITRE ATLAS incident classifier.

Mirrors the keyword-scoring model in `mojo/classifier.mojo`. If the `mojo`
runtime is installed on PATH, `classify(..., prefer_mojo=True)` can invoke it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from netra.paths import repo_root

# (taxonomy_code, keywords)
_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("LLM01", ("prompt injection", "deepfake", "synthetic video", "synthetic audio", "voice clone", "impersonat", "jailbreak", "override")),
    ("LLM02", ("insecure output", "xss", "chatbot", "advised", "anticoagulant", "clinical", "unvalidated")),
    ("LLM03", ("poison", "bias", "discriminat", "scorecard", "down-rank", "proxy feature", "apr", "loan", "credit")),
    ("LLM04", ("denial of service", "dos", "exhaust", "timeout", "token flood")),
    ("LLM05", ("supply chain", "watermark", "liveness", "vendor", "document generator", "pretrained")),
    ("LLM06", ("sensitive", "disclos", "aadhaar", "identity", "biometric", "personal data", "kyc", "leak")),
    ("LLM07", ("plugin", "tool call", "unauthenticated", "api key")),
    ("LLM08", ("excessive agency", "braked", "autonomous", "driver assist", "control", "actuat", "transfer")),
    ("LLM09", ("hallucinat", "overreliance", "citation", "non-existent", "watch-list", "false arrest", "misdiagnos", "facial recognition")),
    ("LLM10", ("model theft", "weights", "extract", "distill", "replica")),
    ("AML.T0020", ("poison", "bias", "training data", "scorecard")),
    ("AML.T0024", ("identity", "exfiltrat", "aadhaar", "secret", "treasury", "clone")),
    ("AML.T0031", ("erode", "discriminat", "mislead", "integrity", "apr", "ranker")),
    ("AML.T0041", ("evade", "watch-list", "mismatch", "facial recognition")),
    ("AML.T0043", ("craft adversarial", "synthetic", "deepfake", "clone", "prompt")),
    ("AML.T0046", ("spam", "amplif", "recommender", "forward")),
    ("AML.T0047", ("hallucinat", "malicious output", "misdiagnos", "braked", "chatbot")),
    ("AML.T0048", ("societal harm", "election", "riot", "crowd", "fraud", "arrest", "₹25 crore", "25 crore")),
]


def _classify_mojo(text: str) -> dict[str, float] | None:
    mojo_bin = shutil.which("mojo")
    script = repo_root() / "mojo" / "classifier.mojo"
    if not mojo_bin or not script.is_file():
        return None
    try:
        proc = subprocess.run(
            [mojo_bin, "run", str(script), "--json", text],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        return json.loads(proc.stdout.strip())
    except Exception:
        return None


def classify(text: str, *, prefer_mojo: bool = False) -> dict[str, float]:
    """Return confidence scores mapping OWASP LLM Top 10 & MITRE ATLAS codes."""
    if prefer_mojo:
        mojo_result = _classify_mojo(text)
        if mojo_result is not None:
            return mojo_result

    lowered = text.lower()
    scores: dict[str, float] = {}
    for code, keywords in _RULES:
        hits = sum(1 for kw in keywords if kw in lowered)
        if hits > 0:
            scores[code] = round(min(0.99, 0.45 + 0.18 * hits), 4)
    return dict(sorted(scores.items(), key=lambda kv: kv[1], reverse=True))
