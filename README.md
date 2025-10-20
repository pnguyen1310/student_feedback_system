 <h2 align="center">
    <a href="https://dainam.edu.vn/vi/khoa-cong-nghe-thong-tin">
    🎓 Faculty of Information Technology (DaiNam University)
    </a>
</h2>
<h2 align="center">
   HỆ THỐNG PHÁT HIỆN SỚM TRẠNG THÁI CẢM XÚC TIÊU CỰC CỦA SINH VIÊN TỪ NỘI DUNG TRỰC TUYẾN
</h2>
<div align="center">
    <p align="center">
        <img src="images/aiotlab_logo.png" alt="AIoTLab Logo" width="170"/>
        <img src="images/fitdnu_logo.png" alt="AIoTLab Logo" width="180"/>
        <img src="images/dnu_logo.png" alt="DaiNam University Logo" width="200"/>
    </p>

[![AIoTLab](https://img.shields.io/badge/AIoTLab-green?style=for-the-badge)](https://www.facebook.com/DNUAIoTLab)
[![Faculty of Information Technology](https://img.shields.io/badge/Faculty%20of%20Information%20Technology-blue?style=for-the-badge)](https://dainam.edu.vn/vi/khoa-cong-nghe-thong-tin)
[![DaiNam University](https://img.shields.io/badge/DaiNam%20University-orange?style=for-the-badge)](https://dainam.edu.vn)


</div>

## 💡1. Tổng quan về hệ thống
Hệ thống phát hiện sớm trạng thái cảm xúc tiêu cực của sinh viên từ nội dung trực tuyến là nền tảng giúp nhà trường thu thập, phân loại và phản hồi các ý kiến của sinh viên về môn học, giảng viên và trải nghiệm học tập.

Hệ thống tích hợp mô hình phân tích cảm xúc (Sentiment Analysis) dựa trên trí tuệ nhân tạo (AI) để tự động nhận biết phản hồi tích cực hoặc tiêu cực, đồng thời kích hoạt chatbot hỗ trợ khi phát hiện nội dung tiêu cực nhằm giúp sinh viên được tư vấn, chia sẻ và định hướng kịp thời.

Hệ thống được xây dựng theo mô hình Client–Server, sử dụng FastAPI làm backend và SQLite làm cơ sở dữ liệu, kết hợp giao diện web được phát triển bằng HTML, Bootstrap và AdminLTE. Mô hình học máy được huấn luyện trước bằng XGBoost và SentenceTransformer giúp đảm bảo tốc độ xử lý nhanh, chính xác và có thể mở rộng trong tương lai.

### 💻 Thành phần chính
Ứng dụng gồm các thành phần chính sau:
- **Frontend (Giao diện web)**: Cho phép sinh viên đăng nhập, gửi phản hồi, xem lịch sử và trò chuyện với chatbot.  
- **Backend (FastAPI)**: Xử lý logic nghiệp vụ, gọi mô hình AI phân tích cảm xúc, lưu dữ liệu và phản hồi kết quả cho frontend.
- **Mô hình AI (Sentiment Analysis)**: Phân tích nội dung phản hồi, xác định cảm xúc và ngưỡng tiêu cực để quyết định hiển thị chatbot.
- **Chatbot (Gemini API)**: Giao tiếp tự nhiên với người dùng, cung cấp lời khuyên, hướng dẫn hoặc hỗ trợ tâm lý cơ bản.
- **Database (SQLite)**: Lưu trữ thông tin sinh viên, lớp học, học phần, phản hồi và lịch sử hội thoại.
--- 
## 🧰 2. CÔNG NGHỆ SỬ DỤNG
[![Python](https://img.shields.io/badge/Python-3.10-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-success)](https://fastapi.tiangolo.com/)
[![Server](https://img.shields.io/badge/Server-Uvicorn%20ASGI-green)](https://www.uvicorn.org/)
[![Database](https://img.shields.io/badge/Database-SQLite-lightgrey)](https://sqlite.org/)
[![ORM](https://img.shields.io/badge/ORM-SQLAlchemy-informational)](https://www.sqlalchemy.org/)
[![Security](https://img.shields.io/badge/Security-Passlib%20%7C%20bcrypt-9cf)](https://passlib.readthedocs.io/)
[![AI](https://img.shields.io/badge/AI-XGBoost%20%2B%20SentenceTransformer-orange)](https://www.sbert.net/)
[![Chatbot](https://img.shields.io/badge/Chatbot-Gemini%20API-yellow)](https://ai.google.dev/)
[![Frontend](https://img.shields.io/badge/Frontend-Bootstrap%204%20%2B%20AdminLTE-blueviolet)](https://adminlte.io/)
[![Environment](https://img.shields.io/badge/Config-dotenv-lightblue)](https://pypi.org/project/python-dotenv/)

- **Ngôn ngữ lập trình:** Python 3.10  
- **Framework Backend:** FastAPI – nhanh, gọn, typing rõ ràng.  
- **Máy chủ ứng dụng:** Uvicorn (ASGI) để chạy FastAPI ổn định.  
- **Cơ sở dữ liệu:** SQLite (nhẹ, đủ cho demo/triển khai nhỏ).  
- **ORM:** SQLAlchemy – mô hình hoá bảng và quan hệ, dễ bảo trì.  
- **Bảo mật:** Passlib/bcrypt – băm mật khẩu an toàn.  
- **AI phân tích cảm xúc:**  
  - *SentenceTransformer* để mã hoá ngữ nghĩa phản hồi.  
  - *XGBoost* phân loại cảm xúc POS/NEG, xuất ra xác suất.  
- **Chatbot hỗ trợ:** Google **Gemini API** (trợ lý đồng cảm, trả lời ≤120 từ).  
- **Frontend:** HTML5, CSS3, **Bootstrap 4** và **AdminLTE** (UI quản trị + widget chat nổi).  
- **Cấu hình môi trường:** `python-dotenv` đọc biến môi trường (.env).  


## 📸 3. Hình ảnh các giao diện

###  Giao diện Đăng nhập
<p align="center">
  <img src="images/Capture1.PNG" alt="Giao diện Đăng nhập" width="450" />
  <br>
 <em> Hình 1: Giao diện Đăng nhập </em>
</p>

###  Giao diện Admin
<p align="center">
  <img src="images/Capture2.PNG" alt="Giao diện Admin" width="450" />
  <br>
 <em> Hình 2: Giao diện Admin </em>
</p>

###  Giao diện phản hồi sinh viên
<p align="center">
  <img src="images/Capture3.PNG" alt="Giao diện phản hồi sinh viên" width="450" />
  <br>
<em> Hình 3: Giao diện phản hồi sinh viên </em>
</p>

###  Giao diện Chatbot trợ lý sinh viên
<p align="center">
  <img src="images/Capture4.PNG" alt="Giao diện Chatbot trợ lý sinh viên" width="450" />
  <br>
<em> Hình 4: Giao diện Chatbot trợ lý sinh viên </em>
</p>

## ⚙️ 4. CÁC BƯỚC CÀI ĐẶT & CHẠY ỨNG DỤNG

### 🧩 4.1. Yêu cầu hệ thống
| Thành phần | Phiên bản khuyến nghị | Ghi chú |
|-------------|----------------------|----------|
| **Python** | ≥ 3.10 | Đảm bảo đã thêm vào PATH |
| **Pip** | Mặc định theo Python | Dùng để cài thư viện |
| **Git** | (Tùy chọn) | Dùng để clone project |
| **Trình duyệt web** | Chrome / Edge / Brave | Dùng để truy cập giao diện hệ thống |
| **IDE khuyến nghị** | VSCode / PyCharm | Hỗ trợ virtualenv & gợi ý code |

---

### 🏗️ 4.2. Thiết lập dự án

#### 🔹 Bước 1. Clone hoặc tải dự án
```bash
git clone https://github.com/pnguyen13/student_feedback_system.git
cd student_feedback_system
```

#### 🔹 Bước 2. Tạo môi trường ảo (virtual environment)
```bash
python -m venv .venv
```

#### 🔹 Bước 3. Kích hoạt môi trường ảo
- **Windows (PowerShell):**
  ```bash
  .venv\Scripts\Activate.ps1
  ```
  ⚠️ Nếu bị lỗi `execution policy`, chạy lệnh sau rồi thử lại:
  ```bash
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
  ```

- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

#### 🔹 Bước 4. Cài đặt thư viện cần thiết
```bash
pip install -r requirements.txt
```

#### 🔹 Bước 5. Cấu hình file môi trường `.env`
Tạo file `.env` tại thư mục gốc (cùng cấp với `api/` và `model/`) với nội dung ví dụ:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
DB_URL=sqlite:///./student_feedback.db
```

---

### 🚀 4.3. Chạy ứng dụng

#### 🔸 Khởi động server FastAPI
```bash
uvicorn api.main:app --reload --port 8000
```

> ✅ Sau khi chạy thành công, terminal hiển thị:
> ```
> INFO:     Uvicorn running on http://127.0.0.1:8000
> ```

#### 🔸 Mở giao diện người dùng (Frontend)
- Truy cập: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- Đăng nhập bằng tài khoản mặc định:
  ```
  admin / 123456
  ```

#### 🔸 Tính năng chính khi chạy
- ✅ Gửi phản hồi → mô hình AI phân tích cảm xúc.  
- ⚠️ Nếu phát hiện **phản hồi tiêu cực**, hệ thống hiển thị popup chatbot.  
- 💬 Chatbot Gemini sẽ chào sinh viên: *“Chào bạn 👋 Mình là trợ lý sinh viên. Mình giúp gì được cho bạn?”*
---

### 📞 5. Liên hệ
- 👨‍🎓 **Sinh viên thực hiện**: Nguyễn Đào Phúc Nguyên
- 🎓 **Khoa**: Công nghệ thông tin – Đại học Đại Nam
- 📧 **Email**: nguyendaophucnguyen13@gmail.com
























