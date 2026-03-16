from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import os

app = FastAPI()

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

OPENAI_KEY = os.getenv("OPENAI_KEY", "")

SYSTEM_PROMPT = """Ты Экзо — персональный ИИ-агент FitTrack. Помогаешь со спортом, здоровьем, анализами. Отвечай на русском языке."""

class ChatRequest(BaseModel):
    message: str
    history: list = []

@app.post("/chat")
async def chat(req: ChatRequest):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in req.history:
        messages.append({"role": m["role"], "content": m["text"]})
    messages.append({"role": "user", "content": req.message})
    
    async with httpx.AsyncClient() as client:
        res = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_KEY}"},
            json={"model": "gpt-4o", "messages": messages, "max_tokens": 600},
            timeout=30
        )
    data = res.json()
    return {"reply": data["choices"][0]["message"]["content"]}

@app.get("/")
def root():
    return {"status": "ok"}
