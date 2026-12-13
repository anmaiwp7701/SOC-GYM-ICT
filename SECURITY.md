# Security
Phase 01 chưa sẵn sàng public runtime. Chỉ dùng loopback local. Không gửi dữ liệu thật vào ứng dụng. Báo lỗi riêng cho chủ repository, không đăng secret hoặc dữ liệu khách hàng trong issue công khai. Production bị khóa trước khi có xác thực. CSP, giới hạn body và chặn method không thay thế Auth, CSRF, RLS hoặc rate limit ở các phase sau.
