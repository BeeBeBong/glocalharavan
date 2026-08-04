"""
=============================================================
  GLOCAL HARAVAN THEME TOOL
  Công cụ Clone & Chỉnh Sửa Theme Haravan
  Version 2.0 — Compatible Windows / macOS / Linux
=============================================================

YÊU CẦU: Python 3.8+, pip install playwright
  (Tool sẽ tự cài nếu thiếu)

CÁCH DÙNG:
  python glocal_haravan_tool.py
=============================================================
"""

import os
import sys
import json
import socket
import base64
import hashlib
import subprocess
import threading
import webbrowser
import time
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from pathlib import Path

# ── CẤU HÌNH MẶC ĐỊNH ──────────────────────────────────────
DEFAULT_HARAVAN_URL = "https://nhat-khang-370.myharavan.com/admin/sale_channels/online_store/themes/1001417015/edit"
DEFAULT_THEME_ID    = "1001417015"
DEFAULT_SHOP_URL    = "https://nhat-khang-370.myharavan.com"
WS_HOST             = "127.0.0.1"
WS_PORT             = 9999
PREVIEW_PORT        = 8080

FOLDERS = ['layout', 'templates', 'templates/customers',
           'sections', 'snippets', 'assets', 'config', 'locales']

TEMPLATE_FILES = [
    'index.liquid', '404.liquid', 'article.liquid', 'blog.liquid', 'cart.liquid',
    'collection.liquid', 'collection.list.liquid', 'collection.ajaxload.liquid',
    'collection.ajaxload4.liquid', 'page.liquid', 'page.contact.liquid',
    'page.faq.liquid', 'page.hethong.liquid', 'product.liquid', 'search.liquid',
    'list_collection.liquid', 'data.liquid', 'data_list.liquid',
]

# ── MÀU SẮC THƯƠNG HIỆU ────────────────────────────────────
CLR = {
    "bg":        "#0F172A",
    "surface":   "#1E293B",
    "surface2":  "#334155",
    "primary":   "#0D46B1",
    "accent":    "#EF6219",
    "success":   "#10B981",
    "danger":    "#EF4444",
    "text":      "#F1F5F9",
    "muted":     "#94A3B8",
    "border":    "#334155",
}


# ════════════════════════════════════════════════════════════
#  HELPER: AUTO INSTALL DEPENDENCIES
# ════════════════════════════════════════════════════════════
def ensure_dependencies(log_fn=print):
    try:
        import playwright
    except ImportError:
        log_fn("📦 Đang cài đặt thư viện playwright...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright", "-q"])
        log_fn("📦 Đang tải trình duyệt Chromium...")
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        log_fn("✅ Đã cài xong playwright!")


# ════════════════════════════════════════════════════════════
#  LOGIC: LẤY CODE HARAVAN (SCRAPER)
# ════════════════════════════════════════════════════════════
def classify_file(filename):
    f = filename.lower()
    if any(f.endswith(e) for e in ['.js', '.css', '.scss', '.png', '.jpg', '.jpeg', '.svg', '.gif', '.ttf', '.woff', '.woff2', '.eot']):
        return "assets"
    if f == 'theme.liquid':
        return "layout"
    if 'customers' in f and f.endswith('.liquid'):
        return "templates/customers"
    if f in TEMPLATE_FILES:
        return "templates"
    if f in ['settings_schema.json', 'settings_data.json']:
        return "config"
    if f in ['vi.json', 'en.json']:
        return "locales"
    if any(k in f for k in ['header', 'footer', 'section', 'slider', 'banner']):
        return "sections"
    return "snippets"


def save_asset(output_dir, key, content):
    dest = Path(output_dir) / key
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def run_scraper(haravan_url, theme_id, output_dir, log_fn, progress_fn, done_fn):
    """Chạy trong thread riêng — mở trình duyệt, đăng nhập, lấy code."""
    ensure_dependencies(log_fn)
    from playwright.sync_api import sync_playwright

    log_fn("🌐 Đang mở trình duyệt, vui lòng ĐĂNG NHẬP Haravan...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.goto(haravan_url)

        log_fn("🔐 SAU KHI ĐĂNG NHẬP XONG → Nhấn nút [Xác Nhận Đã Đăng Nhập] trong Tool")

        # Đợi signal từ GUI (file cờ)
        flag_file = Path(output_dir) / ".login_done"
        flag_file.unlink(missing_ok=True)
        while not flag_file.exists():
            time.sleep(0.5)
        flag_file.unlink(missing_ok=True)

        log_fn("🚀 Bắt đầu lấy danh sách file qua API...")
        try:
            resp = page.evaluate(f"""async () => {{
                const r = await fetch('/admin/themes/{theme_id}/assets.json');
                return r.json();
            }}""")

            if resp and "assets" in resp:
                assets = resp["assets"]
                total = len(assets)
                log_fn(f"📂 Tìm thấy {total} file — bắt đầu tải...")
                Path(output_dir).mkdir(parents=True, exist_ok=True)
                for folder in FOLDERS:
                    (Path(output_dir) / folder).mkdir(parents=True, exist_ok=True)

                ok, fail = 0, 0
                for i, asset in enumerate(assets):
                    key = asset.get("key", "")
                    if not key:
                        continue
                    if not any(key.endswith(e) for e in ['.liquid', '.js', '.json', '.css', '.scss', '.txt', '.html']):
                        log_fn(f"  ⏩ Bỏ qua (binary): {key}")
                        continue
                    file_resp = page.evaluate(f"""async () => {{
                        const r = await fetch('/admin/themes/{theme_id}/assets.json?asset[key]={key}');
                        return r.json();
                    }}""")
                    if file_resp and "asset" in file_resp and "value" in file_resp["asset"]:
                        folder = classify_file(Path(key).name)
                        dest_key = f"{folder}/{Path(key).name}"
                        save_asset(output_dir, dest_key, file_resp["asset"]["value"])
                        log_fn(f"  ✅ [{i+1}/{total}] {dest_key}")
                        ok += 1
                    else:
                        log_fn(f"  ❌ [{i+1}/{total}] Lỗi: {key}")
                        fail += 1
                    progress_fn(int((i + 1) / total * 100))

                log_fn(f"\n🎉 HOÀN THÀNH! Đã lấy {ok} file, lỗi {fail} file.")
                log_fn(f"📁 Code lưu tại: {Path(output_dir).resolve()}")
            else:
                log_fn("❌ Không lấy được danh sách file. Bạn đã đăng nhập chưa?")
        except Exception as e:
            log_fn(f"❌ Lỗi: {e}")

        browser.close()
        done_fn()


# ════════════════════════════════════════════════════════════
#  LOGIC: WEBSOCKET SERVER (LẤY CODE TỪ TRÌNH DUYỆT)
# ════════════════════════════════════════════════════════════
class WSServer(threading.Thread):
    def __init__(self, output_dir, log_fn):
        super().__init__(daemon=True)
        self.output_dir = output_dir
        self.log_fn = log_fn
        self.running = False

    def run(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            server.bind((WS_HOST, WS_PORT))
        except OSError:
            self.log_fn(f"⚠️ Port {WS_PORT} đang được dùng. WS Server tắt.")
            return
        server.listen(5)
        self.running = True
        self.log_fn(f"🔌 WS Server đang chạy: ws://{WS_HOST}:{WS_PORT}")

        while self.running:
            try:
                server.settimeout(1)
                try:
                    client, _ = server.accept()
                except socket.timeout:
                    continue
                self._handle(client)
            except Exception:
                break
        server.close()

    def _handle(self, client):
        try:
            data = client.recv(4096).decode("utf-8", errors="ignore")
            key = None
            for line in data.split("\r\n"):
                if line.startswith("Sec-WebSocket-Key:"):
                    key = line.split(":", 1)[1].strip()
            if not key:
                return
            MAGIC = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
            resp_key = base64.b64encode(hashlib.sha1((key + MAGIC).encode()).digest()).decode()
            client.send((
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                f"Sec-WebSocket-Accept: {resp_key}\r\n\r\n"
            ).encode())
            while True:
                frame = client.recv(1048576)
                if not frame:
                    break
                text = self._decode_frame(frame)
                if text:
                    try:
                        obj = json.loads(text)
                        fname = obj.get("filename", "")
                        code = obj.get("code", "")
                        if fname and code:
                            folder = classify_file(fname)
                            save_asset(self.output_dir, f"{folder}/{fname}", code)
                            self.log_fn(f"  💾 Nhận: {folder}/{fname}")
                    except Exception:
                        pass
        except Exception:
            pass
        finally:
            client.close()

    @staticmethod
    def _decode_frame(data):
        if len(data) < 2:
            return ""
        length = data[1] & 127
        idx = 2
        if length == 126:
            idx += 2
        elif length == 127:
            idx += 8
        masks = data[idx: idx + 4]
        idx += 4
        decoded = bytearray(b ^ masks[i % 4] for i, b in enumerate(data[idx:]))
        return decoded.decode("utf-8", errors="ignore")


# ════════════════════════════════════════════════════════════
#  LOGIC: LIVE PREVIEW SERVER
# ════════════════════════════════════════════════════════════
def start_preview_server(folder, log_fn):
    def _run():
        import http.server
        import functools
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=folder)
        try:
            httpd = http.server.HTTPServer(("", PREVIEW_PORT), handler)
            log_fn(f"🖥️  Preview: http://localhost:{PREVIEW_PORT}")
            webbrowser.open(f"http://localhost:{PREVIEW_PORT}")
            httpd.serve_forever()
        except Exception as e:
            log_fn(f"⚠️ Preview Server: {e}")
    t = threading.Thread(target=_run, daemon=True)
    t.start()


# ════════════════════════════════════════════════════════════
#  GUI: GIAO DIỆN CHÍNH
# ════════════════════════════════════════════════════════════
class GlocalTool(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GLOCAL — Haravan Theme Tool v2.0")
        self.geometry("900x680")
        self.configure(bg=CLR["bg"])
        self.resizable(True, True)

        # Biến
        self.output_dir = tk.StringVar(value=str(Path.home() / "Desktop" / "haravan-theme"))
        self.haravan_url = tk.StringVar(value=DEFAULT_HARAVAN_URL)
        self.theme_id = tk.StringVar(value=DEFAULT_THEME_ID)
        self.ws_server = None
        self.scraper_thread = None

        self._build_ui()

    # ── BUILD UI ─────────────────────────────────────────────
    def _build_ui(self):
        # Title bar
        title_frame = tk.Frame(self, bg=CLR["primary"], pady=14)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="⚙  GLOCAL HARAVAN THEME TOOL", bg=CLR["primary"],
                 fg="white", font=("Segoe UI", 16, "bold")).pack(side="left", padx=24)
        tk.Label(title_frame, text="v2.0", bg=CLR["primary"],
                 fg="#93C5FD", font=("Segoe UI", 11)).pack(side="left")

        # Tabs
        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("TNotebook", background=CLR["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", background=CLR["surface"], foreground=CLR["muted"],
                        padding=[18, 10], font=("Segoe UI", 11, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", CLR["primary"])],
                  foreground=[("selected", "white")])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=0, pady=0)

        tab1 = tk.Frame(nb, bg=CLR["bg"])
        tab2 = tk.Frame(nb, bg=CLR["bg"])
        tab3 = tk.Frame(nb, bg=CLR["bg"])

        nb.add(tab1, text="🚀  Lấy Code Haravan")
        nb.add(tab2, text="🖥️  Xem Giao Diện Live")
        nb.add(tab3, text="📋  Hướng Dẫn")

        self._build_tab_scraper(tab1)
        self._build_tab_preview(tab2)
        self._build_tab_guide(tab3)

    # ── TAB 1: SCRAPER ───────────────────────────────────────
    def _build_tab_scraper(self, parent):
        pad = dict(padx=24, pady=8)

        # Cấu hình
        cfg = tk.LabelFrame(parent, text="  ⚙  Cấu Hình  ", bg=CLR["bg"],
                            fg=CLR["muted"], font=("Segoe UI", 10, "bold"),
                            bd=1, relief="groove", labelanchor="nw")
        cfg.pack(fill="x", padx=24, pady=(20, 8))

        row = tk.Frame(cfg, bg=CLR["bg"])
        row.pack(fill="x", **pad)
        tk.Label(row, text="URL Theme Editor:", bg=CLR["bg"], fg=CLR["text"],
                 font=("Segoe UI", 10), width=18, anchor="w").pack(side="left")
        tk.Entry(row, textvariable=self.haravan_url, bg=CLR["surface"], fg=CLR["text"],
                 insertbackground=CLR["text"], relief="flat", font=("Consolas", 10),
                 width=65).pack(side="left", padx=8)

        row2 = tk.Frame(cfg, bg=CLR["bg"])
        row2.pack(fill="x", **pad)
        tk.Label(row2, text="Theme ID:", bg=CLR["bg"], fg=CLR["text"],
                 font=("Segoe UI", 10), width=18, anchor="w").pack(side="left")
        tk.Entry(row2, textvariable=self.theme_id, bg=CLR["surface"], fg=CLR["text"],
                 insertbackground=CLR["text"], relief="flat", font=("Consolas", 10),
                 width=30).pack(side="left", padx=8)

        row3 = tk.Frame(cfg, bg=CLR["bg"])
        row3.pack(fill="x", **pad)
        tk.Label(row3, text="Thư mục lưu code:", bg=CLR["bg"], fg=CLR["text"],
                 font=("Segoe UI", 10), width=18, anchor="w").pack(side="left")
        tk.Entry(row3, textvariable=self.output_dir, bg=CLR["surface"], fg=CLR["text"],
                 insertbackground=CLR["text"], relief="flat", font=("Consolas", 10),
                 width=50).pack(side="left", padx=8)
        tk.Button(row3, text="Chọn...", command=self._pick_dir,
                  bg=CLR["surface2"], fg=CLR["text"], relief="flat",
                  font=("Segoe UI", 9, "bold"), padx=10, pady=4).pack(side="left")

        # Buttons
        btn_frame = tk.Frame(parent, bg=CLR["bg"])
        btn_frame.pack(fill="x", padx=24, pady=8)

        self.btn_start = tk.Button(btn_frame, text="▶  Mở Trình Duyệt & Bắt Đầu Lấy Code",
                                   command=self._start_scraper,
                                   bg=CLR["primary"], fg="white", relief="flat",
                                   font=("Segoe UI", 12, "bold"), padx=20, pady=10,
                                   cursor="hand2")
        self.btn_start.pack(side="left", padx=(0, 12))

        self.btn_login = tk.Button(btn_frame, text="✅  Xác Nhận Đã Đăng Nhập",
                                   command=self._confirm_login,
                                   bg=CLR["success"], fg="white", relief="flat",
                                   font=("Segoe UI", 12, "bold"), padx=20, pady=10,
                                   cursor="hand2", state="disabled")
        self.btn_login.pack(side="left")

        # Progress
        self.progress = ttk.Progressbar(parent, mode="determinate", maximum=100)
        self.progress.pack(fill="x", padx=24, pady=(8, 4))

        self.progress_label = tk.Label(parent, text="", bg=CLR["bg"], fg=CLR["muted"],
                                       font=("Segoe UI", 9))
        self.progress_label.pack(anchor="w", padx=24)

        # Log
        tk.Label(parent, text="📋  Log tiến trình:", bg=CLR["bg"], fg=CLR["muted"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=24, pady=(10, 2))
        self.log_box = scrolledtext.ScrolledText(parent, height=14, bg=CLR["surface"],
                                                  fg=CLR["text"], font=("Consolas", 10),
                                                  insertbackground=CLR["text"],
                                                  relief="flat", state="disabled",
                                                  wrap="word")
        self.log_box.pack(fill="both", expand=True, padx=24, pady=(0, 16))

    def _pick_dir(self):
        folder = filedialog.askdirectory(initialdir=self.output_dir.get())
        if folder:
            self.output_dir.set(folder)

    def _log(self, msg):
        self.after(0, lambda: self._append_log(msg))

    def _append_log(self, msg):
        self.log_box.config(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def _set_progress(self, value):
        self.after(0, lambda: self._update_progress(value))

    def _update_progress(self, value):
        self.progress["value"] = value
        self.progress_label.config(text=f"Tiến trình: {value}%")

    def _start_scraper(self):
        self.btn_start.config(state="disabled")
        self.btn_login.config(state="normal")
        self._append_log("=" * 60)
        self._append_log("🚀 KHỞI ĐỘNG LẤY CODE HARAVAN...")
        self._append_log("=" * 60)

        def run():
            run_scraper(
                haravan_url=self.haravan_url.get(),
                theme_id=self.theme_id.get(),
                output_dir=self.output_dir.get(),
                log_fn=self._log,
                progress_fn=self._set_progress,
                done_fn=lambda: self.after(0, self._scraper_done)
            )

        self.scraper_thread = threading.Thread(target=run, daemon=True)
        self.scraper_thread.start()

    def _confirm_login(self):
        flag = Path(self.output_dir.get()) / ".login_done"
        flag.parent.mkdir(parents=True, exist_ok=True)
        flag.touch()
        self.btn_login.config(state="disabled")
        self._log("✅ Xác nhận đăng nhập xong — bắt đầu tải code...")

    def _scraper_done(self):
        self.btn_start.config(state="normal")
        self.btn_login.config(state="disabled")
        messagebox.showinfo("🎉 Hoàn thành", f"Đã lấy xong code!\nThư mục: {self.output_dir.get()}")

    # ── TAB 2: LIVE PREVIEW ──────────────────────────────────
    def _build_tab_preview(self, parent):
        pad = dict(padx=24, pady=10)

        tk.Label(parent, text="🖥️  Live Preview — Xem giao diện trực tiếp trên trình duyệt",
                 bg=CLR["bg"], fg=CLR["text"], font=("Segoe UI", 13, "bold")).pack(**pad, anchor="w")

        row = tk.Frame(parent, bg=CLR["bg"])
        row.pack(fill="x", **pad)
        self.preview_dir = tk.StringVar(value=str(Path.home() / "Desktop" / "haravan-theme" / "test"))
        tk.Label(row, text="Thư mục xem:", bg=CLR["bg"], fg=CLR["text"],
                 font=("Segoe UI", 10), width=14, anchor="w").pack(side="left")
        tk.Entry(row, textvariable=self.preview_dir, bg=CLR["surface"], fg=CLR["text"],
                 insertbackground=CLR["text"], relief="flat", font=("Consolas", 10),
                 width=50).pack(side="left", padx=8)
        tk.Button(row, text="Chọn...", command=self._pick_preview_dir,
                  bg=CLR["surface2"], fg=CLR["text"], relief="flat",
                  font=("Segoe UI", 9, "bold"), padx=10, pady=4).pack(side="left")

        tk.Button(parent, text="🚀  Mở Live Preview trên trình duyệt",
                  command=self._launch_preview,
                  bg=CLR["accent"], fg="white", relief="flat",
                  font=("Segoe UI", 13, "bold"), padx=24, pady=12,
                  cursor="hand2").pack(padx=24, pady=12, anchor="w")

        info = tk.Label(parent,
                        text=f"👆 Click để mở http://localhost:{PREVIEW_PORT} — Mỗi khi lưu file, chỉ cần F5 trình duyệt là thấy thay đổi.",
                        bg=CLR["bg"], fg=CLR["muted"], font=("Segoe UI", 10),
                        wraplength=700, justify="left")
        info.pack(padx=24, anchor="w")

    def _pick_preview_dir(self):
        folder = filedialog.askdirectory(initialdir=self.preview_dir.get())
        if folder:
            self.preview_dir.set(folder)

    def _launch_preview(self):
        d = self.preview_dir.get()
        if not Path(d).exists():
            messagebox.showwarning("Không tìm thấy thư mục", f"Thư mục không tồn tại:\n{d}")
            return
        start_preview_server(d, self._log)

    # ── TAB 3: HƯỚNG DẪN ────────────────────────────────────
    def _build_tab_guide(self, parent):
        guide_text = """
╔══════════════════════════════════════════════════════════╗
║       GLOCAL HARAVAN THEME TOOL — HƯỚNG DẪN SỬ DỤNG    ║
╚══════════════════════════════════════════════════════════╝

📦 YÊU CẦU HỆ THỐNG:
   • Python 3.8 trở lên
   • Kết nối Internet (để cài thư viện lần đầu)

🚀 CÁCH LẤY CODE THEME HARAVAN:
   1. Mở tab "Lấy Code Haravan"
   2. Nhập URL Theme Editor và Theme ID của bạn
      (lấy từ URL khi vào Admin → Online Store → Themes → Edit)
   3. Chọn thư mục lưu code
   4. Nhấn "▶  Mở Trình Duyệt & Bắt Đầu Lấy Code"
   5. Trình duyệt Chrome tự mở → Đăng nhập Haravan của bạn
   6. Sau khi đăng nhập xong → Quay lại Tool nhấn
      "✅ Xác Nhận Đã Đăng Nhập"
   7. Tool sẽ tự động tải toàn bộ code về máy!

🖥️  XEM GIAO DIỆN LIVE PREVIEW:
   1. Mở tab "Xem Giao Diện Live"
   2. Chọn thư mục có file index.html (thư mục test)
   3. Nhấn "🚀 Mở Live Preview"
   4. Trình duyệt tự mở http://localhost:8080
   5. Chỉnh sửa code → lưu file → F5 trình duyệt là xong!

📁 CẤU TRÚC CODE SAU KHI LẤY VỀ:
   haravan-theme/
   ├── layout/         → file theme.liquid chính
   ├── templates/      → các trang: index, product, collection...
   ├── sections/       → các phần lớn: header, footer, banner...
   ├── snippets/       → các phần nhỏ tái sử dụng
   ├── assets/         → CSS, JS, hình ảnh
   ├── config/         → settings schema & data
   └── locales/        → ngôn ngữ (vi.json, en.json)

💡 MẸO HAY:
   • Sửa xong code → Dùng Haravan Admin để upload lại file
   • Hoặc dùng Haravan CLI: `haravan theme push`
   • Backup thường xuyên bằng cách zip thư mục theme

📞 HỖ TRỢ: GLOCAL — Hotline 0972.369.964
"""
        txt = scrolledtext.ScrolledText(parent, bg=CLR["surface"], fg=CLR["text"],
                                         font=("Consolas", 11), relief="flat",
                                         state="normal", wrap="word")
        txt.pack(fill="both", expand=True, padx=24, pady=20)
        txt.insert("1.0", guide_text)
        txt.config(state="disabled")


# ════════════════════════════════════════════════════════════
#  MAIN
# ════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = GlocalTool()
    app.mainloop()
