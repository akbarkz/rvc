#!/usr/bin/env python3
"""
Batch voice conversion script.
Reads voices.json and runs convert module for each entry.

Environment variables:
- VOICES_INPUT_FOLDER: Folder containing voices.json and other folders/files
"""

import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    # Get paths from environment variables
    input_folder = os.getenv("VOICES_INPUT_FOLDER")

    if not input_folder:
        print("Error: VOICES_INPUT_FOLDER environment variable not set")
        print("Usage: export VOICES_INPUT_FOLDER=/path/to/folder")
        sys.exit(1)

    # Construct path to JSON file
    json_path = Path(input_folder) / "voices.json"

    if not json_path.exists():
        print(f"Error: voices.json not found at {json_path}")
        sys.exit(1)

    # Parse JSON file
    print(f"Reading voices from: {json_path}")
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    voices = data.get("voices", [])

    if not voices:
        print("No voices found in JSON file")
        return

    print(f"Processing {len(voices)} voice(s)...")
    print(f"Output folder: {input_folder}/Дыбыстар/converted\n")

    # Process each voice
    success_count = 0
    fail_count = 0

    for i, voice in enumerate(voices, 1):
        file = voice.get("file")
        model = voice.get("model")

        if not file:
            print(f"[{i}/{len(voices)}] Skipping entry with missing 'file' field.")
            fail_count += 1
            continue

        if model:
            print(f"[{i}/{len(voices)}] Converting '{file}' using model '{model}'...")

            # Run the convert command
            try:
                result = subprocess.run(
                    ["python", "-m", "convert", model, file],
                    capture_output=True,
                    text=True,
                    cwd=Path(__file__).parent,  # Run from script directory
                )

                if result.returncode == 0:
                    print("✓ Success")
                    if result.stdout.strip():
                        print(f"  Output: {result.stdout.strip()}")
                    success_count += 1
                else:
                    print(f"✗ Error (exit code {result.returncode})")
                    if result.stderr.strip():
                        print(f"  Error: {result.stderr.strip()}")
                    fail_count += 1
            except Exception as e:
                print(f"✗ Exception: {e}")
                fail_count += 1

        else:
            print(f"[{i}/{len(voices)}] Copying '{file}' without converting...")
            try:
                src_path = Path(input_folder) / "Дыбыстар" / (file + ".m4a")
                dest_path = (
                    Path(input_folder) / "Дыбыстар" / "converted" / (file + ".m4a")
                )
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                with open(src_path, "rb") as src_file:
                    with open(dest_path, "wb") as dest_file:
                        dest_file.write(src_file.read())
                print("✓ Copied successfully")
                success_count += 1
            except Exception as e:
                print(f"✗ Exception while copying: {e}")
                fail_count += 1

        print()  # Empty line between conversions

    # Summary
    print("=" * 50)
    print("Processing complete!")
    print(f"Success: {success_count}")
    print(f"Failed: {fail_count}")
    print(f"Total: {len(voices)}")


if __name__ == "__main__":
    main()
