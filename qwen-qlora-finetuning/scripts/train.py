import os

os.environ["TOKENIZERS_PARALLELISM"] = "false"

import torch

# =====================================================
# Speed up RTX 3090 (Ampere GPU)
# =====================================================

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

# =====================================================
# HuggingFace   
# =====================================================

from datasets import load_dataset

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig,
)

from peft import (
    LoraConfig,
    prepare_model_for_kbit_training,
    get_peft_model,
)

from trl import (
    SFTTrainer,
    SFTConfig,
)

# =====================================================
# CONFIG
# =====================================================

MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"

DATASET_PATH = "../dataset/chatbot_dataset.jsonl"

OUTPUT_DIR = "../outputs/qwen-ai-learning"

MAX_SEQ_LENGTH = 2048

EPOCHS = 3

LEARNING_RATE = 2e-4

BATCH_SIZE = 2

GRADIENT_ACCUMULATION = 8

# =====================================================
# Check GPU
# =====================================================

print("=" * 60)

print("CUDA Available :", torch.cuda.is_available())

if torch.cuda.is_available():
    print("GPU :", torch.cuda.get_device_name(0))
    print(
        "Memory :",
        round(
            torch.cuda.get_device_properties(0).total_memory
            / 1024**3,
            2,
        ),
        "GB",
    )

print("=" * 60)

# =====================================================
# Tokenizer
# =====================================================

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME,
    trust_remote_code=True,
)

tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "right"

# =====================================================
# Dataset
# =====================================================

dataset = load_dataset(
    "json",
    data_files=DATASET_PATH,
    split="train",
)

print(dataset)
print(dataset[0])

# =====================================================
# 4-Bit Quantization (QLoRA)
# =====================================================

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
)

# =====================================================
# Load Model
# =====================================================

print("\nLoading Qwen Model...\n")

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    quantization_config=bnb_config,
    device_map="auto",
    trust_remote_code=True,
)

model.config.use_cache = False
model.config.pretraining_tp = 1

# =====================================================
# Prepare Model
# =====================================================

model = prepare_model_for_kbit_training(model)
model.gradient_checkpointing_enable()
model.enable_input_require_grads()

# =====================================================
# LoRA Configuration
# =====================================================

peft_config = LoraConfig(

    r=16,

    lora_alpha=32,

    lora_dropout=0.05,

    bias="none",

    task_type="CAUSAL_LM",

    target_modules=[
        "q_proj",
        "k_proj",
        "v_proj",
        "o_proj",
        "gate_proj",
        "up_proj",
        "down_proj",
    ],
)

# =====================================================
# Apply LoRA
# =====================================================

model = get_peft_model(
    model,
    peft_config,
)
model.train()

print()
model.print_trainable_parameters()
print()

print("Model Ready!")
print("=" * 60)

# =====================================================
# SFT Configuration
# =====================================================

sft_config = SFTConfig(

    output_dir=OUTPUT_DIR,

    num_train_epochs=EPOCHS,

    per_device_train_batch_size=BATCH_SIZE,

    gradient_accumulation_steps=GRADIENT_ACCUMULATION,

    learning_rate=LEARNING_RATE,

    weight_decay=0.01,

    warmup_ratio=0.03,

    lr_scheduler_type="cosine",

    optim="paged_adamw_8bit",

    logging_steps=10,

    save_strategy="steps",

    save_steps=250,

    save_total_limit=2,
    
    save_safetensors=True,

    bf16=torch.cuda.is_bf16_supported(),

    fp16=not torch.cuda.is_bf16_supported(),

    gradient_checkpointing=True,

    max_grad_norm=0.3,

    report_to="tensorboard",

    remove_unused_columns=False,

    dataloader_num_workers=4,

    max_length=MAX_SEQ_LENGTH,

    packing=False,
)

# =====================================================
# Trainer
# =====================================================

trainer = SFTTrainer(
    model=model,
    args=sft_config,
    train_dataset=dataset,
    processing_class=tokenizer,
    peft_config=peft_config,
)

# =====================================================
# Training Information
# =====================================================

print("=" * 60)

print("Trainer Created Successfully")

print("=" * 60)

print()

print("Training Samples :", len(dataset))

print("Sequence Length :", MAX_SEQ_LENGTH)

print("Epochs :", EPOCHS)

print("Batch Size :", BATCH_SIZE)

print("Gradient Accumulation :", GRADIENT_ACCUMULATION)

print("Learning Rate :", LEARNING_RATE)

print("=" * 60)

# =====================================================
# Start Training
# =====================================================

print()

print("=" * 60)

print("Starting QLoRA Training...")

print("=" * 60)

trainer.train()

print()

print("=" * 60)

print("Training Finished Successfully!")

print("=" * 60)

# =====================================================
# Save LoRA Adapter
# =====================================================

print("\nSaving LoRA Adapter...\n")

trainer.save_model(OUTPUT_DIR)

tokenizer.save_pretrained(OUTPUT_DIR)

print("LoRA Adapter Saved Successfully!")

# =====================================================
# Optional: Merge LoRA with Base Model
# =====================================================

MERGE_MODEL = False

if MERGE_MODEL:

    print("\nMerging LoRA Adapter...\n")

    merged_model = model.merge_and_unload()

    MERGED_OUTPUT = OUTPUT_DIR + "-merged"

    merged_model.save_pretrained(
        MERGED_OUTPUT,
        safe_serialization=True,
    )

    tokenizer.save_pretrained(MERGED_OUTPUT)

    print("Merged Model Saved Successfully!")