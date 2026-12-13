# SOC Gym v0.1.0 — Foundation

Khung Modular Monolith Flask theo 7 ADR. Chỉ giao diện, routing, cấu hình và kiểm soát truy cập mặc định. Không có database giả, điểm giả hoặc AI giả. Không dùng SQLite.

## Windows (PowerShell)

Cài Python 3.12, sau đó mở terminal tại thư mục chứa app.py:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe app.py
```

Mở http://127.0.0.1:5000. Ctrl+C để dừng. Không cần kích hoạt PowerShell execution policy. Có thể dùng `python app.py` nếu đã kích hoạt venv. Bootstrap CDN cần Internet; CSS nội bộ vẫn hỗ trợ bố cục cơ bản.

Kiểm thử:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
```

`/healthz` trả 200 khi Flask chạy. `/readyz` cố ý trả 503 vì chưa có Auth/DB. Production chỉ mở hai endpoint này (static cũng bị khóa); chưa được triển khai công khai để sử dụng. Dockerfile chỉ dành cho kiểm thử build. Không có auto-deploy.

## Kiến trúc
app.py tạo Flask app → core/security.py chặn ghi và production → Blueprint → Jinja template. core/catalog.py tập trung danh mục module. repositories/, services/, supabase/migrations/ là vị trí dành cho Phase 02/03; chưa có kết nối DB. Chart.js, AI, PCAP, DSL và challenge data chưa tích hợp. Không cần API key hoặc TShark ở Phase 01.

## GitHub
Kiểm tra `git status` trước khi commit. Chỉ đưa source và dữ liệu tổng hợp đã kiểm duyệt lên GitHub. Không commit .env, log, PCAP khách hàng, hidden tests hoặc backup. Tạo repo private trước, chạy CI rồi mới đổi public. Không deploy Render trước khi Phase 02 và security gate hoàn thành.

## Kiểm toán
Kiểm tra cú pháp Python và Jinja nếu thư viện có sẵn. Môi trường đóng gói không có Flask và không truy cập được PyPI, vì vậy chưa xác nhận HTTP runtime, pytest, Ruff, Bandit, Docker build hay CI. Các dependency đang dùng range, cần khóa phiên bản và kiểm tra CVE trước khi release public. CDN Bootstrap được ghim phiên bản và SRI nhưng chưa kiểm tra tải thực tế. CI action đang dùng major tag, cần ghim commit SHA trước production. Chưa chọn giấy phép mã nguồn; không mặc định cấp quyền tái sử dụng.
