"""Verification runner for R15-T043 that records inputs, results, and tool versions."""

from __future__ import annotations

import json
from pathlib import Path
import platform
import re
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
LAB_DIR = REPO_ROOT / "3-transport" / "lessons" / "4-geofences" / "applied-labs" / "r15-t043"
WORK_DIR = Path(__file__).resolve().parent


def run_cmd(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def main() -> int:
    unittest_cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        "3-transport/lessons/4-geofences/applied-labs/r15-t043",
        "-p",
        "test_*.py",
        "-v",
    ]
    unittest_proc = run_cmd(unittest_cmd)
    if unittest_proc.returncode != 0:
        sys.stderr.write(unittest_proc.stdout + unittest_proc.stderr)
        return unittest_proc.returncode or 1

    combined_unittest_out = unittest_proc.stdout + unittest_proc.stderr
    ran_match = re.search(r"Ran\s+(\d+)\s+test", combined_unittest_out)
    test_count = int(ran_match.group(1)) if ran_match else 0
    if test_count <= 0:
        raise AssertionError("Expected a non-zero test count from unittest.")

    example_cmd = [
        sys.executable,
        "3-transport/lessons/4-geofences/applied-labs/r15-t043/example.py",
        "--json",
    ]
    example_proc = run_cmd(example_cmd)
    if example_proc.returncode != 0:
        sys.stderr.write(example_proc.stdout + example_proc.stderr)
        return example_proc.returncode or 1

    example_data = json.loads(example_proc.stdout)
    for row in example_data["results"]:
        if not row["approaches_agree"] or row["matches_expected"] is not True:
            raise AssertionError(f"Row failed verification: {row}")

    # Fresh-process negative check: deliberate wrong expected result must exit non-zero.
    neg_cmd = [
        sys.executable,
        "-c",
        (
            "import sys; sys.path.insert(0, '3-transport/lessons/4-geofences/applied-labs/r15-t043'); "
            "import example; "
            "bad = dict(example.EXPECTED_RESULTS_TABLE); bad['outside_north'] = 'inside'; "
            "example.verify_comparison(example.compare_approaches(example.DEFAULT_FIXTURES, bad))"
        ),
    ]
    neg_proc = run_cmd(neg_cmd)
    if neg_proc.returncode == 0:
        raise AssertionError("Deliberate wrong result unexpectedly exited with code 0.")

    git_proc = run_cmd(["git", "--version"])
    git_version = git_proc.stdout.strip() if git_proc.returncode == 0 else "unavailable"

    evidence = {
        "task_id": "R15-T043",
        "disclaimer": example_data["disclaimer"],
        "bounds": example_data["bounds"],
        "tool_versions": {
            "python": sys.version.split()[0],
            "git": git_version,
            "platform": platform.platform(),
        },
        "checks": {
            "unittest": {
                "command": " ".join(
                    [
                        "python3",
                        "-m",
                        "unittest",
                        "discover",
                        "-s",
                        "3-transport/lessons/4-geofences/applied-labs/r15-t043",
                        "-p",
                        '"test_*.py"',
                        "-v",
                    ]
                ),
                "returncode": unittest_proc.returncode,
                "test_count": test_count,
                "output": combined_unittest_out.strip(),
            },
            "example_cli": {
                "command": "python3 3-transport/lessons/4-geofences/applied-labs/r15-t043/example.py --json",
                "returncode": example_proc.returncode,
            },
            "negative_wrong_result_check": {
                "returncode": neg_proc.returncode,
                "failed_as_expected": neg_proc.returncode != 0,
            },
        },
        "inputs_expected_vs_actual": example_data["results"],
    }

    (WORK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        "# Verification Evidence — R15-T043",
        "",
        f"> {example_data['disclaimer']}",
        "",
        "> Note: Keep `work/R15-T043/` out of any later upstream PR.",
        "",
        "## Tool Versions",
        f"- Python: `{evidence['tool_versions']['python']}`",
        f"- Git: `{evidence['tool_versions']['git']}`",
        f"- Platform: `{evidence['tool_versions']['platform']}`",
        "",
        "## Inputs, Expected vs. Actual Results",
        "",
        "| Label | Input `(lat, lon)` | Expected | Direct (Actual) | Independent (Actual) | Agree |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in example_data["results"]:
        md_lines.append(
            f"| `{row['label']}` | `({row['lat']}, {row['lon']})` | `{row['expected']}` | "
            f"`{row['direct']}` | `{row['independent']}` | `{row['approaches_agree'] and row['matches_expected']}` |"
        )
    md_lines.extend(
        [
            "",
            "## Check Runs",
            f"- `unittest`: `{test_count}` tests passed (exit code `{unittest_proc.returncode}`)",
            f"- `example.py --json`: exit code `{example_proc.returncode}`",
            f"- Deliberate wrong-result check: exited non-zero as expected (exit code `{neg_proc.returncode}`)",
            "",
            "```text",
            combined_unittest_out.strip(),
            "```",
        ]
    )
    (WORK_DIR / "README.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Verified {test_count} tests and {len(example_data['results'])} fixture records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
