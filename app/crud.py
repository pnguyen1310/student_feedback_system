from __future__ import annotations
from typing import List, Dict, Tuple, Optional
from datetime import datetime

from sqlalchemy.orm import Session, joinedload

from . import models
from .models import ChatMessage, Alert
# ======================== USER (HỌC SINH / ADMIN) ========================

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(
    db: Session,
    username: str,
    password_hash: str,
    fullname: str,
    class_id: Optional[int] = None,
    role: str = "student",
) -> models.User:
    user = models.User(
        username=username,
        password_hash=password_hash,
        fullname=fullname,
        role=role,
        class_id=class_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_all_students(db: Session, limit: int = 200, offset: int = 0) -> List[Dict]:
    rows = (
        db.query(models.User)
          .options(joinedload(models.User.class_))
          .filter(models.User.role == "student")
          .order_by(models.User.id.desc())
          .offset(offset)
          .limit(limit)
          .all()
    )
    return [
        {
            "id": r.id,
            "username": r.username,
            "fullname": r.fullname,
            "class_id": r.class_id,
            "class_name": r.class_.name if r.class_ else None,
        }
        for r in rows
    ]

def update_student(
    db: Session,
    user_id: int,
    fullname: Optional[str] = None,
    class_id: Optional[int] = None,
    password_hash: Optional[str] = None,
) -> Optional[models.User]:
    u = db.get(models.User, user_id)
    if not u:
        return None
    if fullname is not None:
        u.fullname = fullname
    if class_id is not None:
        u.class_id = class_id
    if password_hash:
        u.password_hash = password_hash
    db.commit()
    db.refresh(u)
    return u

def can_delete_student(db: Session, user_id: int) -> bool:
    # Không xóa nếu đã có feedback
    cnt = db.query(models.Feedback).filter(models.Feedback.user_id == user_id).count()
    return cnt == 0

def delete_student(db: Session, user_id: int) -> bool:
    u = db.get(models.User, user_id)
    if not u:
        return False
    if not can_delete_student(db, user_id):
        return False
    db.delete(u)
    db.commit()
    return True


# ============================== CLASS (LỚP) ==============================

def create_class(db: Session, name: str) -> models.Class:
    existed = db.query(models.Class).filter(models.Class.name == name).first()
    if existed:
        return existed
    c = models.Class(name=name)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

def get_all_classes(db: Session, limit: int = 200, offset: int = 0) -> List[Dict]:
    rows = (
        db.query(models.Class)
          .options(joinedload(models.Class.students))
          .order_by(models.Class.id.desc())
          .offset(offset)
          .limit(limit)
          .all()
    )
    return [
        {"id": c.id, "name": c.name, "student_count": len(c.students)} for c in rows
    ]

def get_class_by_name(db: Session, name: str) -> Optional[models.Class]:
    return db.query(models.Class).filter(models.Class.name == name).first()

def update_class(db: Session, class_id: int, name: str) -> Optional[models.Class]:
    c = db.get(models.Class, class_id)
    if not c:
        return None
    c.name = name
    db.commit()
    db.refresh(c)
    return c

def can_delete_class(db: Session, class_id: int) -> Tuple[bool, str]:
    stu_cnt = db.query(models.User).filter(models.User.class_id == class_id).count()
    sub_cnt = db.query(models.Subject).filter(models.Subject.class_id == class_id).count()
    if stu_cnt > 0:
        return False, "Lớp còn học sinh — hãy chuyển lớp hoặc xóa học sinh trước"
    if sub_cnt > 0:
        return False, "Lớp còn môn học — hãy xóa/di chuyển môn trước"
    return True, ""

def delete_class(db: Session, class_id: int) -> Tuple[bool, str]:
    c = db.get(models.Class, class_id)
    if not c:
        return False, "Không tìm thấy lớp"
    ok, reason = can_delete_class(db, class_id)
    if not ok:
        return False, reason
    db.delete(c)
    db.commit()
    return True, "Đã xóa lớp"


# ============================ SUBJECT (MÔN) ==============================

def create_subject(
    db: Session, name: str, description: str, teacher: str, class_id: int
) -> models.Subject:
    s = models.Subject(
        name=name, description=description, teacher=teacher, class_id=class_id
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

def get_all_subjects(db: Session, limit: int = 500, offset: int = 0) -> List[Dict]:
    rows = (
        db.query(models.Subject)
          .options(joinedload(models.Subject.class_))
          .order_by(models.Subject.id.desc())
          .offset(offset)
          .limit(limit)
          .all()
    )
    return [
        {
            "id": s.id,
            "name": s.name,
            "teacher": s.teacher,
            "class_id": s.class_id,
            "class_name": s.class_.name if s.class_ else None,
        }
        for s in rows
    ]

def get_subjects_by_class(db: Session, class_id: int) -> List[Dict]:
    rows = (
        db.query(models.Subject)
          .filter(models.Subject.class_id == class_id)
          .order_by(models.Subject.id.desc())
          .all()
    )
    return [{"id": s.id, "name": s.name, "teacher": s.teacher} for s in rows]

def update_subject(
    db: Session,
    subject_id: int,
    name: Optional[str] = None,
    teacher: Optional[str] = None,
    class_id: Optional[int] = None,
    description: Optional[str] = None,
) -> Optional[models.Subject]:
    s = db.get(models.Subject, subject_id)
    if not s:
        return None
    if name is not None:
        s.name = name
    if teacher is not None:
        s.teacher = teacher
    if class_id is not None:
        s.class_id = class_id
    if description is not None:
        s.description = description
    db.commit()
    db.refresh(s)
    return s

def can_delete_subject(db: Session, subject_id: int) -> bool:
    cnt = db.query(models.Feedback).filter(models.Feedback.subject_id == subject_id).count()
    return cnt == 0

def delete_subject(db: Session, subject_id: int) -> Tuple[bool, str]:
    s = db.get(models.Subject, subject_id)
    if not s:
        return False, "Không tìm thấy môn học"
    if not can_delete_subject(db, subject_id):
        return False, "Môn đã có phản hồi — không thể xóa"
    db.delete(s)
    db.commit()
    return True, "Đã xóa môn học"


# =============================== FEEDBACK ================================

def create_feedback(
    db: Session,
    user_id: int,
    subject_id: int,
    text: str,
    label: str,
    prob_neg: float,
    prob_pos: float,
) -> models.Feedback:
    fb = models.Feedback(
        user_id=user_id,
        subject_id=subject_id,
        text=text,
        label=label,
        prob_neg=prob_neg,
        prob_pos=prob_pos,
        created_at=datetime.utcnow(),  # dự phòng nếu DB chưa default
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return fb

def _to_feedback_dict(f: models.Feedback) -> Dict:
    ts = f.created_at.isoformat(timespec="seconds") if f.created_at else ""
    return {
        "id": f.id,
        "user_id": f.user_id,
        "subject_id": f.subject_id,
        "student": f.user.fullname if f.user else None,
        "subject": f.subject.name if f.subject else None,
        "text": f.text,
        "label": f.label,
        "prob_neg": f.prob_neg,
        "prob_pos": f.prob_pos,
        "created_at": ts,
    }

def get_feedbacks(
    db: Session, limit: int = 50, offset: int = 0, order: str = "desc"
) -> List[Dict]:
    q = db.query(models.Feedback).options(
        joinedload(models.Feedback.user),
        joinedload(models.Feedback.subject),
    )
    q = q.order_by(
        models.Feedback.created_at.asc() if order == "asc"
        else models.Feedback.created_at.desc()
    )
    rows = q.offset(offset).limit(limit).all()
    return [_to_feedback_dict(f) for f in rows]

def get_feedbacks_by_class(
    db: Session, class_id: int, limit: int = 100, offset: int = 0, order: str = "desc"
) -> List[Dict]:
    q = (
        db.query(models.Feedback)
          .join(models.User)
          .options(joinedload(models.Feedback.user), joinedload(models.Feedback.subject))
          .filter(models.User.class_id == class_id)
    )
    q = q.order_by(
        models.Feedback.created_at.asc() if order == "asc"
        else models.Feedback.created_at.desc()
    )
    rows = q.offset(offset).limit(limit).all()
    return [_to_feedback_dict(f) for f in rows]

def get_feedbacks_by_user(
    db: Session, user_id: int, limit: int = 100, offset: int = 0, order: str = "desc"
) -> List[Dict]:
    q = (
        db.query(models.Feedback)
          .options(joinedload(models.Feedback.user), joinedload(models.Feedback.subject))
          .filter(models.Feedback.user_id == user_id)
    )
    q = q.order_by(
        models.Feedback.created_at.asc() if order == "asc"
        else models.Feedback.created_at.desc()
    )
    rows = q.offset(offset).limit(limit).all()
    return [_to_feedback_dict(f) for f in rows]


# ================================ STATS =================================

def get_stats(db: Session) -> Dict:
    total = db.query(models.Feedback).count()
    pos = db.query(models.Feedback).filter(models.Feedback.label == "POS").count()
    neg = db.query(models.Feedback).filter(models.Feedback.label == "NEG").count()
    return {
        "total": total,
        "POS": pos,
        "NEG": neg,
        "NEG_rate": round(neg / total, 2) if total else 0,
    }
def save_chat_message(
    db: Session,
    conversation_id: str,
    student_id: str,
    role: str,                 # "user" | "assistant"
    text: str,
    sentiment: str,            # "pos" | "neg" | "neu"
    escalated: bool
) -> ChatMessage:
    obj = ChatMessage(
        conversation_id=conversation_id or None,
        student_id=student_id or None,
        message_role=role,
        message_text=text,
        sentiment=sentiment,
        escalated=escalated,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def create_alert(
    db: Session,
    student_id: str,
    conversation_id: str,
    trigger_text: str,
    risk_level: str = "high"
) -> Alert:
    alert = Alert(
        student_id=student_id or None,
        conversation_id=conversation_id or None,
        trigger_text=trigger_text,
        risk_level=risk_level,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


# (tuỳ chọn) vài hàm đọc nhanh để bạn xem trên dashboard/admin
def get_recent_chat_messages(db: Session, limit: int = 100) -> List[Dict]:
    rows = (
        db.query(ChatMessage)
          .order_by(ChatMessage.created_at.desc())
          .limit(limit).all()
    )
    return [
        {
            "id": r.id,
            "conversation_id": r.conversation_id,
            "student_id": r.student_id,
            "role": r.message_role,
            "text": r.message_text,
            "sentiment": r.sentiment,
            "escalated": r.escalated,
            "created_at": r.created_at.isoformat(timespec="seconds") if r.created_at else "",
        }
        for r in rows
    ]


def get_recent_alerts(db: Session, limit: int = 50) -> List[Dict]:
    rows = (
        db.query(Alert)
          .order_by(Alert.created_at.desc())
          .limit(limit).all()
    )
    return [
        {
            "id": a.id,
            "conversation_id": a.conversation_id,
            "student_id": a.student_id,
            "risk_level": a.risk_level,
            "trigger_text": a.trigger_text,
            "created_at": a.created_at.isoformat(timespec="seconds") if a.created_at else "",
        }
        for a in rows
    ]