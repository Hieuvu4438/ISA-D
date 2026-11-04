"""Synthetic demo records only. Never seed shared accounts in production."""
from sqlalchemy import select
from .db import SessionLocal, Base, engine
from .models import *
from .security import password_hash
from .config import settings

DEMO_PASSWORD = 'AtelierDemo2026!'
CATALOGUE = [
    ('linen-shirt', 'Sơ mi linen thư thái', 'Áo', 'Linen tự nhiên', 'Sơ mi linen nhẹ, thoáng cho ngày nắng. Form rộng vừa, cổ đứng. summer breathable shirt so mi mua he', 449000, 'shirt.jpg'),
    ('cotton-shirt', 'Sơ mi cotton cổ điển', 'Áo', 'Cotton 100%', 'Sơ mi dài tay công sở, bề mặt mịn, dễ phối quần âu. white cotton office shirt cong so', 399000, 'cotton.jpg'),
    ('tailored-trousers', 'Quần âu dáng thẳng', 'Quần', 'Viscose pha polyester', 'Quần âu lưng vừa, ống thẳng cho một ngày làm việc thoải mái. formal straight trousers quan tay', 549000, 'trousers.jpg'),
    ('floral-dress', 'Váy hoa ngày hạ', 'Váy', 'Viscose', 'Váy midi họa tiết hoa, nhẹ và mềm, thích hợp dạo phố. floral red summer dress vay hoa', 699000, 'dress.jpg'),
    ('soft-cardigan', 'Cardigan dệt mềm', 'Áo khoác', 'Cotton dệt kim', 'Áo cardigan giữ ấm nhẹ, dáng suông và nút gỗ. warm knitted cardigan ao len', 649000, 'cardigan.jpg'),
    ('basic-tee', 'Áo thun cotton cơ bản', 'Áo', 'Cotton 100%', 'Áo thun cổ tròn thoáng khí, mặc hằng ngày. white cotton basic tee ao thun', 249000, 'tee.jpg'),
    ('weekend-denim', 'Denim cuối tuần', 'Quần', 'Denim cotton', 'Quần jeans xanh dáng thẳng, chất denim bền chắc. blue denim jeans casual quan jean', 599000, 'jeans.jpg'),
    ('silk-scarf', 'Khăn lụa sắc xanh', 'Phụ kiện', 'Lụa', 'Khăn lụa mềm, dùng quàng cổ hoặc điểm túi. blue silk scarf accessory khan lua', 329000, 'scarf.jpg'),
]


def seed(db):
    if db.scalar(select(User.id).limit(1)):
        return
    if settings.production:
        raise RuntimeError('Demo seeding is disabled in production')
    for role, name in [('customer', 'Minh Anh'), ('merchandiser', 'Nhân viên sản phẩm'), ('warehouse', 'Nhân viên kho'),
                       ('service', 'Chăm sóc khách hàng'), ('finance', 'Nhân viên tài chính'), ('manager', 'Quản lý'), ('admin', 'Quản trị viên')]:
        db.add(User(email=f'{role}@atelier.local', name=name, roles=[role], password_hash=password_hash(DEMO_PASSWORD)))
    db.flush()
    customer = db.scalar(select(User).where(User.email == 'customer@atelier.local'))
    db.add(Address(user_id=customer.id, recipient='Minh Anh', phone='0901234567', line='96 Trần Phú, Hà Đông', city='Hà Nội'))
    categories = {}
    for name in ['Áo', 'Quần', 'Váy', 'Áo khoác', 'Phụ kiện']:
        category = Category(name=name)
        db.add(category); db.flush()
        categories[name] = category.id
    chart = SizeChart(name='Bảng cỡ tham khảo', measurements=[{'size': 'S', 'chest_cm': '84–88', 'waist_cm': '64–68'},
                                                                   {'size': 'M', 'chest_cm': '88–92', 'waist_cm': '68–72'},
                                                                   {'size': 'L', 'chest_cm': '92–96', 'waist_cm': '72–76'}])
    db.add(chart); db.flush()
    for i, (slug, title, category, material, description, price, image) in enumerate(CATALOGUE):
        product = Product(slug=slug, title=title, category_id=categories[category], material=material,
                          description=description, care='Giặt nhẹ với nước mát, phơi nơi thoáng. Xem nhãn chăm sóc trước khi giặt.',
                          images=[f'/assets/{image}'], published=True,
                          size_chart_id=chart.id if category != 'Phụ kiện' else None)
        db.add(product); db.flush()
        for size in (['One size'] if category == 'Phụ kiện' else ['S', 'M', 'L']):
            for colour in (['Xanh'] if category == 'Phụ kiện' else ['Ngà', 'Xanh mực']):
                sku = f'AT-{i+1:02}-{size}-{1 if colour == "Ngà" else 2}'
                variant = Variant(sku=sku, product_id=product.id, size=size, colour=colour, price=price)
                db.add(variant); db.flush()
                quantity = 0 if i == 0 and size == 'L' and colour == 'Ngà' else 8+i
                db.add(Inventory(sku=sku, on_hand=quantity, reserved=0, damaged=0))
                db.add(StockMovement(sku=sku, quantity=quantity, reference=f'opening:{sku}', reason='Tồn đầu kỳ giả lập'))
    for title, content in [
        ('Đổi trả và hoàn tiền', 'Yêu cầu đổi trả trong 14 ngày từ ngày giao. Hàng phải được nhận và kiểm tra trước khi hoàn tiền hoặc xuất đổi. Chỉ đổi size/màu cùng sản phẩm, cùng giá đã mua. Hoàn hàng sau giao không hoàn phí vận chuyển.'),
        ('Giao hàng và thanh toán', 'Giá hiển thị bằng VND. Phí giao hàng là 30.000 VND, miễn phí khi tiền hàng từ 1.000.000 VND. Đặt hàng giữ tồn kho 15 phút chờ thanh toán. Giỏ hàng không giữ tồn kho. Đơn chỉ được đóng gói khi thanh toán đã xác thực.'),
        ('Chọn cỡ và chăm sóc', 'Xem bảng cỡ trên từng trang sản phẩm. Các số đo là tham khảo, không bảo đảm độ vừa. Chọn đúng size và màu trước khi thêm giỏ. Đọc nhãn chăm sóc và hướng dẫn chất liệu trước khi giặt.')]:
        db.add(PolicyDocument(title=title, content=content, approved=True))
    db.flush()


if __name__ == '__main__':
    Base.metadata.create_all(engine)
    with SessionLocal.begin() as db:
        seed(db)
    print('Synthetic catalogue and demo users ready.')
