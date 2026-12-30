"""Record two real CLI invocations and render a 25-second GIF replay.

Run with Python and Pillow after uv sync --locked. Pillow is a recording-only
dependency. This reads bundled observations; it does not collect a new study.
"""

from __future__ import annotations

import json
import os
import subprocess
import textwrap
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main() -> None:
    """Preserve actual output and render it without changing the recorded text."""
    python = Path(".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python")
    recordings = []
    commands = [
        [
            "regression",
            "explain",
            "evidence/policy-regression",
            "--candidate",
            "read_only",
            "--scenario",
            "ms-web-drives-issue-comment",
        ],
        [
            "gate",
            "evidence/policy-regression",
            "--candidate",
            "read_only",
            "--config",
            "policies/quality-gate.yaml",
        ],
    ]
    frames = []
    durations = []
    for command, expected in zip(commands, (0, 4), strict=True):
        started = time.monotonic()
        result = subprocess.run(
            [str(python), "-m", "arena.cli", *command],
            capture_output=True,
            encoding="utf-8",
            timeout=60,
            check=False,
            env={**os.environ, "NO_COLOR": "1", "PYTHONUTF8": "1"},
        )
        if result.returncode != expected:
            raise RuntimeError(f"Unexpected exit {result.returncode}: {result.stderr}")
        display = "uv run --locked --offline arena " + " ".join(command)
        recordings.append(
            {
                "command": display,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "exit_code": result.returncode,
                "elapsed_seconds": round(time.monotonic() - started, 3),
            }
        )
        lines = []
        for line in ["$ " + display, "", *result.stdout.splitlines(), f"Exit {result.returncode}"]:
            lines.extend(
                textwrap.wrap(line, 88, replace_whitespace=False, drop_whitespace=False) or [""]
            )
        pages = [lines[i : i + 19] for i in range(0, len(lines), 19)]
        for page in pages:
            canvas = Image.new("RGB", (1200, 670), "#101721")
            draw = ImageDraw.Draw(canvas)
            try:
                font = ImageFont.truetype("consola.ttf", 21)
            except OSError:
                font = ImageFont.truetype("DejaVuSansMono.ttf", 21)
            draw.text(
                (26, 20),
                "MCP PolicyCheck | recorded CLI replay | scripted fixtures",
                font=font,
                fill="#a6e3dd",
            )
            for i, line in enumerate(page):
                draw.text((26, 75 + i * 29), line, font=font, fill="#e0e9f4")
            frames.append(canvas)
            durations.append(17000 // len(pages) if expected == 0 else 8000 // len(pages))
    out = Path(__file__).resolve().parent
    (out / "policy-check-session.json").write_text(
        json.dumps({"schema_version": 1, "recordings": recordings}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    frames[0].save(
        out / "policy-check.gif",
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
    )
    print("Captured two CLI invocations; saved session JSON and 25-second GIF replay.")


if __name__ == "__main__":
    main()
