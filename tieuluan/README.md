# Atelier Fashion — tiểu luận V4

Vũ Đình Hiếu — B23DCCE036 — lớp 03, nhóm 02. Giảng viên: Trần Đình Quế.

PDF cuối: `tieuluan_V4_03_02_HieuVD_036.pdf`.
V4 giữ nội dung yêu cầu, phân tích và thiết kế V3, bổ sung chương 5 về triển khai
mã nguồn, ánh xạ đủ 18 lớp thiết kế, 31 bảng thực thi, các luồng nghiệp vụ,
kiểm thử và ảnh chụp mới. Nội dung AI được giữ ở chương 6.

- [Source ứng dụng](https://github.com/Hieuvu4438/atelier-fashion-v4): React/TypeScript, FastAPI, SQLAlchemy, worker, migration, tests, cấu hình và hướng dẫn chạy.
- `report-v4/`: LaTeX độc lập, các trích đoạn code, ảnh và manifest.
- `diagrams/AtelierFashion.vpp`: 28 sơ đồ chỉnh sửa được bằng Visual Paradigm.
- `design-v3/`, `generated-v3/`, `database-v3/`: giữ mô hình, mã khung và dữ liệu thiết kế V3.
- `atelier-system/evidence/v4/`: kết quả lệnh, JUnit, browser JSON, schema, benchmark và ảnh chụp.
- `research/v4-requirements.md`, `research/v4-completion-audit.md`: phạm vi đối chiếu và kết quả kiểm chứng.
- `deliverables/`: PDF, ZIP nguồn báo cáo, ZIP source ứng dụng và SHA-256.

Mã khung V3 và ứng dụng chạy là hai artifact riêng. Chương 5 nêu rõ việc dùng
hàm nghiệp vụ/SQLAlchemy session thay cho các lớp repository/unit-of-work được
đề xuất trong thiết kế. Thanh toán/giao nhận dùng mock trong minh chứng; chưa
tuyên bố chạy provider thật, PostgreSQL production hay đo mô hình neural.

Kiểm chứng ứng dụng trong thư mục `atelier-system` (cần Python 3.13, Node 22,
Chrome, dependencies backend và `npm ci` trong frontend):

```powershell
python scripts/verify_v4.py
python scripts/verify_implementation.py
```

Suite V4 tự tạo SQLite riêng và bật API/frontend ở 8044/5174. Không dùng database
demo đang có. Kết quả local: 25 backend tests, 6 browser scenarios, build đạt,
migration/ORM khớp 31 bảng/36 khóa ngoại. Đây là phạm vi kiểm chứng local, chưa
phải chứng nhận an toàn hay kiểm thử tải production.

Biên dịch báo cáo từ thư mục `tieuluan`:

```powershell
python -m pip install -r automation/requirements-v4.txt
python automation/prepare_v4_report.py
cd report-v4
tectonic --keep-logs main.tex
cd ..
python automation/audit_v4.py
python automation/package_v4.py
python automation/verify_v4_package.py
```

Cài Tectonic riêng; trên máy hiện tại có bản local trong `automation/tectonic/`.
Nguồn đã kèm hình và trang sơ đồ, không cần vẽ lại để biên dịch. Mười trang sơ
đồ dùng A3 để giữ chi tiết; phần văn bản dùng A4. Khi in cần giữ cỡ giấy của trang.
V1/V2/V3 được giữ lại để đối chiếu. Các bài tham khảo của sinh viên khác, secrets,
runtime database, dependency/cache không được đưa vào các gói V4.
