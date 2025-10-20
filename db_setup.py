# db_setup.py
from app.database import engine, Base, SessionLocal
from app.models import User, Class, Subject
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Tạo bảng nếu chưa có
Base.metadata.create_all(bind=engine)
db = SessionLocal()

print("🚀 Bắt đầu khởi tạo dữ liệu mẫu...")

# ---------------- TẠO LỚP HỌC ----------------
if not db.query(Class).first():
    cl = Class(name="CNTT01")
    db.add(cl)
    db.commit()
    db.refresh(cl)
    print(f"✅ Tạo lớp học: {cl.name}")

    # ---------------- TẠO MÔN HỌC ----------------
    subj = Subject(
        name="Lập trình Python",
        description="Môn học cơ bản về ngôn ngữ Python.",
        class_id=cl.id,
        teacher="Nguyễn Văn A"
    )
    db.add(subj)
    db.commit()
    print(f"✅ Tạo môn học: {subj.name}")

else:
    print("ℹ️ Dữ liệu lớp học và môn học đã tồn tại.")

# ---------------- TẠO ADMIN ----------------
if not db.query(User).filter(User.username == "admin").first():
    admin = User(
        username="admin",
        password_hash=pwd_context.hash("123456"),
        fullname="Quản trị viên",
        role="admin"
    )
    db.add(admin)
    db.commit()
    print("✅ Tạo tài khoản admin: admin / 123456")
else:
    print("ℹ️ Tài khoản admin đã tồn tại.")

# ---------------- TẠO HỌC SINH TEST ----------------
if not db.query(User).filter(User.username == "student1").first():
    student = User(
        username="student1",
        password_hash=pwd_context.hash("123456"),
        fullname="Nguyễn Văn B",
        role="student",
        class_id=db.query(Class).first().id
    )
    db.add(student)
    db.commit()
    print("✅ Tạo học sinh test: student1 / 123456")
else:
    print("ℹ️ Học sinh test đã tồn tại.")

db.close()
print("🎉 Hoàn tất khởi tạo dữ liệu!")
