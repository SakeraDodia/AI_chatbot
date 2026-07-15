import torch

# =====================================================
# Model Configuration
# =====================================================

BASE_MODEL = "Qwen/Qwen2.5-3B-Instruct"

LORA_MODEL = "./outputs/qwen-ai-learning"

MAX_NEW_TOKENS = 512

TEMPERATURE = 0.7

TOP_P = 0.9

REPETITION_PENALTY = 1.1

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"