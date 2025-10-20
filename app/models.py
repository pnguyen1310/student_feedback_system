# app/models.py
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey,
    Boolean, Text, func, Index
)
from sqlalchemy.orm import relationship
from .database import Base


# ======================= LỚP HỌC =======================
class Class(Base):
    __tablename__ = "classes"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

    students = relationship("User", back_populates="class_")
    subjects = relationship("Subject", back_populates="class_")


# ======================= NGƯỜI DÙNG =======================
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    fullname = Column(String, nullable=True)            # có thể rỗng
    role = Column(String, default="student")            # 'admin' | 'student'
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=True)

    class_ = relationship("Class", back_populates="students")
    feedbacks = relationship("Feedback", back_populates="user")

    # liên hệ với nhật ký chat & cảnh báo (không bắt buộc có user_id)
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all,delete-orphan", passive_deletes=True)
    alerts = relationship("Alert", back_populates="user", cascade="all,delete-orphan", passive_deletes=True)


# ======================= MÔN HỌC =======================
class Subject(Base):
    __tablename__ = "subjects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    teacher = Column(String, nullable=True)
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=True)

    class_ = relationship("Class", back_populates="subjects")
    feedbacks = relationship("Feedback", back_populates="subject")


# ======================= PHẢN HỒI =======================
class Feedback(Base):
    __tablename__ = "feedbacks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    text = Column(String, nullable=False)
    label = Column(String, nullable=False)              # 'POS' | 'NEG' | ...
    prob_neg = Column(Float)
    prob_pos = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="feedbacks")
    subject = relationship("Subject", back_populates="feedbacks")


# ======================= NHẬT KÝ CHATBOT =======================
class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)

    # bạn có thể lưu theo user_id hoặc chỉ theo student_id/conversation_id
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    student_id = Column(String(64), index=True, nullable=True)      # tuỳ hệ thống của bạn
    conversation_id = Column(String(64), index=True, nullable=True) # gom các lượt chat

    message_role = Column(String(16), nullable=False)   # "user" | "assistant"
    message_text = Column(Text, nullable=False)
    sentiment = Column(String(8), nullable=True)        # "pos" | "neg" | "neu"
    escalated = Column(Boolean, default=False)          # có gắn cờ rủi ro không
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="chat_messages")

# các index hữu ích cho truy vấn
Index("ix_chat_conv_time", ChatMessage.conversation_id, ChatMessage.created_at)
Index("ix_chat_user_time", ChatMessage.user_id, ChatMessage.created_at)


# ======================= CẢNH BÁO RỦI RO =======================
class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    student_id = Column(String(64), index=True, nullable=True)
    conversation_id = Column(String(64), index=True, nullable=True)

    trigger_text = Column(Text, nullable=False)
    risk_level = Column(String(16), default="high")     # "low" | "medium" | "high"
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="alerts")

Index("ix_alert_conv_time", Alert.conversation_id, Alert.created_at)
Index("ix_alert_user_time", Alert.user_id, Alert.created_at)
