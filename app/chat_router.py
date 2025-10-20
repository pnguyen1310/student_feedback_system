# app/chat_router.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
import google.generativeai as genai
import os, re

from sqlalchemy.orm import Session
from .database import get_db
from .crud import save_chat_message, create_alert

# ===== sentiment hook: dùng model của bạn nếu có, fallback về heuristic =====
try:
    from .sentiment_model import predict_single  # giả định bạn có hàm này
except Exception:
    predict_single = None

NEG_HINTS = ["chán", "mệt", "stress", "nản", "khó chịu", "áp lực", "trầm cảm", "bế tắc"]
RISK_RE = re.compile(r"(tự\s*hại|tự\s*tử|muốn\s*chết|suicide|kill myself)", re.I)

def infer_sentiment(text: str) -> str:
    if predict_single:
        try:
            # kỳ vọng hàm trả 'pos'/'neg' hoặc 'POS'/'NEG'
            lab = str(predict_single(text)).lower()
            if lab.startswith("pos"): return "pos"
            if lab.startswith("neg"): return "neg"
        except Exception:
            pass
    t = text.lower()
    if any(w in t for w in NEG_HINTS): return "neg"
    if any(w in t for w in ["tuyệt","vui","ổn","ok","hiểu rồi"]): return "pos"
    return "neu"

def is_risky(text: str) -> bool:
    return bool(RISK_RE.search(text))

# ===== Gemini config =====
load_dotenv()
API_KEY  = os.getenv("GEMINI_API_KEY")
MODEL_ID = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
if not API_KEY:
    raise RuntimeError("❌ Missing GEMINI_API_KEY in .env")

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel(
    MODEL_ID,
    system_instruction=(
        "Bạn là trợ lý hỗ trợ sinh viên: đồng cảm, rõ ràng, gợi ý bước tiếp theo. "
        "Nếu là khó khăn học tập: đề xuất 2–3 bước cụ thể + 1 tài nguyên. "
        "Giữ câu trả lời ≤120 từ, tiếng Việt tự nhiên."
    )
)

router = APIRouter(prefix="/api", tags=["chatbot"])

class Turn(BaseModel):
    role: str
    content: str

class ChatIn(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    student_id: Optional[str] = None
    history: Optional[List[Turn]] = None
    student_meta: Optional[Dict[str, Any]] = None

class ChatOut(BaseModel):
    reply: str
    sentiment: str
    escalated: bool

def build_prompt(msg: str, senti: str, student_meta: Optional[Dict[str, Any]]=None) -> str:
    tone = {
        "neg": "Giọng đồng cảm, trấn an; đề xuất 2–3 bước cụ thể.",
        "pos": "Giọng tích cực, khích lệ, gợi mở nâng cao.",
        "neu": "Giọng trung tính, thực dụng, rõ ràng."
    }[senti]
    audience = f"Sinh viên (meta={student_meta})" if student_meta else "Sinh viên"
    return f"""Vai trò: Trợ lý hỗ trợ {audience}. {tone}
Ràng buộc: ≤120 từ, tiếng Việt tự nhiên, kèm bước tiếp theo cụ thể.
Tin nhắn sinh viên: \"\"\"{msg}\"\"\"
"""

@router.post("/chat", response_model=ChatOut)
def chat(payload: ChatIn, db: Session = Depends(get_db)):
    msg = (payload.message or "").strip()
    if not msg:
        raise HTTPException(400, "Empty message")

    senti = infer_sentiment(msg)
    risky = is_risky(msg)

    prompt = build_prompt(msg, senti, payload.student_meta)
    try:
        result = model.generate_content(prompt)
        text = (result.text or "").strip()
        if not text:
            raise ValueError("Empty reply")
    except Exception:
        text = "Mình hiểu bạn đang cần hỗ trợ. Hãy nêu rõ phần bạn vướng nhất, mình gợi ý từng bước ngay."

    if risky:
        text += ("\n\n⚠️ Nếu bạn đang thấy không an toàn, hãy liên hệ ngay người thân, tư vấn học đường "
                 "hoặc đường dây nóng tại địa phương.")
        create_alert(db,
                     student_id=payload.student_id,
                     conversation_id=payload.conversation_id,
                     trigger_text=msg)

    # lưu hội thoại
    save_chat_message(db, payload.conversation_id, payload.student_id, "user", msg, senti, risky)
    save_chat_message(db, payload.conversation_id, payload.student_id, "assistant", text, senti, risky)

    return ChatOut(reply=text, sentiment=senti, escalated=risky)
