"""L4 Infrastructure Adapters — Concrete SQLite Repositories realizing L3 Ports against 42-table 3NF schema."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import sqlite3

from atelier.application.port.repositories import (
    IAccountRepository,
    ICartOrderRepository,
    ICatalogueRepository,
)
from atelier.domain.aftersales_ai import (
    ExchangeRemedy,
    Inspection,
    PolicyDocument,
    RefundRemedy,
    ReturnLine,
    ReturnRemedy,
    ReturnRequest,
    Review,
)
from atelier.domain.catalogue import (
    ApparelGarment,
    Category,
    FashionAccessory,
    FootwearItem,
    Product,
    ProductVariant,
    SizeChart,
    SizeMeasurement,
)
from atelier.domain.commerce import (
    Cart,
    CartLine,
    Order,
    OrderLine,
    Voucher,
    VoucherRedemption,
)
from atelier.domain.enums import OrderStatus, PaymentStatus, ReturnStatus, StaffRole
from atelier.domain.identity import Account, Address, Administrator, Customer, SessionToken, StaffMember
from atelier.domain.inventory import InventoryBalance, StockReservation, Warehouse
from atelier.domain.payment_fulfilment import (
    CardPayment,
    CashOnDelivery,
    EWalletPayment,
    Payment,
    Shipment,
)
from atelier.domain.value_objects import AddressSnapshot, Money


def _iso(dt: datetime | None) -> str | None:
    return dt.isoformat() if dt is not None else None


def _parse_dt(val: str | None) -> datetime | None:
    return datetime.fromisoformat(val) if val else None


class SqlAccountRepository(IAccountRepository):
    """Concrete SQLite adapter realizing IAccountRepository (Table-per-Type Account hierarchy)."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def _hydrate_account(self, row: sqlite3.Row) -> Account:
        aid = row["AccountID"]
        common = dict(
            account_id=aid,
            email=row["Email"],
            password_hash=row["PasswordHash"],
            active=bool(row["Active"]),
            mfa_enabled=bool(row["MfaEnabled"]),
            totp_secret=row["TotpSecret"],
            created_at=_parse_dt(row["CreatedAt"]) or datetime.now(timezone.utc),
        )
        cust = self._conn.execute("SELECT * FROM Customer WHERE AccountID = ?", (aid,)).fetchone()
        if cust:
            return Customer(
                **common,
                full_name=cust["FullName"],
                phone=cust["Phone"],
                cart_revision=cust["CartRevision"],
                preferred_fit=cust["PreferredFit"],
            )
        staff = self._conn.execute("SELECT * FROM StaffMember WHERE AccountID = ?", (aid,)).fetchone()
        if staff:
            return StaffMember(
                **common,
                employee_code=staff["EmployeeCode"],
                department=staff["Department"],
                role=StaffRole(staff["Role"]),
            )
        adm = self._conn.execute("SELECT * FROM Administrator WHERE AccountID = ?", (aid,)).fetchone()
        if adm:
            return Administrator(
                **common,
                admin_level=adm["AdminLevel"],
                clearance_scope=adm["ClearanceScope"],
            )
        return Customer(**common)

    def find_by_email(self, email: str) -> Account | None:
        row = self._conn.execute("SELECT * FROM Account WHERE Email = ?", (email,)).fetchone()
        return self._hydrate_account(row) if row else None

    def find_by_id(self, account_id: int) -> Account | None:
        row = self._conn.execute("SELECT * FROM Account WHERE AccountID = ?", (account_id,)).fetchone()
        return self._hydrate_account(row) if row else None

    def save_account(self, acc: Account) -> Account:
        if acc.account_id is None:
            cur = self._conn.execute(
                """
                INSERT INTO Account (Email, PasswordHash, Active, MfaEnabled, TotpSecret, CreatedAt)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (acc.email, acc.password_hash, int(acc.active), int(acc.mfa_enabled), acc.totp_secret, _iso(acc.created_at)),
            )
            acc.account_id = cur.lastrowid
            if isinstance(acc, Customer):
                self._conn.execute(
                    "INSERT INTO Customer (AccountID, FullName, Phone, CartRevision, PreferredFit) VALUES (?, ?, ?, ?, ?)",
                    (acc.account_id, acc.full_name, acc.phone, acc.cart_revision, acc.preferred_fit),
                )
            elif isinstance(acc, StaffMember):
                self._conn.execute(
                    "INSERT INTO StaffMember (AccountID, EmployeeCode, Department, Role) VALUES (?, ?, ?, ?)",
                    (acc.account_id, acc.employee_code, acc.department, acc.role.value),
                )
            elif isinstance(acc, Administrator):
                self._conn.execute(
                    "INSERT INTO Administrator (AccountID, AdminLevel, ClearanceScope) VALUES (?, ?, ?)",
                    (acc.account_id, acc.admin_level, acc.clearance_scope),
                )
        else:
            self._conn.execute(
                "UPDATE Account SET Active=?, MfaEnabled=?, TotpSecret=? WHERE AccountID=?",
                (int(acc.active), int(acc.mfa_enabled), acc.totp_secret, acc.account_id),
            )
        return acc

    def save_session(self, tok: SessionToken) -> SessionToken:
        cur = self._conn.execute(
            """
            INSERT INTO SessionToken (AccountID, TokenHash, CsrfToken, MfaVerified, ExpiresAt)
            VALUES (?, ?, ?, ?, ?)
            """,
            (tok.account_id, tok.token_hash, tok.csrf_token, int(tok.mfa_verified), _iso(tok.expires_at)),
        )
        tok.session_id = cur.lastrowid
        return tok

    def save_address(self, addr: Address) -> Address:
        cur = self._conn.execute(
            """
            INSERT INTO Address (CustomerID, RecipientName, Phone, StreetLine, City, IsDefault)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (addr.customer_id, addr.recipient_name, addr.phone, addr.street_line, addr.city, int(addr.is_default)),
        )
        addr.address_id = cur.lastrowid
        return addr

    def find_address(self, address_id: int) -> Address | None:
        r = self._conn.execute("SELECT * FROM Address WHERE AddressID = ?", (address_id,)).fetchone()
        if not r:
            return None
        return Address(
            address_id=r["AddressID"],
            customer_id=r["CustomerID"],
            recipient_name=r["RecipientName"],
            phone=r["Phone"],
            street_line=r["StreetLine"],
            city=r["City"],
            is_default=bool(r["IsDefault"]),
        )


class SqlCatalogueRepository(ICatalogueRepository):
    """Concrete SQLite adapter realizing ICatalogueRepository (Table-per-Type Product hierarchy)."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def save_category(self, cat: Category) -> Category:
        cur = self._conn.execute(
            "INSERT INTO Category (ParentCategoryID, Slug, Name, DisplayOrder) VALUES (?, ?, ?, ?)",
            (cat.parent_category_id, cat.slug, cat.name, cat.display_order),
        )
        cat.category_id = cur.lastrowid
        return cat

    def save_warehouse(self, wh: Warehouse) -> Warehouse:
        cur = self._conn.execute(
            "INSERT INTO Warehouse (Code, Name, City, WarehouseType, IsPickupPoint) VALUES (?, ?, ?, ?, ?)",
            (wh.code, wh.name, wh.city, wh.warehouse_type, int(wh.is_pickup_point)),
        )
        wh.warehouse_id = cur.lastrowid
        return wh

    def _load_variants(self, product_id: int) -> list[ProductVariant]:
        rows = self._conn.execute("SELECT * FROM ProductVariant WHERE ProductID = ? ORDER BY SKU", (product_id,)).fetchall()
        return [
            ProductVariant(
                variant_id=None,
                product_id=r["ProductID"],
                sku=r["SKU"],
                size_label=r["Size"],
                color_name=r["Colour"],
                color_hex="#000000",
                unit_price=Money(Decimal(str(r["UnitPrice"])), "VND"),
                active=bool(r["Active"]),
            )
            for r in rows
        ]

    def _hydrate_product(self, r: sqlite3.Row) -> Product:
        pid = r["ProductID"]
        variants = self._load_variants(pid)
        base = dict(
            product_id=pid,
            category_id=r["CategoryID"],
            size_chart_id=r["SizeChartID"],
            slug=r["Slug"],
            title=r["Title"],
            material=r["Material"],
            published=bool(r["Published"]),
            revision=r["Revision"],
            variants=variants,
        )
        app = self._conn.execute("SELECT * FROM ApparelGarment WHERE ProductID = ?", (pid,)).fetchone()
        if app:
            return ApparelGarment(**base, fit_type=app["FitType"], fabric_weight_gsm=app["FabricGsm"] or 240)
        fw = self._conn.execute("SELECT * FROM FootwearItem WHERE ProductID = ?", (pid,)).fetchone()
        if fw:
            return FootwearItem(**base, heel_height_cm=(fw["HeelHeightMm"] or 0) / 10.0, sole_material=fw["SoleMaterial"])
        acc = self._conn.execute("SELECT * FROM FashionAccessory WHERE ProductID = ?", (pid,)).fetchone()
        if acc:
            return FashionAccessory(**base, dimensions_cm=acc["DimensionsCm"], hardware_finish=acc["HardwareFinish"] or "")
        return ApparelGarment(**base)

    def find_eligible_products(self, category_slug: str | None = None, size_label: str | None = None) -> list[Product]:
        sql = "SELECT p.* FROM Product p JOIN Category c ON c.CategoryID = p.CategoryID WHERE p.Published = 1"
        params: list[object] = []
        if category_slug:
            sql += " AND c.Slug = ?"
            params.append(category_slug)
        rows = self._conn.execute(sql, params).fetchall()
        prods = [self._hydrate_product(r) for r in rows]
        if size_label:
            prods = [p for p in prods if any(v.active and v.size_label.upper() == size_label.upper() for v in p.variants)]
        return prods

    def find_variant_by_sku(self, sku: str) -> ProductVariant | None:
        r = self._conn.execute("SELECT * FROM ProductVariant WHERE SKU = ?", (sku,)).fetchone()
        if not r:
            return None
        return ProductVariant(
            variant_id=None,
            product_id=r["ProductID"],
            sku=r["SKU"],
            size_label=r["Size"],
            color_name=r["Colour"],
            color_hex="#000000",
            unit_price=Money(Decimal(str(r["UnitPrice"])), "VND"),
            active=bool(r["Active"]),
        )

    def save_product(self, prod: Product) -> Product:
        if prod.product_id is None:
            cur = self._conn.execute(
                """
                INSERT INTO Product (CategoryID, SizeChartID, Slug, Title, Material, Published, Revision)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (prod.category_id, prod.size_chart_id, prod.slug, prod.title, prod.material, int(prod.published), prod.revision),
            )
            prod.product_id = cur.lastrowid
            if isinstance(prod, ApparelGarment):
                self._conn.execute(
                    "INSERT INTO ApparelGarment (ProductID, Silhouette, FitType, FabricGsm, Neckline) VALUES (?, ?, ?, ?, ?)",
                    (prod.product_id, "Structured", prod.fit_type, prod.fabric_weight_gsm, "Tailored"),
                )
            elif isinstance(prod, FootwearItem):
                self._conn.execute(
                    "INSERT INTO FootwearItem (ProductID, HeelHeightMm, SoleMaterial, ToeShape) VALUES (?, ?, ?, ?)",
                    (prod.product_id, int(prod.heel_height_cm * 10), prod.sole_material, "Almond"),
                )
            elif isinstance(prod, FashionAccessory):
                self._conn.execute(
                    "INSERT INTO FashionAccessory (ProductID, DimensionsCm, HardwareFinish, ClaspType) VALUES (?, ?, ?, ?)",
                    (prod.product_id, prod.dimensions_cm, prod.hardware_finish, "Magnetic"),
                )
        else:
            self._conn.execute(
                "UPDATE Product SET Title=?, Material=?, Published=?, Revision=? WHERE ProductID=?",
                (prod.title, prod.material, int(prod.published), prod.revision, prod.product_id),
            )

        for v in prod.variants:
            v.product_id = prod.product_id or 0
            self._conn.execute(
                """
                INSERT OR REPLACE INTO ProductVariant (SKU, ProductID, Barcode, Size, Colour, UnitPrice, CompareAtPrice, Active)
                VALUES (?, ?, ?, ?, ?, ?, NULL, ?)
                """,
                (v.sku, v.product_id, f"BC-{v.sku}", v.size_label, v.color_name, int(v.unit_price.amount), int(v.active)),
            )
        return prod

    def save_size_chart(self, chart: SizeChart) -> SizeChart:
        cur = self._conn.execute(
            "INSERT INTO SizeChart (Name, RegionStandard, Version, Active) VALUES (?, ?, ?, ?)",
            (chart.name, chart.region_standard, chart.version, int(chart.active)),
        )
        chart.chart_id = cur.lastrowid
        for m in chart.measurements:
            m.chart_id = chart.chart_id or 0
            mc = self._conn.execute(
                "INSERT INTO SizeMeasurement (ChartID, SizeLabel, ChestCm, WaistCm, HipCm) VALUES (?, ?, ?, ?, ?)",
                (m.chart_id, m.size_label, m.chest_cm, m.waist_cm, m.hip_cm),
            )
            m.measure_id = mc.lastrowid
        return chart

    def list_published_policies(self) -> list[PolicyDocument]:
        rows = self._conn.execute("SELECT * FROM PolicyDocument WHERE Approved = 1 ORDER BY PolicyID").fetchall()
        # Content stored in-memory mirror keyed by section_code when seeded; fallback to title
        return [
            PolicyDocument(
                doc_id=r["PolicyID"],
                slug=r["SectionCode"],
                title=r["Title"],
                content=self._policy_bodies.get(r["SectionCode"], r["Title"]),
                version=r["Version"],
                published=bool(r["Approved"]),
            )
            for r in rows
        ]

    _policy_bodies: dict[str, str] = {}

    def save_policy(self, doc: PolicyDocument) -> PolicyDocument:
        cur = self._conn.execute(
            "INSERT INTO PolicyDocument (Title, SectionCode, Version, Approved) VALUES (?, ?, ?, ?)",
            (doc.title, doc.slug, doc.version, int(doc.published)),
        )
        doc.doc_id = cur.lastrowid
        self._policy_bodies[doc.slug] = doc.content
        return doc


class SqlCartOrderRepository(ICartOrderRepository):
    """Concrete SQLite adapter realizing ICartOrderRepository for Cart, Voucher, Inventory, Order, Payment, Returns."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def find_cart_by_customer(self, customer_id: int) -> Cart:
        row = self._conn.execute("SELECT * FROM Cart WHERE CustomerID = ?", (customer_id,)).fetchone()
        if not row:
            now_iso = datetime.now(timezone.utc).isoformat()
            cur = self._conn.execute(
                "INSERT INTO Cart (CustomerID, Revision, UpdatedAt) VALUES (?, 1, ?)",
                (customer_id, now_iso),
            )
            return Cart(cart_id=cur.lastrowid, customer_id=customer_id, revision=1, lines=[])
        cid = row["CartID"]
        lrows = self._conn.execute(
            """
            SELECT cl.CartLineID, cl.CartID, cl.SKU, cl.Quantity, pv.UnitPrice
            FROM CartLine cl JOIN ProductVariant pv ON pv.SKU = cl.SKU
            WHERE cl.CartID = ? ORDER BY cl.SKU
            """,
            (cid,),
        ).fetchall()
        lines = [
            CartLine(
                cart_line_id=lr["CartLineID"],
                cart_id=cid,
                variant_id=0,
                sku=lr["SKU"],
                qty=lr["Quantity"],
                unit_price=Money(Decimal(str(lr["UnitPrice"])), "VND"),
            )
            for lr in lrows
        ]
        return Cart(
            cart_id=cid,
            customer_id=customer_id,
            revision=row["Revision"],
            updated_at=_parse_dt(row["UpdatedAt"]) or datetime.now(timezone.utc),
            lines=lines,
        )

    def save_cart(self, cart: Cart) -> Cart:
        now_iso = datetime.now(timezone.utc).isoformat()
        self._conn.execute(
            "UPDATE Cart SET Revision=?, UpdatedAt=? WHERE CartID=?",
            (cart.revision, now_iso, cart.cart_id),
        )
        self._conn.execute("DELETE FROM CartLine WHERE CartID=?", (cart.cart_id,))
        for ln in cart.lines:
            cur = self._conn.execute(
                "INSERT INTO CartLine (CartID, SKU, Quantity, AddedAt) VALUES (?, ?, ?, ?)",
                (cart.cart_id, ln.sku, ln.qty, now_iso),
            )
            ln.cart_line_id = cur.lastrowid
        return cart

    def find_voucher_by_code(self, code: str) -> Voucher | None:
        r = self._conn.execute("SELECT * FROM Voucher WHERE Code = ?", (code,)).fetchone()
        if not r:
            return None
        return Voucher(
            voucher_id=r["VoucherID"],
            code=r["Code"],
            discount_type=r["DiscountType"],
            discount_value=Decimal(str(r["DiscountValue"])),
            min_order_amount=Money(Decimal(str(r["MinOrderTotal"])), "VND"),
            max_uses=r["UsageLimit"],
            used_count=r["UsedCount"],
            valid_from=_parse_dt(r["ValidFrom"]) or datetime.now(timezone.utc),
            valid_to=_parse_dt(r["ValidTo"]) or datetime.now(timezone.utc),
            active=True,
        )

    def save_voucher(self, voucher: Voucher) -> Voucher:
        if voucher.voucher_id is None:
            cur = self._conn.execute(
                """
                INSERT INTO Voucher (Code, DiscountType, DiscountValue, MinOrderTotal, MaxDiscount, ValidFrom, ValidTo, UsageLimit, UsedCount)
                VALUES (?, ?, ?, ?, NULL, ?, ?, ?, ?)
                """,
                (
                    voucher.code,
                    voucher.discount_type,
                    float(voucher.discount_value),
                    int(voucher.min_order_amount.amount),
                    _iso(voucher.valid_from),
                    _iso(voucher.valid_to),
                    voucher.max_uses,
                    voucher.used_count,
                ),
            )
            voucher.voucher_id = cur.lastrowid
        else:
            self._conn.execute("UPDATE Voucher SET UsedCount=? WHERE VoucherID=?", (voucher.used_count, voucher.voucher_id))
        return voucher

    def has_customer_redeemed_voucher(self, customer_id: int, voucher_id: int) -> bool:
        r = self._conn.execute(
            "SELECT 1 FROM VoucherRedemption WHERE CustomerID=? AND VoucherID=?",
            (customer_id, voucher_id),
        ).fetchone()
        return r is not None

    def save_redemption(self, redemption: VoucherRedemption) -> VoucherRedemption:
        cur = self._conn.execute(
            """
            INSERT INTO VoucherRedemption (CustomerID, VoucherID, OrderID, DiscountApplied, RedeemedAt)
            VALUES (?, ?, ?, ?, ?)
            """,
            (redemption.customer_id, redemption.voucher_id, redemption.order_id, int(redemption.discount_applied.amount), _iso(redemption.redeemed_at)),
        )
        redemption.redemption_id = cur.lastrowid
        return redemption

    def lock_balances_sorted(self, skus: list[str]) -> list[InventoryBalance]:
        if not skus:
            return []
        ordered = sorted(set(skus))
        placeholders = ",".join("?" for _ in ordered)
        rows = self._conn.execute(
            f"SELECT * FROM InventoryBalance WHERE SKU IN ({placeholders}) ORDER BY SKU ASC, WarehouseID ASC",
            ordered,
        ).fetchall()
        return [
            InventoryBalance(
                warehouse_id=r["WarehouseID"],
                sku=r["SKU"],
                on_hand_qty=r["OnHand"],
                reserved_qty=r["Reserved"],
                damaged_qty=r["Damaged"],
                reorder_point=r["ReorderPoint"],
            )
            for r in rows
        ]

    def save_balance(self, balance: InventoryBalance) -> InventoryBalance:
        self._conn.execute(
            """
            INSERT OR REPLACE INTO InventoryBalance (WarehouseID, SKU, OnHand, Reserved, Damaged, ReorderPoint)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (balance.warehouse_id, balance.sku, balance.on_hand_qty, balance.reserved_qty, balance.damaged_qty, balance.reorder_point),
        )
        return balance

    def save_reservation(self, res: StockReservation) -> StockReservation:
        if res.reservation_id is None:
            cur = self._conn.execute(
                """
                INSERT INTO StockReservation (OrderID, SKU, Quantity, Kind, Status, OperationKey, ExpiresAt)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    res.order_id,
                    res.sku,
                    res.qty,
                    res.kind,
                    res.status,
                    res.operation_key or f"res:{res.order_id}:{res.sku}",
                    _iso(res.expires_at or (datetime.now(timezone.utc) + timedelta(minutes=15))),
                ),
            )
            res.reservation_id = cur.lastrowid
        else:
            self._conn.execute("UPDATE StockReservation SET Status=? WHERE ReservationID=?", (res.status, res.reservation_id))
        return res

    def find_reservations_for_order(self, order_id: int) -> list[StockReservation]:
        rows = self._conn.execute("SELECT * FROM StockReservation WHERE OrderID=?", (order_id,)).fetchall()
        return [
            StockReservation(
                reservation_id=r["ReservationID"],
                order_id=r["OrderID"],
                sku=r["SKU"],
                qty=r["Quantity"],
                kind=r["Kind"],
                status=r["Status"],
                operation_key=r["OperationKey"],
                expires_at=_parse_dt(r["ExpiresAt"]),
            )
            for r in rows
        ]

    def find_expired_active_reservations(self, now: datetime) -> list[StockReservation]:
        rows = self._conn.execute(
            "SELECT * FROM StockReservation WHERE Status='Active' AND ExpiresAt <= ?",
            (now.isoformat(),),
        ).fetchall()
        return [
            StockReservation(
                reservation_id=r["ReservationID"],
                order_id=r["OrderID"],
                sku=r["SKU"],
                qty=r["Quantity"],
                kind=r["Kind"],
                status=r["Status"],
                operation_key=r["OperationKey"],
                expires_at=_parse_dt(r["ExpiresAt"]),
            )
            for r in rows
        ]

    def _hydrate_order(self, r: sqlite3.Row) -> Order:
        oid = r["OrderID"]
        lrows = self._conn.execute("SELECT * FROM OrderLine WHERE OrderID=? ORDER BY OrderLineID", (oid,)).fetchall()
        lines = [
            OrderLine(
                order_line_id=lr["OrderLineID"],
                order_id=oid,
                variant_id=0,
                sku_snapshot=lr["SKU"],
                title_snapshot=lr["VariantSnapshot"],
                unit_price=Money(Decimal(str(lr["UnitPrice"])), "VND"),
                qty=lr["Quantity"],
                line_discount=Money(Decimal(str(lr["LineDiscount"])), "VND"),
            )
            for lr in lrows
        ]
        snap_r = self._conn.execute("SELECT * FROM AddressSnapshot WHERE OrderID=?", (oid,)).fetchone()
        snap = (
            AddressSnapshot(
                snapshot_id=snap_r["SnapshotID"],
                order_id=oid,
                recipient_name=snap_r["RecipientName"],
                phone=snap_r["Phone"],
                street_line=snap_r["StreetLine"],
                city=snap_r["City"],
            )
            if snap_r
            else None
        )
        subtotal = Money(sum((ln.unit_price.amount * ln.qty for ln in lines), Decimal("0.00")), "VND")
        return Order(
            order_id=oid,
            order_number=r["OrderCode"],
            customer_id=r["CustomerID"],
            request_key=r["RequestKey"],
            quote_hash=r["QuoteFingerprint"],
            status=OrderStatus(r["Status"]),
            subtotal=subtotal,
            discount_total=Money(Decimal(str(r["DiscountTotal"])), "VND"),
            shipping_fee=Money(Decimal(str(r["ShippingFee"])), "VND"),
            grand_total=Money(Decimal(str(r["GrandTotal"])), "VND"),
            version=r["Version"],
            placed_at=_parse_dt(r["PlacedAt"]) or datetime.now(timezone.utc),
            delivered_at=_parse_dt(r["DeliveredAt"]),
            lines=lines,
            shipping_address=snap,
        )

    def find_order_by_key(self, customer_id: int, request_key: str) -> Order | None:
        r = self._conn.execute(
            "SELECT * FROM Orders WHERE CustomerID=? AND RequestKey=?",
            (customer_id, request_key),
        ).fetchone()
        return self._hydrate_order(r) if r else None

    def find_order_by_id(self, order_id: int) -> Order | None:
        r = self._conn.execute("SELECT * FROM Orders WHERE OrderID=?", (order_id,)).fetchone()
        return self._hydrate_order(r) if r else None

    def save_order(self, order: Order) -> Order:
        if order.order_id is None:
            exp = order.placed_at + timedelta(minutes=15)
            cur = self._conn.execute(
                """
                INSERT INTO Orders (
                    CustomerID, VoucherID, OrderCode, RequestKey, QuoteFingerprint,
                    Status, ShippingFee, DiscountTotal, GrandTotal, ExpiresAt, PlacedAt, DeliveredAt, Version
                ) VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order.customer_id,
                    order.order_number,
                    order.request_key,
                    order.quote_hash,
                    order.status.value,
                    int(order.shipping_fee.amount),
                    int(order.discount_total.amount),
                    int(order.grand_total.amount),
                    _iso(exp),
                    _iso(order.placed_at),
                    _iso(order.delivered_at),
                    order.version,
                ),
            )
            order.order_id = cur.lastrowid
            for ln in order.lines:
                ln.order_id = order.order_id
                lc = self._conn.execute(
                    """
                    INSERT INTO OrderLine (OrderID, SKU, Quantity, UnitPrice, LineDiscount, SkuSnapshot, VariantSnapshot)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order.order_id,
                        ln.sku_snapshot,
                        ln.qty,
                        int(ln.unit_price.amount),
                        int(ln.line_discount.amount),
                        ln.sku_snapshot,
                        ln.title_snapshot,
                    ),
                )
                ln.order_line_id = lc.lastrowid
            if order.shipping_address is not None:
                sa = order.shipping_address
                self._conn.execute(
                    """
                    INSERT INTO AddressSnapshot (OrderID, RecipientName, Phone, StreetLine, City, PostalCode)
                    VALUES (?, ?, ?, ?, ?, NULL)
                    """,
                    (order.order_id, sa.recipient_name, sa.phone, sa.street_line, sa.city),
                )
        else:
            self._conn.execute(
                "UPDATE Orders SET Status=?, DeliveredAt=?, Version=? WHERE OrderID=?",
                (order.status.value, _iso(order.delivered_at), order.version, order.order_id),
            )
        return order

    def save_payment(self, payment: Payment) -> Payment:
        if payment.payment_id is None:
            cur = self._conn.execute(
                """
                INSERT INTO Payment (OrderID, OperationKey, ProviderRef, Amount, Currency, Status, CapturedAt)
                VALUES (?, ?, ?, ?, ?, ?, NULL)
                """,
                (
                    payment.order_id,
                    payment.idempotency_key,
                    payment.external_ref or None,
                    int(payment.amount.amount),
                    payment.amount.currency,
                    payment.status.value,
                ),
            )
            payment.payment_id = cur.lastrowid
            if isinstance(payment, CardPayment):
                self._conn.execute(
                    "INSERT INTO CardPayment (PaymentID, CardBrand, LastFourDigits, HostedCheckoutUrl) VALUES (?, ?, ?, ?)",
                    (payment.payment_id, payment.card_brand, payment.last4, f"https://pay.atelier.test/{payment.payment_id}"),
                )
            elif isinstance(payment, EWalletPayment):
                self._conn.execute(
                    "INSERT INTO EWalletPayment (PaymentID, WalletProvider, WalletPhone, DeepLinkUrl) VALUES (?, ?, NULL, ?)",
                    (payment.payment_id, payment.wallet_provider, f"vnpay://pay/{payment.payment_id}"),
                )
            elif isinstance(payment, CashOnDelivery):
                self._conn.execute(
                    "INSERT INTO CashOnDelivery (PaymentID, CollectorName, ReceiptNumber, CollectedAt) VALUES (?, ?, NULL, NULL)",
                    (payment.payment_id, payment.collector_name or "Courier"),
                )
        else:
            cap = datetime.now(timezone.utc).isoformat() if payment.status == PaymentStatus.CAPTURED else None
            self._conn.execute(
                "UPDATE Payment SET ProviderRef=?, Status=?, CapturedAt=? WHERE PaymentID=?",
                (payment.external_ref or None, payment.status.value, cap, payment.payment_id),
            )
        return payment

    def find_payment_by_order(self, order_id: int) -> Payment | None:
        r = self._conn.execute("SELECT * FROM Payment WHERE OrderID=? ORDER BY PaymentID DESC LIMIT 1", (order_id,)).fetchone()
        if not r:
            return None
        pid = r["PaymentID"]
        base = dict(
            payment_id=pid,
            order_id=r["OrderID"],
            provider="STRIPE",
            amount=Money(Decimal(str(r["Amount"])), r["Currency"]),
            status=PaymentStatus(r["Status"]),
            external_ref=r["ProviderRef"] or "",
            idempotency_key=r["OperationKey"],
        )
        cp = self._conn.execute("SELECT * FROM CardPayment WHERE PaymentID=?", (pid,)).fetchone()
        if cp:
            return CardPayment(**base, card_brand=cp["CardBrand"], last4=cp["LastFourDigits"])
        ew = self._conn.execute("SELECT * FROM EWalletPayment WHERE PaymentID=?", (pid,)).fetchone()
        if ew:
            base["provider"] = ew["WalletProvider"]
            return EWalletPayment(**base, wallet_provider=ew["WalletProvider"])
        cod = self._conn.execute("SELECT * FROM CashOnDelivery WHERE PaymentID=?", (pid,)).fetchone()
        if cod:
            base["provider"] = "COD"
            return CashOnDelivery(**base, collector_name=cod["CollectorName"] or "")
        return CardPayment(**base)

    def save_shipment(self, shipment: Shipment) -> Shipment:
        carrier_id = getattr(shipment, "carrier_id", 1)
        cur = self._conn.execute(
            """
            INSERT INTO Shipment (OrderID, CarrierID, TrackingRef, Status, ShippingFee, DispatchedAt, DeliveredAt)
            VALUES (?, ?, ?, ?, 0, ?, ?)
            """,
            (shipment.order_id, carrier_id, shipment.tracking_number, shipment.status, _iso(shipment.dispatched_at), _iso(shipment.delivered_at)),
        )
        shipment.shipment_id = cur.lastrowid
        return shipment

    def save_return_request(self, req: ReturnRequest) -> ReturnRequest:
        if req.return_id is None:
            cur = self._conn.execute(
                """
                INSERT INTO ReturnRequest (OrderID, RequestKey, Status, ReasonCode, DecisionNote, RequestedAt)
                VALUES (?, ?, ?, ?, NULL, ?)
                """,
                (req.order_id, f"ret:{req.order_id}:{req.requested_at.timestamp()}", req.status.value, req.reason_code, _iso(req.requested_at)),
            )
            req.return_id = cur.lastrowid
            for rl in req.lines:
                rl.return_id = req.return_id
                rc = self._conn.execute(
                    """
                    INSERT INTO ReturnLine (ReturnID, OrderLineID, Quantity, ReceivedQty, AcceptedQty, SaleableQty, UnitOrdinals)
                    VALUES (?, ?, ?, 0, 0, 0, ?)
                    """,
                    (req.return_id, rl.order_line_id, rl.requested_qty, str(rl.unit_ordinal)),
                )
                rl.return_line_id = rc.lastrowid
        else:
            self._conn.execute("UPDATE ReturnRequest SET Status=? WHERE ReturnID=?", (req.status.value, req.return_id))
        return req

    def find_return_by_id(self, return_id: int) -> ReturnRequest | None:
        r = self._conn.execute("SELECT * FROM ReturnRequest WHERE ReturnID=?", (return_id,)).fetchone()
        if not r:
            return None
        ord_r = self._conn.execute("SELECT CustomerID FROM Orders WHERE OrderID=?", (r["OrderID"],)).fetchone()
        lrows = self._conn.execute("SELECT * FROM ReturnLine WHERE ReturnID=?", (return_id,)).fetchall()
        lines = [
            ReturnLine(
                return_line_id=lr["ReturnLineID"],
                return_id=return_id,
                order_line_id=lr["OrderLineID"],
                requested_qty=lr["Quantity"],
                unit_ordinal=int(lr["UnitOrdinals"].split(",")[0]),
            )
            for lr in lrows
        ]
        return ReturnRequest(
            return_id=return_id,
            order_id=r["OrderID"],
            customer_id=ord_r["CustomerID"] if ord_r else 0,
            reason_code=r["ReasonCode"],
            status=ReturnStatus(r["Status"]),
            requested_at=_parse_dt(r["RequestedAt"]) or datetime.now(timezone.utc),
            lines=lines,
        )

    def save_inspection(self, insp: Inspection) -> Inspection:
        cur = self._conn.execute(
            """
            INSERT INTO Inspection (ReturnLineID, ReceiptRef, ReceivedQty, AcceptedQty, SaleableQty, ConditionNotes, InspectedAt)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                insp.return_line_id,
                f"INSP-{insp.return_line_id}-{insp.inspector_id}",
                insp.received_qty,
                insp.received_qty,
                insp.saleable_qty,
                insp.condition_note,
                _iso(insp.inspected_at),
            ),
        )
        insp.inspection_id = cur.lastrowid
        self._conn.execute(
            "UPDATE ReturnLine SET ReceivedQty=?, AcceptedQty=?, SaleableQty=? WHERE ReturnLineID=?",
            (insp.received_qty, insp.received_qty, insp.saleable_qty, insp.return_line_id),
        )
        return insp

    def save_remedy(self, remedy: ReturnRemedy) -> ReturnRemedy:
        cur = self._conn.execute(
            "INSERT INTO ReturnRemedy (ReturnID, OperationKey, Status, IssuedAt) VALUES (?, ?, ?, ?)",
            (remedy.return_id, remedy.operation_key, remedy.status, _iso(remedy.created_at)),
        )
        remedy.remedy_id = cur.lastrowid
        if isinstance(remedy, RefundRemedy):
            self._conn.execute(
                "INSERT INTO RefundRemedy (RemedyID, PaymentID, ProviderRef, Amount, CompletedAt) VALUES (?, ?, ?, ?, ?)",
                (remedy.remedy_id, remedy.payment_id, remedy.provider_refund_ref or None, int(remedy.refund_amount.amount), _iso(datetime.now(timezone.utc))),
            )
        elif isinstance(remedy, ExchangeRemedy):
            self._conn.execute(
                "INSERT INTO ExchangeRemedy (RemedyID, ReplacementSKU, Quantity, TrackingRef, ExchangeStatus) VALUES (?, ?, 1, NULL, ?)",
                (remedy.remedy_id, remedy.replacement_sku, remedy.status),
            )
        return remedy

    def total_refunded_for_order(self, order_id: int) -> str:
        r = self._conn.execute(
            """
            SELECT COALESCE(SUM(rf.Amount), 0) AS total
            FROM RefundRemedy rf
            JOIN ReturnRemedy rm ON rm.RemedyID = rf.RemedyID
            JOIN ReturnRequest rq ON rq.ReturnID = rm.ReturnID
            WHERE rq.OrderID = ?
            """,
            (order_id,),
        ).fetchone()
        return str(r["total"] if r else 0)

    def save_review(self, review: Review) -> Review:
        cur = self._conn.execute(
            """
            INSERT INTO Review (CustomerID, OrderLineID, Rating, FitRating, Comment, Published, CreatedAt)
            VALUES (?, ?, ?, 'TrueToSize', ?, ?, ?)
            """,
            (review.customer_id, review.order_line_id, review.rating, review.comment, int(review.published), _iso(review.created_at)),
        )
        review.review_id = cur.lastrowid
        return review
