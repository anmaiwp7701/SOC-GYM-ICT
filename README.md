# SOC Gym v0.2.2 — Supabase Foundation

## Cập nhật từ v0.1.0 (Render)
1. Chạy `supabase/migrations/003_readiness.sql` trong Supabase SQL Editor sau khi đã chạy migration 001 (identity/RLS) và bootstrap 002 (workspace/admin) theo hướng dẫn trước đó. Không chạy lại 001 hoặc 002 nếu đã thành công.
2. Xác nhận Authentication: email provider bật, public signup và anonymous sign-in tắt, tài khoản đã xác nhận email, có profile và membership.
3. Copy nội dung thư mục soc-gym vào repo hiện có (giữ .git); không copy .env chứa secret. Commit, push; kiểm tra GitHub Actions trước khi manual deploy.
4. Render Environment: APP_ENV=production, FLASK_SECRET_KEY (secret mạnh hiện có, đã thay nếu lộ), SUPABASE_URL (https://project-ref.supabase.co), SUPABASE_PUBLISHABLE_KEY (sb_publishable_...). Không cần database password hay service-role key.
5. Health check /healthz. Manual Deploy > Deploy latest commit. /healthz: version 0.2.2, /readyz: ready nếu Auth settings và Data API RPC phản hồi. / chuyển đến /login; login bằng email/password Supabase Auth, không phải database password.
6. Kiểm tra logout, truy cập trực tiếp module sau logout phải chuyển về login. Test tài khoản chưa có membership phải bị từ chối. Kiểm tra RLS với hai tài khoản riêng trước public release.

## Phạm vi và giới hạn
- Flask gọi Auth REST API và PostgREST với JWT của người dùng. Chỉ đọc profile/membership/platform_admin qua RLS. Không sử dụng service role hay database owner. psycopg và DB role chuyên biệt cho ghi dữ liệu được hoãn tới Challenge Engine; không có tính năng admin write hay audit write ở bản này.
- Cookie ký bởi Flask, token mã hóa Fernet, thời hạn tối đa 15 phút, không refresh tự động. Logout xóa cookie và yêu cầu Supabase logout; JWT đã bị lấy cắp có thể còn hiệu lực đến hạn của JWT. Chưa có server-side revocation/session store, MFA hay distributed rate limit. Supabase Auth rate limit là lớp hiện có; giữ invite-only. Không lưu mật khẩu, token trong log, localStorage hay database ứng dụng.
- Readiness kiểm tra Auth settings và RPC version, không xác nhận mọi RLS policy hoặc thông tin đăng nhập. RPC công khai chỉ trả chuỗi phiên bản, không trả dữ liệu người dùng.
- PCAP upload, đăng ký trên app, AI và các nghiệp vụ ghi vẫn khóa. Dashboard chỉ hiển thị quyền; chưa có trang quản trị thực tế.
- ZIP không chứa migration 001/002 đầy đủ từ các lần thao tác thủ công; xem docs/PHASE02.md để kiểm tra schema. Không dùng ZIP như migration bootstrap cho DB mới.
- Không mở public signup, không coi đây là bản production-ready. Test tích hợp thật và kiểm tra rate limiting, JWT replay, cross-tenant isolation vẫn bắt buộc.

## Test
`python -m pip install -r requirements-dev.txt` rồi `python -m pytest -q`. CI cũng chạy Ruff, Bandit, pip-audit, Docker build. Test sử dụng mock Supabase; không thay thế live integration tests.

## Hotfix 0.2.2
Không cần migration mới; RPC readiness vẫn trả schema version 0.2.0. Login CSRF lỗi trả form mới (HTTP 400), ghi CSRF_FAIL theo nguyên nhân; LOGIN_FAIL ghi loại lỗi hoặc mã HTTP upstream. Không ghi token, cookie hay mật khẩu.

## v0.3.0
Xem [hướng dẫn triển khai](docs/RELEASE-0.3.0.md).
