#!/usr/bin/env python3
"""Rebuild MP3 containers without re-encoding audio.

Original files are never modified. Successful outputs are written to
../rebuilt_tracks. Requires ffmpeg on PATH.
"""
from pathlib import Path
import shutil
import subprocess
import sys

SOURCE_DIR = Path(".")
OUTPUT_DIR = SOURCE_DIR / ".." / "rebuilt_tracks"


def main() -> int:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        print("[ERROR] ffmpeg was not found on PATH.", file=sys.stderr)
        return 2

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(
        path for path in SOURCE_DIR.iterdir()
        if path.is_file() and path.suffix.lower() == ".mp3"
    )
    total = len(files)
    print(f"[SYSTEM] Found {total} target tracks. Commencing stream remux...")

    succeeded = []
    failed = []

    for index, source in enumerate(files, start=1):
        destination = OUTPUT_DIR / f"track_{index:04d}_fixed.mp3"
        command = [
            ffmpeg, "-nostdin", "-y", "-i", str(source),
            "-map", "0:a:0", "-c:a", "copy", "-map_metadata", "-1",
            str(destination),
        ]

        try:
            result = subprocess.run(
                command, check=True, stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE, text=True,
            )
            if not destination.is_file() or destination.stat().st_size == 0:
                raise RuntimeError("ffmpeg returned success but output is missing or empty")
            succeeded.append(source.name)
        except (subprocess.CalledProcessError, OSError, RuntimeError) as exc:
            failed.append(source.name)
            detail = getattr(exc, "stderr", None) or str(exc)
            print(f"[ERR] {source.name}: {detail.strip()}", file=sys.stderr)

        if index % 50 == 0 or index == total:
            print(f"[PROCESSING] {index}/{total} examined; {len(succeeded)} rebuilt; {len(failed)} failed.")

    print(f"[SUMMARY] {len(succeeded)} rebuilt; {len(failed)} failed.")
    print(f"[OUTPUT] {OUTPUT_DIR.resolve()}")

    if failed:
        print("[WARNING] Review failed tracks before treating the batch as complete.", file=sys.stderr)
        return 1
    print("[SUCCESS] All discovered tracks were remuxed. Originals were preserved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
