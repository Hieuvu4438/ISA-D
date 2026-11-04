# Atelier Fashion — hệ thống Version 4

Source độc lập: https://github.com/Hieuvu4438/atelier-fashion-v4.
Báo cáo V4 và mô hình Visual Paradigm: https://github.com/Hieuvu4438/ISA-D/tree/main/tieuluan.
Xem [docs/V4.md](docs/V4.md) để đối chiếu thiết kế V3 với mã thực thi và xem phạm vi kiểm chứng mới.

Hệ thống FE + BE + DB triển khai từ đặc tả Atelier Fashion. Source hệ thống này độc lập với gói nguồn báo cáo.

## Thành phần

- **Frontend:** React 19, TypeScript, Vite; giao diện tiếng Việt, responsive, font tự lưu, ảnh danh mục đi kèm.
- **Backend:** FastAPI; xác thực phiên HttpOnly, CSRF, phân quyền/ownership, MFA TOTP, nghiệp vụ kho/đơn/đổi trả/hoàn tiền và OpenAPI.
- **Database:** 31 bảng SQLAlchemy, migration Alembic đã đóng băng, SQL PostgreSQL, dữ liệu seed giả lập. SQLite dùng cho thử cục bộ.
- **Worker:** durable inbox/outbox, lease/retry, expiry, tạo thanh toán/vận đơn, thông báo, hoàn tiền và đối soát.
- **AI:** TF–IDF/LSA/hybrid, gợi ý nội dung, trích chính sách đã duyệt; adapter neural text/CLIP/PhoWhisper và LLM tùy chọn.
- **Triển khai:** Docker Compose PostgreSQL/API/worker/nginx frontend; có hướng dẫn chạy không Docker.

## Chạy cục bộ không cần API key

Cần Python 3.13 và Node 22. Mở terminal trong thư mục hệ thống:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Terminal thứ hai, cũng kích hoạt virtualenv:

```powershell
cd backend
python -m app.worker
```

Terminal thứ ba:

```powershell
cd frontend
npm ci
npm run dev
```

Mở **http://localhost:5173**, API docs ở **http://localhost:8000/docs**. Mặc định backend tạo SQLite `backend/atelier.db` và seed danh mục khi cơ sở dữ liệu rỗng. Không tự ghi đè dữ liệu đang có. Các nút mô phỏng chỉ có trong development với PAYMENT_PROVIDER=mock.

Sau khi cài dependencies có thể dùng `scripts/start-local.ps1`. Script lưu PID để người dùng chủ động dừng tiến trình. Không đưa database runtime, session, node_modules hay virtualenv vào ZIP.

## Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Mở **http://localhost:8080**. Compose đợi PostgreSQL healthy, chạy migration rồi khởi động API, worker và frontend. `.env.example` là cấu hình local minh họa; thay thông tin DB đồng bộ khi đổi mật khẩu. Docker/PostgreSQL được cung cấp bằng code/cấu hình; xem evidence để biết môi trường thực tế đã chạy kiểm tra.

## Tài khoản thử

Mật khẩu chung **AtelierDemo2026!**. Chỉ dùng cho dữ liệu giả lập development:

| Email | Vai trò |
|---|---|
| customer@atelier.local | Khách hàng |
| merchandiser@atelier.local | Quản lý thiết kế, SKU, bảng cỡ, duyệt review |
| warehouse@atelier.local | Nhập kho, đóng gói, xuất hàng, kiểm hàng hoàn |
| service@atelier.local | Quyết định đổi trả, hủy, đóng giao thất bại, chính sách |
| finance@atelier.local | Hoàn tiền, đối soát, thử lại tác vụ lỗi, báo cáo |
| manager@atelier.local | Xem báo cáo, kho và nhật ký |
| admin@atelier.local | Cấp tài khoản, phân quyền và khóa truy cập |

Admin không tự có toàn bộ quyền nghiệp vụ. Có thể cấp nhiều vai trò bằng màn hình quản trị khi thực sự cần.

## Luồng demo

1. Khách chọn size + màu → thêm giỏ → địa chỉ → kiểm báo giá → xác nhận tổng tiền → đặt đơn.
2. Trang đơn: chuẩn bị phiên thanh toán → thanh toán mô phỏng. Worker xác nhận từ inbox; trình duyệt không tự gán `paid`.
3. Đăng nhập kho → Đơn hàng → bắt đầu đóng gói → nhập đúng số lượng thực kiểm từng SKU → tạo vận đơn → xuất kho → gửi sự kiện giao mô phỏng.
4. Khách mở đơn đã giao → gửi yêu cầu đổi trả. CSKH duyệt. Kho nhập số thực nhận/chấp nhận/bán lại. Tài chính yêu cầu hoàn, hoặc kho giữ hàng thay thế và xuất đổi sau khi tạo vận đơn.
5. Worker hoàn tất thông báo và hoàn tiền mô phỏng. Xem báo cáo bằng tài khoản finance/manager.

Nếu không bật worker, dùng nút chạy tác vụ mô phỏng ở tổng quan hoặc trang đơn. Chức năng vận chuyển thật đi qua adapter cấu hình, sự kiện HMAC và đối soát; không nhận một cờ giao hàng chưa xác thực từ khách.

## Tích hợp tùy chọn

Xem [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md). Không có key thật trong mã nguồn. Thiếu cấu hình thì adapter chưa được bật; giao diện giải thích cách quay lại tìm văn bản. Luồng mock chạy không cần tài khoản Stripe, hãng vận chuyển, SMTP hay LLM.

## Kiểm chứng

Kiểm chứng V4 tự khởi động API/frontend trên cổng 8044/5174 và database riêng:

```powershell
python scripts/verify_v4.py
python scripts/verify_implementation.py
```

Kết quả mới ở `evidence/v4/`. Các lệnh bên dưới là cách chạy từng kiểm tra;
Playwright mặc định dùng ứng dụng đang chạy trên 8000/5173, cấu hình V4 tự quản lý tiến trình.

```powershell
cd backend
python -m pytest -q --junitxml=../evidence/backend-tests.xml
alembic upgrade head
cd ../frontend
npm run build
npx playwright test
cd ..
python scripts/benchmark.py
```

Playwright dùng Chrome có sẵn qua `channel: chrome`. Nếu máy chưa có Chrome, cài Chrome hoặc chuyển config sang Chromium và chạy `npx playwright install chromium`. API và FE cần chạy trước khi chạy browser tests. Suite trình duyệt tạo đơn giao dịch giả lập mới; nên dùng database demo riêng. Kiểm thử backend và benchmark dùng database tạm cách ly.

Kết quả thực tế nằm trong `evidence/`: JUnit, browser-test JSON, ảnh màn hình và benchmark JSON có protocol/môi trường. Benchmark là đo API trong process ASGI trên SQLite, một client, 8 sản phẩm/43 SKU; **không** chứng minh NFR tải 100 phiên/10.000 SKU, production SLA hay hiệu năng dịch vụ ngoài. Thời gian build là kết quả công cụ, không phải chỉ số chuyển đổi kinh doanh.

## Dữ liệu và vận hành

Migration: `backend/migrations/versions/0001_initial.py`. SQL tham khảo: `database/schema.postgresql.sql`. Không áp dụng cả SQL và migration lên cùng DB. Bootstrap admin production bằng `python -m app.cli create-admin EMAIL`, mật khẩu nhập ẩn. Production cần HTTPS, COOKIE_SECURE=true, DEMO_SEED=false, PAYMENT_PROVIDER=stripe, cấu hình thật và nhân viên bật MFA. Xem [docs/OPERATIONS.md](docs/OPERATIONS.md).

Ảnh minh họa không chứng minh mặt hàng, màu hoặc chất liệu thực tế; nguồn được ghi trong `frontend/public/assets/provenance.json`. Font có OFL đi kèm. Không sử dụng dữ liệu khách hàng thật.
