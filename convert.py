import os
import sys
import torch
import numpy as np
import soundfile as sf
from dotenv import load_dotenv

load_dotenv()

if torch.backends.mps.is_available():
    # This trick tricks the RVC config into thinking there is no MPS
    torch.backends.mps.is_available = lambda: False

if len(sys.argv) != 3:
    print("Usage: python convert.py <modelname> <filename>")
    sys.exit(1)

modelname = sys.argv[1].lower()
filename = sys.argv[2]

sys.argv = [sys.argv[0]]

from infer.modules.vc.modules import VC
from configs.config import Config

BASE_DIR = "/Users/akbar/projects/Retrieval-based-Voice-Conversion-WebUI"
os.environ["weight_root"] = f"{BASE_DIR}/assets/weights"
os.environ["index_root"] = f"{BASE_DIR}/assets/indices"
os.environ["rmvpe_root"] = BASE_DIR
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

input_folder = os.getenv('VOICES_INPUT_FOLDER')

model = modelname.capitalize()
index_path = f"{os.environ['index_root']}/{model}_Pig.index"

if modelname == "peppa":
    pitch = 16
elif modelname == "grandma":
    pitch = 6
    model = "Mommy"
elif modelname == "mommy":
    pitch = 8
elif modelname == "george":
    pitch = 19
    model = "Peppa"
elif modelname == "richard":
    pitch = 20
    model = "Mommy"
elif modelname in ["daddy", "grandpa"]:
    pitch = -4
elif modelname == "suzie":
    pitch = 17
    model = "Mommy"
elif modelname == "suzie-mommy":
    pitch = 10
    model = "Mommy"
elif modelname == "rabbit":
    pitch = 3
    model = "Daddy"
else:
    sys.exit("Model name must be one of: peppa, daddy, mummy, grandpa, grandma, george")

# paths
model_file = f"{model}_Pig.pth"
path = f"{input_folder}/Дыбыстар"
input_file = f"{path}/{filename}.m4a"
output_file = f"{path}/converted/{filename}.wav"

config = Config()
config.device = "cpu"

# init VC with config
vc = VC(config)

# load your model weights and pipeline
vc.get_vc(model_file, 0, 0.33)   # <- this sets self.net_g and self.pipeline

status_msg, (out_sr, out_audio) = vc.vc_single(
    sid=0,
    input_audio_path=input_file,
    f0_up_key=pitch,
    f0_file=None,
    f0_method="rmvpe",
    file_index=index_path,
    file_index2=None,
    index_rate=0.4,
    filter_radius=3,
    resample_sr=0,
    rms_mix_rate=1.0,
    protect=0.33,
)

print("Status:", status_msg)

if out_audio is None:
    raise RuntimeError(f"vc_single failed:\n{status_msg}")

if isinstance(out_audio, list):
    out_audio = np.array(out_audio)

# ensure 2D for writing
if out_audio.ndim == 1:
    out_audio = np.expand_dims(out_audio, axis=1)

sf.write(output_file, out_audio, out_sr)
print("✅ Saved converted audio to ", output_file)
