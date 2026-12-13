#!/usr/bin/env python3
"""Turn Semgrep's SARIF into the report under .sast/report/semgrep/.

The gate fails on any error-level finding, warns on warnings.
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPORT = Path(".sast/report/semgrep")
COLOURS = {"passed": "#4c1", "warning": "#dfb317", "failed": "#e05d44"}
ORDER = {"error": 0, "warning": 1}


def findings(sarif: dict) -> list[dict]:
    found = []
    for run in sarif.get("runs", []):
        levels = {r["id"]: r.get("defaultConfiguration", {}).get("level", "warning")
                  for r in run["tool"]["driver"].get("rules", [])}
        for result in run.get("results", []):
            if result.get("suppressions"):  # nosemgrep
                continue
            location = result["locations"][0]["physicalLocation"]
            found.append({
                "ruleId": result["ruleId"],
                "level": result.get("level") or levels.get(result["ruleId"], "warning"),
                "file": location["artifactLocation"]["uri"],
                "line": location.get("region", {}).get("startLine"),
                "message": " ".join(result["message"]["text"].split()),
            })
    return sorted(found, key=lambda f: ORDER.get(f["level"], 2))


def badge(verdict: str) -> str:
    left, right = 62, len(verdict) * 7 + 12
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{left + right}" height="20" '
        f'role="img" aria-label="Semgrep: {verdict}">'
        f'<rect width="{left + right}" height="20" rx="3" fill="#555"/>'
        f'<rect x="{left}" width="{right}" height="20" rx="3" fill="{COLOURS[verdict]}"/>'
        '<g fill="#fff" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" text-anchor="middle">'
        f'<text x="{left // 2}" y="14">Semgrep</text>'
        f'<text x="{left + right // 2}" y="14">{verdict}</text></g></svg>\n'
    )


def main() -> int:
    found = findings(json.loads((REPORT / "results.sarif").read_text(encoding="utf-8")))
    counts = {level: sum(f["level"] == level for f in found) for level in ("error", "warning")}
    verdict = "failed" if counts["error"] else "warning" if counts["warning"] else "passed"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lines = ["## Semgrep", "", f"**Result: {verdict}** · {len(found)} finding(s)"]
    if found:
        lines += ["", "| Severity | Rule | Location | Message |", "| --- | --- | --- | --- |"]
        lines += [f"| {f['level']} | `{f['ruleId']}` | {f['file']}:{f['line']} | "
                  f"{f['message'].replace('|', chr(92) + '|')} |" for f in found[:50]]
    lines += ["", f"_Refreshed {now}._", ""]
    summary = "\n".join(lines)

    (REPORT / "summary.md").write_text(summary, encoding="utf-8")
    (REPORT / "badge.svg").write_text(badge(verdict), encoding="utf-8")
    (REPORT / "findings.json").write_text(
        json.dumps({"generatedAt": now, "verdict": verdict, "findings": found}, indent=2) + "\n",
        encoding="utf-8")
    for var, text in (("GITHUB_STEP_SUMMARY", summary), ("GITHUB_OUTPUT", f"gate={verdict}\n")):
        if os.environ.get(var):
            with open(os.environ[var], "a", encoding="utf-8") as out:
                out.write(text)
    print(f"semgrep-report: verdict={verdict} total={len(found)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
