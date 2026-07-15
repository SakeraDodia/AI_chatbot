from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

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

LORA_MODEL = "../qwen-qlora-finetuning/outputs/qwen-ai-learning"

# =====================================================
# FastAPI
# =====================================================

app = FastAPI(
    title="AI Chatbot API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# Request Model
# =====================================================

class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


# =====================================================
# Load Tokenizer
# =====================================================

print("=" * 60)
print("Loading Tokenizer...")
print("=" * 60)

tokenizer = AutoTokenizer.from_pretrained(
    BASE_MODEL,
    trust_remote_code=True,
)

tokenizer.pad_token = tokenizer.eos_token

# =====================================================
# Load Base Model
# =====================================================

print("=" * 60)
print("Loading Base Model...")
print("=" * 60)

model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    device_map="auto",
    trust_remote_code=True,
)

# =====================================================
# Load LoRA Adapter
# =====================================================

print("=" * 60)
print("Loading LoRA Adapter...")
print("=" * 60)

model = PeftModel.from_pretrained(
    model,
    LORA_MODEL,
)

model.eval()

print("=" * 60)
print("Model Loaded Successfully")
print("=" * 60)

# =====================================================
# Health Check
# =====================================================

@app.get("/")
def root():
    return {
        "status": "running",
        "model": "Qwen2.5-3B + LoRA"
    }


# =====================================================
# Chat Endpoint
# =====================================================

@app.post("/chat")
def chat(request: ChatRequest):

    print("=" * 50)
    print("REQUEST RECEIVED:", request.message)
    print("=" * 50)
    
    messages = [
        {
            "role": "user",
            "content": request.message,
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
    )

    inputs = {k: v.to(model.device) for k, v in inputs.items()}

    with torch.no_grad():

        outputs = model.generate(

        **inputs,

        max_new_tokens=256,

        do_sample=True,

        temperature=0.7,

        top_p=0.9,

        repetition_penalty=1.1,

        pad_token_id=tokenizer.eos_token_id,

        eos_token_id=tokenizer.eos_token_id,

    )
        

    generated_tokens = outputs[0][inputs["input_ids"].shape[-1]:]

    answer = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True,
    ).strip()

    return ChatResponse(response=answer)