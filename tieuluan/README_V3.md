# Atelier Fashion — báo cáo V3

Tác giả: Vũ Đình Hiếu — B23DCCE036. Giảng viên: Trần Đình Quế.

PDF nộp bài: `tieuluan_V3_03_02_HieuVD_036.pdf` (129 trang).
V3 tiếp nối V2; nội dung yêu cầu, phân tích, AI và bằng chứng ứng dụng được giữ lại.
Chương 4 được phát triển thành đủ năm mục 4.1–4.5. Phần lý giải giao dịch,
triển khai và giao diện cũ được giữ trong phụ lục thiết kế bổ sung.

- `report-v3/`: nguồn LaTeX, hình chụp DB, các trang sơ đồ A3.
- `diagrams/AtelierFashion.vpp`: 28 sơ đồ chỉnh sửa được trong Visual Paradigm 18 CE.
- `database-v3/`: SQLite đã tạo, DDL SQLite/PostgreSQL, từ điển dữ liệu và kiểm tra.
- `design-v3/model.json`: mô hình thiết kế 18 lớp, 27 phương thức.
- `generated-v3/`: mã Python sinh theo năm package, manifest và kết quả kiểm tra.
- `atelier-system/`: ứng dụng V2 hiện có; tách biệt với mã khung thiết kế V3.
- `research/v3-completion-audit.md`: đối chiếu yêu cầu và bằng chứng kiểm tra.

Mười trang sơ đồ V3 dùng A3 để giữ chi tiết; nội dung chính dùng A4.
Khi in, chọn đúng cỡ giấy theo trang hoặc in riêng trang A3; tránh thu nhỏ A3
về A4 nếu cần đọc đầy đủ chữ ký phương thức.

Mã sinh là mã khung thiết kế: các phép tính/kiểm tra cục bộ và ủy quyền có
template thực thi; checkout và adapter SQL/provider còn điểm tích hợp rõ ràng.
Đây không phải tuyên bố một hệ thống sản xuất mới đã triển khai. PostgreSQL DDL
đã sinh, nhưng bằng chứng chạy DB trong báo cáo là SQLite.

Tái tạo từ thư mục gốc (Python 3.13 và Tectonic):

```text
python -m pip install -r atelier-system/backend/requirements.txt
python -m pip install -r automation/requirements-v3.txt
python automation/prepare_v3_data.py
python automation/verify_v3_constraints.py
python automation/generate_v3_code.py
python automation/verify_v3_generated.py
python automation/prepare_v3_report.py
python automation/make_v3_plates.py
tectonic --keep-logs report-v3/main.tex
python automation/audit_v3.py
```

Kết quả biên dịch là `report-v3/main.pdf`. Các PNG và dự án VPP đã kiểm tra
được cung cấp sẵn; không cần vẽ lại để biên dịch. Nếu sửa/vẽ lại, mở VPP trong
Visual Paradigm, xuất PNG và kiểm tra nội dung, đầu nối, nhãn và bố cục PDF.

Giữ V1/V2 nguyên bản để đối chiếu. Gói nguồn không chứa bài tham khảo của bạn
học, dữ liệu tài khoản thực, môi trường phụ thuộc hay cache.
