import os
import subprocess

# folder with your mp3 files
folder = "/Users/akbar/Music/kazakh_dataset"
output_folder = "/Users/akbar/Music/kazakh_dataset_resampled"

os.makedirs(output_folder, exist_ok=True)

for filename in os.listdir(folder):
    if filename.lower().endswith(".m4a"):
        input_path = os.path.join(folder, filename)
        output_name = os.path.splitext(filename)[0] + ".wav"
        output_path = os.path.join(output_folder, output_name)

        # ffmpeg command
        cmd = [
            "ffmpeg",
            "-y",  # overwrite if exists
            "-i",
            input_path,  # input file
            "-ar",
            "48000",  # resample to 48 kHz
            "-ac",
            "1",  # mono
            "-acodec",
            "pcm_s16le",  # WAV format
            output_path,
        ]

        print(f"Converting {filename} → {output_name}")
        subprocess.run(cmd, check=True)

print("✅ All files converted to 16kHz WAV")
