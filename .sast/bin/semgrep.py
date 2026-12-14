#!/usr/bin/env python3
"""Run Semgrep and write its report, the same way locally and in CI.

  semgrep.py scan   scan the worktree, save the report and print it
  semgrep.py show   print the saved report and whether it is still current

The gate fails on any error-level finding, warns on warnings.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import textwrap
from datetime import datetime, timezone
from pathlib import Path

# Semgrep 1.189.0
IMAGE = "docker.io/semgrep/semgrep@sha256:2408c330d17e5454690bb878ecbe48161ca20dca131c763128f0dc4b01e27d40"
# Git-ignored; CI overrides it with the committed .sast/report/semgrep.
LOCAL_REPORT = ".sast/local/semgrep"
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


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def state() -> dict:
    return {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))}


def describe(at: dict) -> str:
    return f"commit {at['commit'][:12]}" + (" + uncommitted changes" if at["dirty"] else ", clean worktree")


def scan(tool: str, report: Path) -> None:
    report.mkdir(parents=True, exist_ok=True)
    partial = report / "results.partial.sarif"
    partial.unlink(missing_ok=True)
    command = [tool, "run", "--rm", "--security-opt", "label=disable",
               "-v", f"{Path.cwd()}:/src", "-w", "/src", IMAGE,
               "semgrep", "scan", "--config", "p/default", "--metrics=off", "--quiet",
               f"--sarif-output={partial.as_posix()}"]
    done = subprocess.run(command, capture_output=True, text=True)
    # A failed scan must not overwrite the previous report.
    if done.returncode or not partial.exists():
        sys.exit(f"semgrep: scan failed (exit {done.returncode})\n{done.stderr or done.stdout}")
    partial.replace(report / "results.sarif")


def write_report(report: Path, at: dict) -> dict:
    found = findings(json.loads((report / "results.sarif").read_text(encoding="utf-8")))
    counts = {level: sum(f["level"] == level for f in found) for level in ("error", "warning")}
    verdict = "failed" if counts["error"] else "warning" if counts["warning"] else "passed"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data = {"generatedAt": now, **at, "verdict": verdict, "findings": found}

    lines = ["## Semgrep", "", f"**Result: {verdict}** · {len(found)} finding(s) · {describe(at)}"]
    if found:
        lines += ["", "| Severity | Rule | Location | Message |", "| --- | --- | --- | --- |"]
        lines += [f"| {f['level']} | `{f['ruleId']}` | {f['file']}:{f['line']} | "
                  f"{f['message'].replace('|', chr(92) + '|')} |" for f in found[:50]]
    lines += ["", f"_Refreshed {now}._", ""]

    (report / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    (report / "badge.svg").write_text(badge(verdict), encoding="utf-8")
    (report / "findings.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for var, text in (("GITHUB_STEP_SUMMARY", "\n".join(lines)), ("GITHUB_OUTPUT", f"gate={verdict}\n")):
        if os.environ.get(var):
            with open(os.environ[var], "a", encoding="utf-8") as out:
                out.write(text)
    return data


def show(report: Path, data: dict) -> None:
    width = min(shutil.get_terminal_size().columns, 100)
    colour = sys.stdout.isatty() and "NO_COLOR" not in os.environ
    codes = {"error": "31", "failed": "31", "warning": "33", "passed": "32"}

    def paint(word: str) -> str:
        return f"\033[1;{codes.get(word, '36')}m{word.upper()}\033[0m" if colour else word.upper()

    print(f"Semgrep: {paint(data['verdict'])}, {len(data['findings'])} finding(s)")
    print(f"Scanned {data['generatedAt']} at {describe(data)}")
    for f in data["findings"]:
        print(f"\n{paint(f['level'])}  {f['file']}:{f['line']}")
        print(f"  {f['ruleId']}")
        print(textwrap.fill(f["message"], width, initial_indent="  ", subsequent_indent="  "))
    print(f"\nSaved in {report.as_posix()}/ (summary.md, findings.json, results.sarif)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["scan", "show"])
    parser.add_argument("--tool", default="docker", help="container tool (default: docker)")
    args = parser.parse_args()
    os.chdir(git("rev-parse", "--show-toplevel"))
    report = Path(os.environ.get("SEMGREP_REPORT_DIR", LOCAL_REPORT))

    if args.action == "scan":
        at = state()
        scan(args.tool, report)
        data = write_report(report, at)
    else:
        saved = report / "findings.json"
        if not saved.exists():
            sys.exit("semgrep: no saved report; run `just test_sast`")
        data = json.loads(saved.read_text(encoding="utf-8"))
    show(report, data)
    if args.action == "show":
        now = state()
        if now["commit"] != data["commit"] or now["dirty"] or data["dirty"]:
            print(f"May be out of date: the worktree is now at {describe(now)}. Run `just test_sast`.")
        return 0
    # CI enforces the gate in its own step, after the report is uploaded.
    return int(data["verdict"] == "failed" and not os.environ.get("CI"))


if __name__ == "__main__":
    sys.exit(main())
