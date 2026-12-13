# Phase 02 — kiểm tra migration đã chạy thủ công

Migration 001: public.profiles(id, display_name, created_at), public.organizations(id,name,slug,created_at), public.memberships(id,organization_id,user_id,role,created_at), public.platform_admins(user_id,created_at), public.audit_logs. RLS bật cho cả năm bảng; authenticated chỉ SELECT bốn bảng đầu; policies chỉ xem profile/membership/admin của chính mình và organizations có membership. Trigger private.handle_new_user tạo profile.
Migration 002: workspace slug soc-gym-ict; admin có membership org_admin và platform_admins row. Không lưu email bootstrap vào repository.
Migration 003: readiness RPC chỉ trả version. Không cấp thêm quyền đọc bảng.

Kiểm tra RLS bằng API với JWT thật của hai tài khoản, không dùng SQL Editor postgres để kết luận RLS đã hoạt động. Kiểm tra /login, /logout, /healthz và /readyz. Kiểm tra signup/anonymous disabled trên Supabase Dashboard. Chưa có DB ghi nên không cần privileged DB role trong phase này.
