from pathlib import Path

from dotenv import load_dotenv
from fastapi import Body, FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from services.chat import build_local_stylist_reply
from services.outfits import search_outfits_payload

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Server running"}


@app.get("/outfits")
def get_outfits(
    query: str,
    per_page: int = Query(default=50, ge=1, le=100),
    page: int = Query(default=1, ge=1),
    category: str | None = Query(default=None),
    gender: str | None = Query(default=None),
):
    return search_outfits_payload(query=query, per_page=per_page, page=page, category=category, gender=gender)


@app.post("/chat")
def chat(message: dict = Body(...)):
    user_text = str(message.get("message", "")).strip()
    history = message.get("history", [])
    if not isinstance(history, list):
        history = []
    if not user_text:
        return {"reply": "Tell me your occasion and vibe, and I will suggest an outfit."}

    reply = build_local_stylist_reply(user_text, history)
    return {
        "reply": reply,
        "mode": "local",
        "image": "",
    }
