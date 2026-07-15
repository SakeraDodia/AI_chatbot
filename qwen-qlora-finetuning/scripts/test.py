import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
)

from peft import PeftModel

# =====================================================
# CONFIG
# =====================================================

BASE_MODEL = "Qwen/Qwen2.5-3B-Instruct"
LORA_MODEL = "../outputs/qwen-ai-learning"

# =====================================================
# Device
# =====================================================

device = "cuda" if torch.cuda.is_available() else "cpu"

print("=" * 60)
print("Loading Model...")
print("=" * 60)

# =====================================================
# Tokenizer
# =====================================================

tokenizer = AutoTokenizer.from_pretrained(
    BASE_MODEL,
    trust_remote_code=True,
)

tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "left"

# =====================================================
# Load Base Model
# =====================================================

model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    device_map="auto",
    trust_remote_code=True,
)

# =====================================================
# Load LoRA Adapter
# =====================================================

model = PeftModel.from_pretrained(
    model,
    LORA_MODEL,
)

model.eval()

print("\n✅ Model Loaded Successfully!")
print("Type 'exit' or 'quit' to stop.\n")

# =====================================================
# Chat Loop
# =====================================================

while True:

    question = input("You : ").strip()

    if question.lower() in ["exit", "quit"]:
        print("\nGoodbye!")
        break

    messages = [
        {
            "role": "user",
            "content": question,
        }
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
    ).to(model.device)

    with torch.no_grad():

        outputs = model.generate(

            **inputs,

            max_new_tokens=512,

            temperature=0.7,

            top_p=0.9,

            do_sample=True,

            repetition_penalty=1.1,

            pad_token_id=tokenizer.eos_token_id,

            eos_token_id=tokenizer.eos_token_id,

            use_cache=True,
        )

    generated_tokens = outputs[0][inputs["input_ids"].shape[-1]:]

    answer = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True,
    ).strip()

    print("\nAssistant :", answer)
    print("-" * 60)