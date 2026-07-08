from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not found in environment")

app = FastAPI()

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

client = Groq(api_key=GROQ_API_KEY)


class ChatRequest(BaseModel):
    input: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chatbot/input", response_model=ChatResponse)
async def chat_with_ai(data: ChatRequest):
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "user", "content": data.input}
            ],
            temperature=0.7,
            max_tokens=500,
        )

        return {
            "reply": response.choices[0].message.content
        }

    except Exception as e:
        print("GROQ ERROR:", str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Groq API error: {str(e)}"
        )
