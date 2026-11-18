# Căn cứ và đối chiếu phạm vi V5

Nguồn gốc là `tieuluan_V4_03_02_HieuVD_036.pdf` và mã LaTeX V4 của Vũ Đình Hiếu, B23DCCE036. Ba bài mẫu là căn cứ đối chiếu cấu trúc. Không có đề, rubric hoặc thông báo V5 chính thức trong thư mục được cung cấp.

| Tài liệu đối chiếu | Trang PDF đã dùng | Áp dụng vào Atelier |
|---|---:|---|
| DuyenVTT_027 V5 | 46–52, 83–89 | Thứ tự gọi qua các tầng và nhánh điều kiện. Chương đánh giá có truy vết một yêu cầu, quyết định, giới hạn, tác động thay đổi và thuộc tính chất lượng. |
| NhiCT.075 V5, đối chiếu V4 | V5 65–66, 77–81, 105–106 | Chuẩn hoá, luồng tìm kiếm AI và đặt hàng ở cấp lời gọi, các kịch bản checkout và mức kiểm thử. |
| QuynhLN V5, đối chiếu V4 | V5 72–114, 115–160 | Giữ mô hình phân tích, thiết kế, các tầng, mã và kết quả chạy. Chương cài đặt liên kết mã và dữ liệu với sơ đồ và ảnh chạy thử. |

Atelier tiếp tục mô hình nhà bán lẻ thời trang một kho từ V4. Các sơ đồ dựa trên các điểm vào và mô-đun của Atelier. Phần đánh giá sử dụng mã, trạng thái và phép đo từ ứng dụng Atelier.

| Điều cần hoàn thành | Minh chứng có thể mở hoặc chạy |
|---|---|
| V5 kế thừa yêu cầu, phân tích, thiết kế, AI và triển khai của V4 | PDF V5 có đủ các chương, phụ lục và thông tin sinh viên. Bản V4 tiếp tục lưu ở đường dẫn cũ. |
| Sơ đồ tuần tự mới và chỉnh sửa được | Mục 4.4, bảy bản xuất đồ hoạ, bản VPP đã lưu và bảng kiểm các phần tử native. Mã kiểm tra đối chiếu 28 ID sơ đồ gốc và lời gọi, đầu nối, khung điều kiện của bảy sơ đồ mới. |
| Truy vết yêu cầu đến kỹ thuật | FR04–FR07 và UC04–UC05 nối với sơ đồ, ánh xạ tầng, route, service, worker, ORM, migration, ràng buộc SQL và kết quả quan sát. |
| Chuẩn hoá, quyết định, giới hạn, tác động thay đổi và chất lượng | Mục chuẩn hoá trong Chương 4 và các mục của Chương 8. Quy tắc giữ hàng 20 phút được phân tích dưới dạng thay đổi giả định. |
| Bằng chứng chạy lại | JUnit, browser JSON, ảnh Chrome, lệnh build, schema SQLite và đo API trong `atelier-system/evidence/v5/`. Hai kiểm thử mới gọi qua route FastAPI và dùng DB SQLite cô lập. |
| PDF và nguồn bàn giao | PDF có liên kết nội bộ. Gói ZIP giữ nguồn LaTeX, VPP, mã ứng dụng, minh chứng và tác vụ kiểm chứng. JSON SHA-256 và bản đối chiếu dựng lại đi kèm. |
