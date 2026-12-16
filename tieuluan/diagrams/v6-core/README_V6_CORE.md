# Atelier Fashion E-Commerce — V6 Core Edition (Bản Tiểu luận Chuẩn Gọn)

**Visual Paradigm Project:** [`AtelierFashion_V6_Core.vpp`](../AtelierFashion_V6_Core.vpp) (tách biệt hoàn toàn, không ảnh hưởng đến bản Enterprise đồ sộ [`AtelierFashion_V6.vpp`](../AtelierFashion_V6.vpp) và thư mục [`diagrams/v6/`](../v6/)).

Phiên bản **Core Edition** được tinh gọn có chọn lọc ở mức độ **vừa vặn hoàn hảo để in trên 1 trang A3 ngang trong tiểu luận cuối kỳ** (nộp Giảng viên Trần Đình Quế — PTIT), vừa **không quá đồ sộ rườm rà**, vừa **không sơ sài**, và **giữ trọn 100% mọi tính chất lý thuyết UML 2.5 / ERD 3NF / Clean Layered Architecture** cùng màu xanh dương & cam mặc định của Visual Paradigm.

---

## Danh mục 4 Biểu đồ Tổng hợp (Core Edition)

| # | Tên sơ đồ trong Visual Paradigm | PNG | SVG | PDF | Quy mô & Điểm nhấn lý thuyết |
|---|---|---|---|---|---|
| 1 | `Core \| 01 - Analysis Class Diagram` | [PNG](core-01-analysis-class-diagram.png) | [SVG](core-01-analysis-class-diagram.svg) | [PDF](core-01-analysis-class-diagram.pdf) | **43 classifiers** (39 lớp nghiệp vụ + 4 `<<enumeration>>`) · 4 cây kế thừa (`Account`, `Product`, `Payment`, `ReturnRemedy`), 8 Composition (`◆`), 2 Aggregation (`◇`), 1 Reflexive (`Category`), 2 Association Class (`InventoryBalance`, `VoucherRedemption`), không lẫn FK/kỹ thuật |
| 2 | `Core \| 02 - Design Class Diagram` | [PNG](core-02-design-class-diagram.png) | [SVG](core-02-design-class-diagram.svg) | [PDF](core-02-design-class-diagram.pdf) | **51 classifiers** · 41 `<<ORM Persistable>>` (đầy đủ visibility, kiểu, tham số, kiểu trả về, abstract/override), `<<valueObject>> Money`, `SessionToken` & `OutboxCommand`, 2 `<<interface>>` + 3 `<<adapter>>` (`--▷`), Dependency có stereotype |
| 3 | `Core \| 03 - Data Model (ERD)` | [PNG](core-03-data-model-erd.png) | [SVG](core-03-data-model-erd.svg) | [PDF](core-03-data-model-erd.pdf) | **42 bảng `IDBTable` màu cam native** (chuẩn 3NF, khớp 1-1 từ Design) · 4 cây Table-per-Subclass (identifying `1 → 0..1`), bảng trung gian M:N (`CollectionProduct`, `InventoryBalance`, `VoucherRedemption`), khóa ngoại đệ quy `Category`, `Orders`, đầy đủ `PK`/`FK`/`U`/`N` |
| 4 | `Core \| 04 - Layered Architecture Diagram` | [PNG](core-04-layer-diagram.png) | [SVG](core-04-layer-diagram.svg) | [PDF](core-04-layer-diagram.pdf) | **56 lớp trong 6 package `<<layer>>`** (6 cột thẳng hàng xuyên suốt L1→L4 + L5a DTO + L5b Domain kèm 4 cây kế thừa nội bộ) · Phụ thuộc 1 chiều từ trên xuống, Dependency Inversion (`L4 --▷ L3`), `domain` có 0 phụ thuộc ra ngoài |

## So sánh nhanh với Bản Enterprise (`AtelierFashion_V6.vpp`)
- **Bản Enterprise (`AtelierFashion_V6.vpp` + `diagrams/v6/`):** 63–92 lớp/diagram + 20 sơ đồ module con M1–M5 (bổ sung cả đa nhà cung cấp/PO, Lookbook, BodyProfile, Loyalty, Wishlist, SupportTicket, Notification, EvaluationRun, ProductEmbedding...). Phù hợp làm tài liệu kiến trúc tổng thể & phụ lục chuyên sâu.
- **Bản Core (`AtelierFashion_V6_Core.vpp` + `diagrams/v6-core/`):** Tinh gọn ~35–40% số lượng thực thể phụ trợ nhưng giữ trọn 100% luồng nghiệp vụ cốt lõi của Atelier Fashion (Tài khoản/Phân quyền, Danh mục/Bộ sưu tập/Đa hình sản phẩm/Size Chart/SKU, Đa kho/Tồn kho/Giữ chỗ, Giỏ hàng/Voucher/Đơn hàng/Snapshot địa chỉ, Thanh toán đa kênh/Vận chuyển/Tracking, Đổi trả/Kiểm định/Hoàn tiền/Đổi hàng, Đánh giá & AI Search/Policy) và **100% mọi loại quan hệ UML & chuẩn hóa ERD** — lý tưởng để chèn trực tiếp vào các chương báo cáo tiểu luận.
