#!/bin/bash
# === Fine-tune Peppa Pig model with your 10 min Kazakh dataset ===

# Path to dataset (all your .wav files inside)
DATASET_DIR="/Users/akbar/Music/kazakh_dataset_resampled"

# Where to save logs and checkpoints
LOG_DIR="./logs/peppa_kz"

# Pretrained model you downloaded/unzipped from Hugging Face
PRETRAINED_MODEL="./assets/weights/Peppa_Pig.pth"

# Training parameters
EPOCHS=200
BATCH_SIZE=4
SR=48000

# 1. Preprocess audio (extract features, generate training data)
# python infer/modules/train/preprocess.py "$DATASET_DIR" "$SR" 4 "$LOG_DIR" 1 0
# Do this from Web UI instead

# 2. Extract pitch features (f0)
python infer/modules/train/extract/extract_f0_print.py "$LOG_DIR" 4 rmvpe

# 3. Extract spectral features
python infer/modules/train/extract_feature_print.py \
  -w "$DATASET_DIR" \
  -s "$SR" \
  -n 1 \
  -t 0

# 4. Train (resume from pretrained Peppa Pig model)
python infer/modules/train/train.py \
  -e "$EPOCHS" \
  -b "$BATCH_SIZE" \
  -sr "$SR" \
  -p "$PRETRAINED_MODEL" \
  -l "$LOG_DIR"

echo "✅ Training complete. Your fine-tuned model is at: $LOG_DIR/final_model.pth"
