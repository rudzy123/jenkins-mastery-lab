#!/usr/bin/env python3
"""Check curriculum navigation and the required sections in every phase guide."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEADINGS = [
    "## Learning objectives",
    "## Prerequisites",
    "## Concepts",
    "## Architecture context",
    "## Practical exercises",
    "## Commands",
    "## Expected outputs",
    "## Troubleshooting",
    "## Common mistakes",
    "## Security considerations",
    "## Knowledge-check questions",
    "## Hands-on challenge",
    "## Verification criteria",
    "## Completion checklist",
    "## Suggested Git commit message",
    "## Next-phase prerequisites",
]


def main() -> int:
    errors = []
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    guide = (ROOT / "GUIDE.md").read_text(encoding="utf-8")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    current = (ROOT / "docs/curriculum/CURRENT_PHASE").read_text(encoding="utf-8").strip()

    if "docs/curriculum/phase-00/GUIDE.md" not in readme:
        errors.append("README.md must link to Phase 00")
    if "GUIDE.md" not in readme:
        errors.append("README.md must point at GUIDE.md")
    for needle in ("Phase 00", "make up", "127.0.0.1:8080", "mastery checklist"):
        if needle not in guide:
            errors.append(f"GUIDE.md is missing {needle}")
    stays_on_phase = "Do not implement a later phase" in agents
    if "CURRENT_PHASE" not in agents or not stays_on_phase:
        errors.append("AGENTS.md must tell Cursor to stay on the current phase")
    if current != "00":
        errors.append(f"CURRENT_PHASE should start at 00, found {current!r}")

    for phase in range(12):
        path = ROOT / f"docs/curriculum/phase-{phase:02d}/GUIDE.md"
        text = path.read_text(encoding="utf-8")
        for heading in HEADINGS:
            if heading not in text:
                errors.append(f"{path.relative_to(ROOT)} missing {heading}")
        if "SOLUTIONS.md" not in text:
            errors.append(f"{path.relative_to(ROOT)} must point at the separated solutions")

    index = (ROOT / "docs/curriculum/README.md").read_text(encoding="utf-8")
    for phase in range(12):
        if f"phase-{phase:02d}/GUIDE.md" not in index:
            errors.append(f"curriculum index missing phase {phase:02d}")

    if errors:
        print("Documentation check failed:")
        for error in errors:
            print(f"  {error}")
        return 1
    print("Documentation check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
