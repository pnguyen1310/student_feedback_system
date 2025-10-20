# app/main.py
from fastapi import FastAPI, Depends, Form, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from pathlib import Path
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import io, csv, os, re, time

from .database import Base, engine, get_db
from . import crud, sentiment_model

# ===== Gemini (Google AI Studio)
from dotenv import load_dotenv
import google.generativeai as genai

# ======================================================
# ✅ App & DB khởi tạo
# ======================================================
Base.metadata.create_all(bind=engine)
app = FastAPI(title="🎓 Student Feedback System")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ======================================================
# ✅ Cấu hình CORS (Dev)
# ======================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Dev: cho phép tất cả domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======================================================
# ✅ Mount frontend tĩnh
# ======================================================
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/frontend", StaticFiles(directory=FRONTEND_DIR), name="frontend")

@app.get("/", response_class=HTMLResponse)
def home_page():
    # hoặc: return RedirectResponse(url="/frontend/login.html", status_code=307)
    return FileResponse(FRONTEND_DIR / "login.html")

@app.get("/login.html", response_class=HTMLResponse)
def login_page():
    return FileResponse(FRONTEND_DIR / "login.html")

@app.get("/admin_dashboard.html", response_class=HTMLResponse)
def admin_dashboard_page():
    return FileResponse(FRONTEND_DIR / "admin_dashboard.html")

@app.get("/student_feedback.html", response_class=HTMLResponse)
def student_feedback_page():
    return FileResponse(FRONTEND_DIR / "student_feedback.html")

@app.get("/fb_analysis.html", response_class=HTMLResponse)
def fb_analysis_page():
    return FileResponse(FRONTEND_DIR / "fb_analysis.html")


# ======================================================
# ✅ Đăng nhập
# ======================================================
@app.post("/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=401, detail="Tài khoản không tồn tại")
    if not pwd_context.verify(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Sai mật khẩu")

    return {
        "msg": "OK",
        "role": user.role,
        "user_id": user.id,
        "class_id": user.class_id,
        "fullname": user.fullname,
    }


# ======================================================
# ✅ Admin: Class / Subject / Student / Feedback / Stats
# ======================================================
@app.get("/admin/classes")
def list_classes(db: Session = Depends(get_db)):
    return crud.get_all_classes(db)

@app.post("/admin/create_class")
def create_class(name: str = Form(...), db: Session = Depends(get_db)):
    if crud.get_class_by_name(db, name):
        raise HTTPException(status_code=400, detail="Tên lớp đã tồn tại")
    c = crud.create_class(db, name)
    return {"msg": f"Đã tạo lớp {c.name}", "id": c.id}

@app.put("/admin/classes/{class_id}")
def update_class(class_id: int, name: str = Form(...), db: Session = Depends(get_db)):
    c = crud.update_class(db, class_id, name)
    if not c:
        raise HTTPException(status_code=404, detail="Không tìm thấy lớp")
    return {"msg": "Đã cập nhật", "id": c.id, "name": c.name}

@app.delete("/admin/classes/{class_id}")
def delete_class(class_id: int, db: Session = Depends(get_db)):
    ok, reason = crud.delete_class(db, class_id)
    if not ok:
        raise HTTPException(status_code=400, detail=reason)
    return {"msg": reason}


@app.get("/admin/subjects")
def list_subjects(db: Session = Depends(get_db)):
    return crud.get_all_subjects(db)

@app.post("/admin/create_subject")
def create_subject(
    name: str = Form(...),
    teacher: str = Form(""),
    class_id: int = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    s = crud.create_subject(db, name, description, teacher, class_id)
    return {"msg": f"Đã tạo môn {s.name}", "id": s.id}

@app.put("/admin/subjects/{subject_id}")
def update_subject(
    subject_id: int,
    name: str = Form(None),
    teacher: str = Form(None),
    class_id: int = Form(None),
    description: str = Form(None),
    db: Session = Depends(get_db),
):
    s = crud.update_subject(db, subject_id, name, teacher, class_id, description)
    if not s:
        raise HTTPException(status_code=404, detail="Không tìm thấy môn học")
    return {"msg": "Đã cập nhật", "id": s.id}

@app.delete("/admin/subjects/{subject_id}")
def delete_subject(subject_id: int, db: Session = Depends(get_db)):
    ok, reason = crud.delete_subject(db, subject_id)
    if not ok:
        raise HTTPException(status_code=400, detail=reason)
    return {"msg": reason}


@app.get("/admin/students")
def list_students(db: Session = Depends(get_db)):
    return crud.get_all_students(db)

@app.post("/admin/create_user")
def create_user(
    username: str = Form(...),
    password: str = Form(...),
    fullname: str = Form(...),
    class_id: int = Form(None),
    role: str = Form("student"),
    db: Session = Depends(get_db),
):
    if crud.get_user_by_username(db, username):
        raise HTTPException(status_code=400, detail="Tên người dùng đã tồn tại")
    pwh = pwd_context.hash(password)
    u = crud.create_user(db, username, pwh, fullname, class_id, role)
    return {"msg": f"Đã tạo tài khoản {u.username}", "id": u.id}

@app.put("/admin/students/{user_id}")
def update_student(
    user_id: int,
    fullname: str = Form(None),
    class_id: int = Form(None),
    password: str = Form(None),
    db: Session = Depends(get_db),
):
    pwh = None
    if password not in (None, ""):
        pwh = pwd_context.hash(password)
    u = crud.update_student(db, user_id, fullname, class_id, pwh)
    if not u:
        raise HTTPException(status_code=404, detail="Không tìm thấy học sinh")
    return {"msg": "Đã cập nhật", "id": u.id}

@app.delete("/admin/students/{user_id}")
def delete_student(user_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_student(db, user_id)
    if not ok:
        raise HTTPException(status_code=400, detail="Không thể xóa (đã có phản hồi hoặc không tồn tại)")
    return {"msg": "Đã xóa học sinh"}


# ======================================================
# ✅ Feedback
# ======================================================
@app.post("/feedback")
def submit_feedback(
    user_id: int = Form(...),
    subject_id: int = Form(...),
    text: str = Form(...),
    db: Session = Depends(get_db),
):
    label, p_neg, p_pos = sentiment_model.predict_sentiment(text)
    fb = crud.create_feedback(db, user_id, subject_id, text, label, p_neg, p_pos)
    return {
        "feedback_id": fb.id,
        "label": label,
        "prob_neg": p_neg,
        "prob_pos": p_pos,
    }

@app.get("/feedbacks")
def list_feedbacks(limit: int = 50, db: Session = Depends(get_db)):
    return crud.get_feedbacks(db, limit=limit)

@app.get("/feedbacks/class/{class_id}")
def feedbacks_by_class(class_id: int, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_feedbacks_by_class(db, class_id, limit=limit)

@app.get("/feedbacks/user/{user_id}")
def feedbacks_by_user(
    user_id: int,
    limit: int = 100,
    order: str = "desc",
    db: Session = Depends(get_db),
):
    return crud.get_feedbacks_by_user(db, user_id, limit=limit, order=order)

@app.get("/stats")
def stats(db: Session = Depends(get_db)):
    return crud.get_stats(db)


# ======================================================
# ✅ Facebook CSV Analysis — đọc 1 cột text, phân tích toàn bộ
# ======================================================
@app.post("/fb/analyze")
async def analyze_facebook_csv(file: UploadFile = File(...)):
    raw = await file.read()
    s = raw.decode("utf-8-sig", errors="ignore")
    if not s.strip():
        raise HTTPException(status_code=400, detail="File trống hoặc không đọc được.")

    # Tự động nhận delimiter
    try:
        dialect = csv.Sniffer().sniff(s[:2048], delimiters=",;")
        delimiter = dialect.delimiter
    except Exception:
        delimiter = ","

    stream = io.StringIO(s)
    reader = csv.reader(stream, delimiter=delimiter)

    # Nhận dạng có header hay không
    first_row = next(reader, None)
    if not first_row:
        raise HTTPException(status_code=400, detail="File không có dữ liệu.")
    header_detected = all(ch.isalpha() or ch.isspace() for ch in "".join(first_row))
    if header_detected:
        rows = list(reader)
    else:
        rows = [first_row] + list(reader)

    total = pos = neg = 0
    results = []

    for row in rows:
        if not row:
            continue
        text = (row[0] or "").strip()
        if not text:
            continue
        label, p_neg, p_pos = sentiment_model.predict_sentiment(text)
        total += 1
        if label == "POS":
            pos += 1
        elif label == "NEG":
            neg += 1
        results.append({
            "text": text,
            "label": label,
            "prob_neg": round(p_neg, 4),
            "prob_pos": round(p_pos, 4)
        })

    return {
        "total": total,
        "POS": pos,
        "NEG": neg,
        "NEG_rate": (neg / total) if total else 0,
        "rows": results
    }


# ======================================================
# ✅ Chatbot Gemini — POST /api/chat
# ======================================================
# 1) Cấu hình Gemini
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL_ID = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel(
        GEMINI_MODEL_ID,
        system_instruction=(
            # ——— NEW: tone thân thiện + quy tắc khi chỉ chào hỏi ———
            "Bạn là trợ lý hỗ trợ sinh viên: ấm áp, rõ ràng, thực tế. "
            "Luôn trả lời ngắn gọn (≤120 từ), tiếng Việt tự nhiên, xưng 'mình'. "
            "Khi là khó khăn học tập: đưa 2–3 gợi ý bullet ngắn + 1 nguồn tham khảo. "
            "QUAN TRỌNG: Nếu người dùng chỉ chào hỏi (vd: 'xin chào', 'hello'), "
            "hãy đáp thân thiện như người thật, 1–2 câu: "
            "“Chào bạn 👋 Mình là trợ lý sinh viên. Mình giúp gì được cho bạn?”; "
            "KHÔNG phân tích hay phán xét tiêu cực/tích cực trong trường hợp này."
        )
    )
else:
    gemini_model = None  # để tránh lỗi nếu chưa có key

# 2) Heuristic sentiment & risk (có thể thay bằng model của bạn)
NEG_HINTS = ["chán","mệt","stress","nản","khó chịu","áp lực","trầm cảm","bế tắc"]
RISK_RE = re.compile(r"(tự\s*hại|tự\s*tử|muốn\s*chết|suicide|kill myself)", re.I)

# ——— NEW: nhận diện lời chào ———
GREET_RE = re.compile(r"^\s*(xin chào|chào|hello|hi|hey)\b", re.I | re.U)
def is_greeting(text: str) -> bool:
    return bool(GREET_RE.search(text or ""))

def infer_sentiment_simple(t: str) -> str:
    t = (t or "").lower()
    if any(w in t for w in NEG_HINTS): return "neg"
    if any(w in t for w in ["tuyệt","vui","ổn","ok","hiểu rồi"]): return "pos"
    return "neu"

def build_prompt(msg: str, senti: str) -> str:
    # ——— NEW: prompt riêng cho lời chào ———
    if is_greeting(msg):
        return (
            "Ngữ cảnh: Người dùng vừa chào bạn.\n"
            "Yêu cầu: Đáp lại lời chào thân thiện như người thật (≤25 từ), "
            "xưng 'mình', KHÔNG nhắc tiêu cực/tích cực. "
            "Kết câu bằng gợi mở: “Mình giúp gì được cho bạn?”.\n"
        )
    tone = {
        "neg": "Giọng đồng cảm, trấn an; đề xuất 2–3 bước cụ thể.",
        "pos": "Giọng tích cực, khích lệ, gợi mở nâng cao.",
        "neu": "Giọng trung tính, thực dụng, rõ ràng."
    }[senti]
    return f"""Vai trò: Trợ lý hỗ trợ sinh viên. {tone}
Ràng buộc: ≤120 từ, tiếng Việt tự nhiên, kèm bước tiếp theo cụ thể.
Tin nhắn sinh viên: \"\"\"{msg}\"\"\"\n"""

# === NGƯỠNG GATE: chỉ gọi Gemini khi NEG (theo model bạn train),
#     nhưng LUÔN cho phép gọi nếu là lời chào.
NEG_GATE_THRESHOLD = getattr(sentiment_model, "NEG_THRESHOLD", 0.60)

class ChatIn(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    student_id: Optional[str] = None

class ChatOut(BaseModel):
    reply: str
    sentiment: str
    escalated: bool
    took_ms: int

@app.post("/api/chat", response_model=ChatOut)
def api_chat(payload: ChatIn, db: Session = Depends(get_db)):
    if not gemini_model:
        raise HTTPException(status_code=500, detail="Thiếu GEMINI_API_KEY trong .env")

    start = time.time()
    msg = (payload.message or "").strip()
    if not msg:
        raise HTTPException(status_code=400, detail="Empty message")

    # 1) Dự đoán sentiment bằng model bạn train
    try:
        label, p_neg, p_pos = sentiment_model.predict_sentiment(msg)
        label_u = (label or "").upper()
        senti = "pos" if label_u == "POS" else ("neg" if label_u == "NEG" else "neu")
    except Exception:
        # Fallback: heuristic nếu model lỗi
        p_neg, p_pos = 0.0, 1.0
        senti = infer_sentiment_simple(msg)

    # 2) Gate: CHỈ gọi Gemini nếu NEG hoặc p_neg vượt ngưỡng,
    #    NGOẠI LỆ: nếu là lời chào → vẫn gọi để đáp thân thiện.
    call_gemini = is_greeting(msg) or (senti == "neg" or p_neg >= NEG_GATE_THRESHOLD)
    if not call_gemini:
        took_ms = int((time.time() - start) * 1000)
        return ChatOut(
            reply="Nội dung của bạn hiện không có dấu hiệu tiêu cực. Nếu vẫn cần hỗ trợ chi tiết, hãy mô tả rõ khó khăn để mình gợi ý từng bước nhé.",
            sentiment=senti,
            escalated=False,
            took_ms=took_ms
        )

    # 3) Gọi Gemini
    risky = bool(RISK_RE.search(msg))
    prompt = build_prompt(msg, senti)

    try:
        result = gemini_model.generate_content(prompt)
        text = (result.text or "").strip()
        if not text:
            raise ValueError("Empty reply")
    except Exception:
        text = "Chào bạn 👋 Mình là trợ lý sinh viên. Mình giúp gì được cho bạn?"

    if risky:
        text += (
            "\n\n⚠️ Nếu bạn đang thấy không an toàn, hãy liên hệ ngay người thân, tư vấn học đường "
            "hoặc đường dây nóng tại địa phương."
        )
        if hasattr(crud, "create_alert"):
            try:
                crud.create_alert(
                    db,
                    student_id=str(payload.student_id or ""),
                    conversation_id=str(payload.conversation_id or ""),
                    trigger_text=msg,
                )
            except Exception:
                pass

    # 4) Lưu log hội thoại nếu CRUD có hàm (không tác động hệ thống nếu chưa có)
    if hasattr(crud, "save_chat_message"):
        try:
            crud.save_chat_message(
                db, str(payload.conversation_id or ""), str(payload.student_id or ""),
                "user", msg, senti, risky
            )
            crud.save_chat_message(
                db, str(payload.conversation_id or ""), str(payload.student_id or ""),
                "assistant", text, senti, risky
            )
        except Exception:
            pass

    took_ms = int((time.time() - start) * 1000)
    return ChatOut(reply=text, sentiment=senti, escalated=risky, took_ms=took_ms)
