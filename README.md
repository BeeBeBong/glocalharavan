# 🛠️ GLOCAL Haravan Theme Tool (v2.0)

Công cụ giao diện (GUI) hỗ trợ **Clone, Tải xuống và Xem trước (Live Preview)** toàn bộ bộ mã nguồn Theme Haravan một cách tự động và dễ dàng.

---

## 📌 Tính Năng Chính
- **Tự động đăng nhập & Tải code:** Mở trình duyệt Chrome, đăng nhập tài khoản Haravan và tự động cào tất cả các file (`.liquid`, `.css`, `.js`, `.json`,...).
- **Tự động phân loại thư mục:** Sắp xếp mã nguồn đúng cấu trúc chuẩn của Haravan (`layout/`, `sections/`, `snippets/`, `templates/`, `assets/`, `config/`, `locales/`).
- **Live Preview Trực Tiếp:** Tích hợp server `http://localhost:8080` giúp chỉnh sửa và xem ngay thay đổi giao diện theo thời gian thực.
- **Giao diện GUI đơn giản:** Dễ dùng cho người không chuyên về lập trình.

---

## 💻 Yêu Cầu Hệ Thống
- **Hệ điều hành:** Windows / macOS / Linux.
- **Python:** Phiên bản `3.8` trở lên ([Tải tại python.org](https://www.python.org/downloads/)).
  > ⚠️ **Lưu ý khi cài Python:** Nhớ tick chọn vào ô **"Add Python to PATH"**.

---

## 🚀 Hướng Dẫn Cài Đặt & Sử Dụng

### 1️⃣ Cách 1: Trên Windows (Nhanh nhất)
1. Tải bộ mã nguồn này về máy tính.
2. **Double-click vào file `MO_TOOL.bat`**.
3. Tool sẽ tự động kiểm tra Python, cài đặt thư viện cần thiết (`playwright`) và mở giao diện ứng dụng.

### 2️⃣ Cách 2: Chạy bằng câu lệnh (Windows / macOS / Linux)
Mở cửa sổ Command Prompt / Terminal tại thư mục dự án và chạy:
```bash
# Cài đặt thư viện phụ thuộc (chỉ cần chạy lần đầu)
pip install -r requirements.txt
playwright install chromium

# Chạy công cụ GUI
python glocal_haravan_tool.py
```

---

## 📖 Hướng Dẫn Thao Tác Trên Tool

### 🔹 Tab 1: Lấy Code Haravan
1. **URL Theme Editor:** Dán đường dẫn trang sửa code Haravan của bạn (Ví dụ: `https://ten-shop.myharavan.com/admin/sale_channels/online_store/themes/1001417015/edit`).
2. **Theme ID:** Nhập ID theme (Chuỗi số cuối đường dẫn URL, ví dụ: `1001417015`).
3. **Thư mục lưu code:** Chọn vị trí bạn muốn lưu toàn bộ mã nguồn theme trên máy.
4. Nhấn **"▶ Mở Trình Duyệt & Bắt Đầu Lấy Code"**.
5. Cửa sổ trình duyệt xuất hiện -> Thực hiện **Đăng nhập** vào Haravan.
6. Sau khi thấy trang chỉnh sửa code -> Quay lại Tool nhấn **"✅ Xác Nhận Đã Đăng Nhập"**.
7. Tool sẽ tự động cào và tải toàn bộ mã nguồn về máy.

### 🔹 Tab 2: Xem Giao Diện Live (Live Preview)
1. Chọn thư mục giao diện HTML/CSS mẫu (Ví dụ thư mục `test`).
2. Nhấn **"🚀 Mở Live Preview trên trình duyệt"**.
3. Trình duyệt tự động mở `http://localhost:8080`.
4. Mỗi khi chỉnh sửa code trong file, bạn chỉ cần lưu và nhấn **F5** trên trình duyệt để xem kết quả.

---

## 📁 Cấu Trúc Mã Nguồn Theme Lưu Về
```text
haravan-theme/
├── layout/         → File bố cục chung (theme.liquid)
├── templates/      → Các trang (index.liquid, product.liquid, collection.liquid...)
├── sections/       → Các khối giao diện động (header, footer, slider...)
├── snippets/       → Các đoạn mã bổ trợ nhỏ
├── assets/         → File giao diện tĩnh (CSS, JS, Hình ảnh, Font)
├── config/         → Cấu hình theme (settings_schema.json, settings_data.json)
└── locales/        → File đa ngôn ngữ (vi.json, en.json)
```

---

## 📄 Giấy Phép (License) & Hỗ Trợ
Phát triển bởi **GLOCAL** - Giải pháp thiết bị thi công & dụng cụ thông minh.  
📞 **Hotline/Zalo:** `0972.369.964` | `0918.234.999`
