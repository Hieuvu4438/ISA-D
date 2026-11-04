import React from "react";
import ReactDOM from "react-dom/client";
import {
  BrowserRouter,
  Link,
  NavLink,
  Navigate,
  Outlet,
  Route,
  Routes,
  useLocation,
} from "react-router-dom";
import { ShoppingBag, UserRound, ArrowUpRight, Menu, X } from "lucide-react";
import { AuthProvider, useAuth } from "./auth";
import {
  AccountPage,
  CartPage,
  CheckoutPage,
  HelpPage,
  LoginPage,
  OrderPage,
  OrdersPage,
  ProductPage,
  Store,
} from "./customer";
import {
  AccessPage,
  CataloguePage,
  FinancePage,
  InventoryPage,
  Overview,
  ReportsPage,
  StaffLayout,
  StaffOrders,
  StaffReturns,
} from "./staff";
import { Loading } from "./ui";
import "./styles.css";

function Frame() {
  const { user, logout } = useAuth(),
    [menu, setMenu] = React.useState(false),
    location = useLocation();
  React.useEffect(() => {
    setMenu(false);
    window.scrollTo(0, 0);
  }, [location.pathname]);
  const staff = user?.roles.some((x) => x !== "customer");
  return (
    <>
      <a className="skip-link" href="#main-content">
        Đến nội dung chính
      </a>
      <div className="announcement">
        Miễn phí giao hàng cho đơn từ 1.000.000 ₫ <span>·</span> Tìm điều vừa
        vặn với bạn
      </div>
      <header className="site-header">
        <Link
          className="wordmark"
          to="/"
          aria-label="Atelier Fashion — Trang chủ"
        >
          atelier<span>FASHION</span>
        </Link>
        <button
          className="mobile-menu icon-button"
          aria-label={menu ? "Đóng điều hướng" : "Mở điều hướng"}
          aria-expanded={menu}
          onClick={() => setMenu((x) => !x)}
        >
          {menu ? <X /> : <Menu />}
        </button>
        <nav
          className={menu ? "main-nav open" : "main-nav"}
          aria-label="Điều hướng chính"
        >
          <NavLink to="/" end>
            Bộ sưu tập
          </NavLink>
          <NavLink to="/help">Mua sắm cùng Atelier</NavLink>
          {user && <NavLink to="/orders">Đơn hàng</NavLink>}
          {staff && (
            <NavLink to="/staff">
              Vận hành <ArrowUpRight size={14} />
            </NavLink>
          )}
        </nav>
        <div className="header-actions">
          <Link
            className="icon-button"
            to={user ? "/account" : "/login"}
            aria-label={user ? "Tài khoản" : "Đăng nhập"}
          >
            <UserRound size={21} />
            <span>{user ? user.name.split(" ").slice(-1) : "Đăng nhập"}</span>
          </Link>
          <Link
            className="icon-button bag-link"
            to="/cart"
            aria-label="Giỏ hàng"
          >
            <ShoppingBag size={21} />
            <span>Giỏ hàng</span>
          </Link>
          {user && (
            <button
              className="logout-link"
              onClick={() => logout().catch(() => {})}
            >
              Đăng xuất
            </button>
          )}
        </div>
      </header>
      <div id="main-content">
        <Outlet />
      </div>
      <footer className="site-footer">
        <div>
          <Link className="wordmark" to="/">
            atelier<span>FASHION</span>
          </Link>
          <p>Chọn ít hơn. Chọn vừa vặn hơn.</p>
        </div>
        <div>
          <h2>Mua sắm</h2>
          <Link to="/">Bộ sưu tập</Link>
          <Link to="/orders">Theo dõi đơn</Link>
        </div>
        <div>
          <h2>Đồng hành</h2>
          <Link to="/help">Giao hàng & đổi trả</Link>
          <Link to="/account">Tài khoản của bạn</Link>
        </div>
        <p className="footer-note">
          Atelier Fashion · Hệ thống minh họa học phần. Danh mục và giao dịch
          thử nghiệm không phải hoạt động bán hàng thật.
        </p>
      </footer>
    </>
  );
}

function Guard({
  staff = false,
  roles = [],
}: {
  staff?: boolean;
  roles?: string[];
}) {
  const { user, ready } = useAuth(),
    location = useLocation();
  if (!ready)
    return (
      <div className="page">
        <Loading />
      </div>
    );
  if (!user)
    return (
      <Navigate
        to={`/login?next=${encodeURIComponent(location.pathname)}`}
        replace
      />
    );
  if (
    (staff && !user.roles.some((x) => x !== "customer")) ||
    (roles.length > 0 && !roles.some((x) => user.roles.includes(x)))
  )
    return (
      <main className="page">
        <h1>Chức năng dành cho vai trò khác</h1>
        <p>Tài khoản hiện tại không có quyền vào khu vực này.</p>
        <Link to="/">Về cửa hàng</Link>
      </main>
    );
  return <Outlet />;
}

class ErrorBoundary extends React.Component<
  { children: React.ReactNode },
  { failed: boolean }
> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <main className="page">
        <h1>Trang chưa tải được.</h1>
        <p>Hãy tải lại trang để khôi phục phiên làm việc.</p>
        <button className="button" onClick={() => window.location.reload()}>
          Tải lại
        </button>
      </main>
    ) : (
      this.props.children
    );
  }
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route element={<Frame />}>
              <Route index element={<Store />} />
              <Route path="login" element={<LoginPage />} />
              <Route path="products/:slug" element={<ProductPage />} />
              <Route path="help" element={<HelpPage />} />
              <Route element={<Guard />}>
                <Route path="cart" element={<CartPage />} />
                <Route path="checkout" element={<CheckoutPage />} />
                <Route path="orders" element={<OrdersPage />} />
                <Route path="orders/:id" element={<OrderPage />} />
                <Route path="account" element={<AccountPage />} />
              </Route>
              <Route element={<Guard staff />}>
                <Route path="staff" element={<StaffLayout />}>
                  <Route index element={<Overview />} />
                  <Route element={<Guard roles={["merchandiser"]} />}>
                    <Route path="catalogue" element={<CataloguePage />} />
                  </Route>
                  <Route element={<Guard roles={["warehouse", "manager"]} />}>
                    <Route path="inventory" element={<InventoryPage />} />
                  </Route>
                  <Route
                    element={
                      <Guard
                        roles={["warehouse", "service", "finance", "manager"]}
                      />
                    }
                  >
                    <Route path="orders" element={<StaffOrders />} />
                  </Route>
                  <Route
                    element={
                      <Guard roles={["warehouse", "service", "finance"]} />
                    }
                  >
                    <Route path="returns" element={<StaffReturns />} />
                  </Route>
                  <Route element={<Guard roles={["finance"]} />}>
                    <Route path="finance" element={<FinancePage />} />
                  </Route>
                  <Route element={<Guard roles={["manager", "finance"]} />}>
                    <Route path="reports" element={<ReportsPage />} />
                  </Route>
                  <Route element={<Guard roles={["admin", "manager"]} />}>
                    <Route path="access" element={<AccessPage />} />
                  </Route>
                </Route>
              </Route>
              <Route
                path="*"
                element={
                  <main className="page">
                    <h1>Không tìm thấy trang.</h1>
                    <Link to="/">Về bộ sưu tập</Link>
                  </main>
                }
              />
            </Route>
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </ErrorBoundary>
  </React.StrictMode>,
);
