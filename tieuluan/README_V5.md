# Atelier Fashion — Tiểu luận V5

Vũ Đình Hiếu · B23DCCE036 · Lớp 03 · Nhóm 02

Môn Phân tích và thiết kế hệ thống thông tin · Giảng viên Trần Đình Quế

- [PDF nộp bài](tieuluan_V5_03_02_HieuVD_036.pdf)
- [Gói nguồn V5](deliverables/tieuluan_V5_03_02_HieuVD_036_source.zip)
- [Dự án Visual Paradigm V5](diagrams/AtelierFashion_V5.vpp)
- [Đối chiếu phạm vi V5](research/v5-scope.md)

Chương 4 bổ sung chuẩn hoá dữ liệu và bảy sơ đồ tuần tự về báo giá, đặt hàng, xử lý thanh toán, tìm kiếm và trả hàng. Chương 8 truy vết checkout qua yêu cầu, use case, sơ đồ, mã, dữ liệu và kiểm thử. Chương này cũng bảo vệ các quyết định thiết kế, đánh giá chất lượng và phân tích tác động của việc thay đổi thời hạn giữ hàng.

Dự án Visual Paradigm có 35 sơ đồ chỉnh sửa được. Mở file VPP trong Visual Paradigm Community Edition 18.0, rồi tìm các sơ đồ có tiền tố `V5 |` trong Diagram Navigator. 17 trang sơ đồ trong PDF dùng khổ A3 để đọc chi tiết. Các trang thuyết minh dùng A4.

## Biên dịch PDF

Gói nguồn đã kèm ảnh, sơ đồ và kết quả chạy. Giải nén và giữ cấu trúc thư mục. Cài Tectonic, sau đó chạy từ thư mục nguồn giải nén.

```powershell
cd report-v5
tectonic main.tex
```

## Chạy lại minh chứng

Cài Python 3.13, Node 22 và Chrome. Từ thư mục chứa tài liệu này, cài các gói và chạy bộ xác minh.

```powershell
python -m pip install -r atelier-system/backend/requirements.txt
python -m pip install pytest
cd atelier-system/frontend
npm ci
cd ..
python scripts/verify_v5.py
```

Lệnh ghi kết quả vào `atelier-system/evidence/v5/`. Chạy `python automation/prepare_v5_report.py` từ thư mục nguồn sau khi cài `automation/requirements-v4.txt` nếu cần cập nhật số liệu LaTeX hoặc xuất lại các trang sơ đồ A3 từ PNG. Sau đó biên dịch lại báo cáo.

Minh chứng V5 dùng dữ liệu tổng hợp, SQLite và cổng thanh toán mô phỏng. Bộ kiểm thử có hai ca mới về thứ tự gọi và rollback sau khi đã flush dữ liệu. PostgreSQL, provider thực tế, tải production và chất lượng mô hình AI bên ngoài nằm ngoài kết quả đo lần này.
