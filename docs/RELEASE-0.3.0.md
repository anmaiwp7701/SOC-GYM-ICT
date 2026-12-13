# SOC Gym 0.3.0 — Training preview

Baseline: v0.2.2, giữ nguyên core/auth.py. Mục tiêu là workspace SOC GYM ICT đã tạo ở migration 002. Không thay đổi secret Flask.

## Deploy
1. Sao lưu database, ghi lại commit v0.2.2; dùng project thử nghiệm nếu có. Kiểm tra migration 001–003 đã chạy, signup tắt.
2. SQL Editor: chạy `supabase/migrations/004_training.sql` một lần, toàn bộ script. Sau đó chạy file `SOC-Gym-v0.3.0-seed-private.sql` tải riêng (không commit vào repo public). Cả hai script transaction; nếu lỗi rollback, không chạy tiếp. Seed chỉ chạy một lần.
3. Kiểm tra `SELECT module,count(*) FROM public.gym_challenges GROUP BY module;` (10/5/5) và `SELECT public.soc_gym_readiness();` (0.3.0).
4. Nếu muốn tạo Auth user trên WebApp, tạo Supabase Secret Key riêng cho backend và thêm `SUPABASE_SECRET_KEY` vào Render Environment. Không đưa vào GitHub, HTML, chat. Nếu không thêm, vẫn quản lý membership của tài khoản đã tạo trong Supabase. Secret key có quyền cao, không giới hạn riêng Auth; mã chỉ dùng tại endpoint tạo user. Platform Admin mới được truy cập, CSRF + xác minh DB trước thao tác. Auth create và cấp membership là hai request không atomic; nếu bước hai lỗi, tài khoản chưa có workspace, có thể cấp lại ở Admin Portal. Email được auto-confirm: chỉ tạo cho người đã xác minh. Khóa ở đây là khóa membership SOC Gym, không ban Auth toàn project.
5. Copy nội dung thư mục soc-gym đè repository (giữ .git), commit/push, kiểm tra CI, deploy latest commit. /healthz và /readyz phải trả 0.3.0. Readiness chỉ kiểm tra Auth settings và RPC version, không kiểm tra seed.
6. Kiểm thử bằng admin và analyst riêng: tạo user, assign analyst, admin URL 403 với analyst, login/logout, ẩn danh bị chặn, khóa user và thử phiên cũ; mỗi module chạy bài, hints (trừ 10/20 nếu đúng), assessment không hints, submit hai lần bị chặn, Stats lưu riêng; dùng JWT analyst để thử RPC admin, đọc attempt khác, đọc bảng answers, chỉnh score (phải bị từ chối). Chưa nghiệm thu nếu chưa làm trên database thật.

## Giới hạn
20 bài trắc nghiệm theo log/dataset tổng hợp, 10 LT, 5 DR, 5 ND. Chưa có DSL execution, PCAP upload, AI chat, Incident Lab, password reset UI, MFA, rate limit phân tán. Role mentor/org_admin mới là nhãn membership, chỉ Platform Admin có portal. Catalog dùng chung trong một workspace; chưa triển khai multi-tenant challenge library. Assessment luyện tập không phải thi chống gian lận; người dùng có thể chia sẻ đáp án, admin seed có đáp án. Version 1 cố định; versioning đầy đủ sẽ làm sau. Stats tối đa 200 lượt gần nhất, admin list 200 user. Không expose private schema qua Data API. Không lưu mật khẩu ở ứng dụng.

## Rollback
Ưu tiên redeploy commit v0.2.2 và bỏ SUPABASE_SECRET_KEY trên Render nếu không dùng. Để readiness cũ hoạt động, chạy riêng `CREATE OR REPLACE FUNCTION public.soc_gym_readiness() RETURNS text LANGUAGE sql STABLE SECURITY INVOKER SET search_path='' AS $$ SELECT '0.2.0'::text $$; NOTIFY pgrst,'reload schema';` Không xóa bảng mới, không khôi phục policy membership cũ vì sẽ mở lại user bị khóa. v0.2.2 đọc membership qua RLS nên user bị khóa vẫn không thấy workspace. Sau khi trở lại 0.3.0, đổi readiness thành 0.3.0, không chạy lại migration/seed. Nếu cần rollback DB hoàn toàn, backup/restore có kiểm soát; không DROP dữ liệu bài tập tùy tiện.
