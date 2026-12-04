# wep-pr5-login

Chạy từ thư mục gốc bằng PowerShell.

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8736
~~~

## Kết nối Supabase

1. Mở SQL Editor trong dự án Supabase dành cho website. Chạy backend/supabase/001_portfolio.sql để tạo bảng, quyền đọc và dữ liệu ban đầu.
2. Điền Project URL vào SUPABASE_URL và publishable key vào SUPABASE_PUBLISHABLE_KEY trong backend/.env. Khi cài mới, sao chép backend/.env.example thành backend/.env.
3. Khởi động lại FastAPI. Trang chủ đọc danh mục từ portfolio_projects và phần About Me từ portfolio_profile. Chỉnh dữ liệu bằng Table Editor của Supabase, rồi tải lại trang.

Khi cả hai biến cấu hình trống, trang chủ dùng backend/preview.json để xem giao diện cục bộ. Nếu đã cấu hình mà kết nối lỗi, máy chủ trả HTTP 503.

## Iris (DA1)

Bấm **Mở ứng dụng** trên thẻ DA1 để nhập bốn số đo (cm). Khi DA1 có URL riêng trong Supabase, trang chủ ưu tiên URL đó.

Huấn luyện lại từ thư mục gốc bằng `.\.venv\Scripts\python.exe -m backend.iris.train`, sau đó khởi động lại tiến trình phục vụ Iris để nạp phiên bản mới. Pipeline gồm StandardScaler và SVC, dùng bộ dữ liệu Iris của scikit-learn và giữ riêng 30 mẫu để đánh giá.

API tích hợp tại `/api/iris/v1/predict` (POST JSON) và `/api/iris/health` (GET). Có thể chạy riêng với `.\.venv\Scripts\python.exe -m uvicorn backend.iris.api:app --port 8740`. Khi chạy riêng, đường dẫn là `/v1/predict` và `/health`. Ví dụ dữ liệu vào:

~~~json
{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}
~~~

## Đăng nhập chung

Mọi tài khoản email đã đăng nhập đều dùng được các chức năng của website. Chạy FastAPI từ thư mục gốc như trên và mở /login. Cấu hình SUPABASE_URL và SUPABASE_PUBLISHABLE_KEY bằng thông tin công khai của dự án trung tâm. Trên Supabase, bật Email provider, cho phép đăng ký và cấu hình URL xác nhận email, khôi phục mật khẩu cho đường dẫn /login (bao gồm /login?mode=reset). Khi triển khai dùng HTTPS. Trang chủ và API Iris tích hợp yêu cầu phiên đăng nhập.

### Kết nối DA1 đầy đủ trên tên miền riêng

1. Trong Supabase trung tâm, cấu hình Site URL là origin của web quản lý, bật OAuth Server, đặt Authorization Path là /login và dùng khóa ký bất đối xứng. Đăng ký DA1 làm Public client, khai báo chính xác URL trang DA1 mà người dùng mở, bao gồm path và dấu / cuối nếu có. Dùng một URL chính thức cho mỗi bản triển khai.
2. Trên backend Render của DA1, đặt CENTRAL_AUTH_ISSUER thành SUPABASE_URL trung tâm nối với /auth/v1, DA1_CLIENT_ID thành client ID vừa tạo, PORTAL_URL thành origin của web quản lý và FRONTEND_URL thành origin của frontend DA1. Triển khai cả backend và frontend đã cập nhật.
3. Trong Supabase DA1, vào Authentication > Third-Party Auth > Custom OIDC, thêm CENTRAL_AUTH_ISSUER. Điền cùng issuer và client ID vào backend/supabase/001_central_login.sql trong mã nguồn DA1 rồi chạy SQL trên **dự án DA1**. Bảng account_prediction_history lưu lịch sử theo UUID chủ sở hữu. Sau khi chuyển hẳn, thu hồi quyền Data API của anon, authenticated và PUBLIC trên hai bảng cũ users và prediction_history nếu chúng chỉ phục vụ DA1 cũ.
4. Điền URL frontend DA1 vào portfolio_projects.url của DA1 hoặc DA1_FRONTEND_URL trong môi trường backend của web quản lý. Khi cả hai trống, nút Mở ứng dụng vẫn dùng trang Iris rút gọn.
5. Kiểm tra với hai tài khoản mới: mở DA1 từ trang chủ, dự đoán thủ công, tải CSV, dự đoán theo tệp, xem biểu đồ và chỉ số, đọc/xóa lịch sử. Tài khoản thứ hai phải có lịch sử riêng. Kiểm tra trực tiếp trang DA1 khi chưa đăng nhập và luồng email khôi phục.
