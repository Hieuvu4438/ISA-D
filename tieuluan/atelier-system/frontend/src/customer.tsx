import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import {
  Link,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  Camera,
  Mic,
  Search,
  ShoppingBag,
  Check,
  Minus,
  Plus,
  Trash2,
  Package,
  ShieldCheck,
} from "lucide-react";
import { api, ApiError, date, key, money } from "./api";
import { useAuth } from "./auth";
import {
  ActionForm,
  Badge,
  Empty,
  Field,
  Loading,
  Notice,
  ProductCard,
  Table,
  formData,
  useLoad,
} from "./ui";
import type {
  Address,
  Cart,
  Order,
  Product,
  Quote,
  ReturnRequest,
  User,
} from "./types";

export function LoginPage() {
  const { setSession } = useAuth(),
    navigate = useNavigate(),
    [params] = useSearchParams();
  const [register, setRegister] = useState(false);
  return (
    <main className="page auth-page">
      <div className="auth-story">
        <img src="/assets/collection.jpg" alt="Bộ sưu tập trang phục Atelier" />
        <div>
          <h1>
            Mỗi ngày,
            <br />
            một lựa chọn vừa vặn.
          </h1>
          <p>Không gian riêng cho những món đồ bạn yêu thích.</p>
        </div>
      </div>
      <section className="auth-form">
        <h2>{register ? "Tạo tài khoản" : "Chào mừng trở lại"}</h2>
        <p>
          {register
            ? "Lưu địa chỉ và theo dõi đơn hàng của bạn."
            : "Đăng nhập để tiếp tục mua sắm."}
        </p>
        <ActionForm
          label={register ? "Tạo tài khoản" : "Đăng nhập"}
          submit={async (e) => {
            const data = formData(e.currentTarget);
            const session = await api<{ user: User; csrf: string }>(
              register ? "/auth/register" : "/auth/login",
              "POST",
              register
                ? {
                    name: data.name,
                    email: data.email,
                    password: data.password,
                  }
                : {
                    email: data.email,
                    password: data.password,
                    code: data.code || null,
                  },
            );
            setSession(session);
            navigate(
              params.get("next")?.startsWith("/") &&
                !params.get("next")?.startsWith("//")
                ? params.get("next")!
                : "/",
            );
          }}
        >
          {register && (
            <Field label="Họ tên">
              <input name="name" required minLength={2} autoComplete="name" />
            </Field>
          )}
          <Field label="Email">
            <input name="email" type="email" required autoComplete="email" />
          </Field>
          <Field
            label="Mật khẩu"
            hint={register ? "Tối thiểu 10 ký tự." : undefined}
          >
            <input
              name="password"
              type="password"
              required
              minLength={register ? 10 : 1}
              autoComplete={register ? "new-password" : "current-password"}
            />
          </Field>
          {!register && (
            <Field label="Mã xác thực hai bước (nếu đã bật)">
              <input
                name="code"
                inputMode="numeric"
                pattern="[0-9]{6}"
                maxLength={6}
                autoComplete="one-time-code"
              />
            </Field>
          )}
        </ActionForm>
        <button className="text-button" onClick={() => setRegister((x) => !x)}>
          {register
            ? "Đã có tài khoản? Đăng nhập"
            : "Chưa có tài khoản? Đăng ký"}
        </button>
        <div className="demo-note">
          <strong>Tài khoản dùng thử</strong>
          <p>
            customer@atelier.local
            <br />
            Mật khẩu: AtelierDemo2026!
          </p>
          <small>Dữ liệu cửa hàng và giao dịch ở chế độ thử nghiệm.</small>
        </div>
      </section>
    </main>
  );
}

export function Store() {
  const [params, setParams] = useSearchParams(),
    [query, setQuery] = useState(params.get("q") || ""),
    [error, setError] = useState(""),
    [uploadResults, setUploadResults] = useState<Product[] | null>(null),
    [transcript, setTranscript] = useState(""),
    [uploading, setUploading] = useState(false);
  const { user } = useAuth();
  const categories = useLoad<{ id: string; name: string }[]>("/categories", []);
  const filter = new URLSearchParams(params);
  const mode = filter.get("mode") || "catalogue";
  filter.delete("mode");
  const result = useLoad<Product[] | { items: Product[]; message?: string }>(
    mode === "ai" ? `/ai/search?${filter}` : `/products?${filter}`,
    [],
  );
  const products =
    uploadResults ??
    (Array.isArray(result.data) ? result.data : result.data.items);
  function setFilter(name: string, value: string) {
    const next = new URLSearchParams(params);
    value ? next.set(name, value) : next.delete(name);
    setParams(next);
    setUploadResults(null);
  }
  async function upload(file: File | undefined, kind: "voice" | "image") {
    if (!file) return;
    setError("");
    if (!user) {
      setError("Đăng nhập trước khi gửi hình ảnh hoặc âm thanh.");
      return;
    }
    setUploading(true);
    try {
      const form = new FormData();
      form.append("file", file);
      const response = await api<{ items?: Product[]; transcript?: string }>(
        `/ai/${kind}`,
        "POST",
        form,
      );
      if (kind === "image") setUploadResults(response.items || []);
      else setTranscript(response.transcript || "");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setUploading(false);
    }
  }
  return (
    <main>
      <section className="collection-hero page">
        <div className="collection-copy">
          <h1>
            Đẹp từ những
            <br />
            <em>điều vừa vặn.</em>
          </h1>
          <p>
            Chất liệu dễ chịu. Đường nét giản dị.
            <br />
            Những thiết kế để bạn mặc theo cách của mình.
          </p>
          <a href="#collection" className="button">
            Khám phá bộ sưu tập <ArrowUpRight size={18} />
          </a>
          <div className="hero-foot">
            <span>Atelier essentials</span>
            <span>Thiết kế cho mỗi ngày</span>
          </div>
        </div>
        <div className="hero-photo">
          <img
            src="/assets/collection.jpg"
            alt="Những trang phục với chất liệu và gam màu tự nhiên"
          />
          <div className="photo-caption">Tự nhiên trong từng lựa chọn.</div>
        </div>
      </section>
      <section className="page collection" id="collection">
        <div className="section-heading">
          <div>
            <h2>Tủ đồ của bạn, bắt đầu từ đây.</h2>
            <p>Chọn một thiết kế. Tìm màu và cỡ phù hợp.</p>
          </div>
          <span>{products.length} thiết kế</span>
        </div>
        <form
          className="search-bar"
          onSubmit={(e) => {
            e.preventDefault();
            setFilter("q", query);
          }}
        >
          <Search size={20} />
          <label className="sr-only" htmlFor="search">
            Tìm sản phẩm
          </label>
          <input
            id="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Tìm sơ mi linen, váy mùa hè…"
          />
          <button className="button" type="submit">
            Tìm kiếm
          </button>
        </form>
        <div className="filters">
          <Field label="Danh mục">
            <select
              value={params.get("category") || ""}
              onChange={(e) => setFilter("category", e.target.value)}
            >
              <option value="">Tất cả thiết kế</option>
              {categories.data.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Kích cỡ">
            <select
              value={params.get("size") || ""}
              onChange={(e) => setFilter("size", e.target.value)}
            >
              <option value="">Tất cả cỡ</option>
              {["S", "M", "L", "One size"].map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
          </Field>
          <Field label="Màu sắc">
            <select
              value={params.get("colour") || ""}
              onChange={(e) => setFilter("colour", e.target.value)}
            >
              <option value="">Tất cả màu</option>
              {["Ngà", "Xanh mực", "Xanh"].map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
          </Field>
          <Field label="Ngân sách">
            <select
              value={params.get("max_price") || ""}
              onChange={(e) => setFilter("max_price", e.target.value)}
            >
              <option value="">Mọi mức giá</option>
              <option value="400000">Đến 400.000 ₫</option>
              <option value="600000">Đến 600.000 ₫</option>
              <option value="1000000">Đến 1.000.000 ₫</option>
            </select>
          </Field>
          <Field label="Cách tìm">
            <select
              value={mode}
              onChange={(e) => setFilter("mode", e.target.value)}
            >
              <option value="catalogue">Từ khóa</option>
              <option value="ai">Gợi ý thông minh</option>
            </select>
          </Field>
        </div>
        <div className="discovery-tools">
          <label className="upload-control">
            <Camera size={17} />
            Tìm bằng ảnh
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={(e) => upload(e.target.files?.[0], "image")}
              disabled={uploading}
            />
          </label>
          <label className="upload-control">
            <Mic size={17} />
            Tải bản ghi giọng nói
            <input
              type="file"
              accept="audio/wav,audio/flac"
              onChange={(e) => upload(e.target.files?.[0], "voice")}
              disabled={uploading}
            />
          </label>
          {uploadResults && (
            <button
              className="text-button"
              onClick={() => setUploadResults(null)}
            >
              Quay lại danh mục
            </button>
          )}
        </div>
        {transcript && (
          <form
            className="transcript"
            onSubmit={(e) => {
              e.preventDefault();
              setQuery(transcript);
              const next = new URLSearchParams(params);
              next.set("q", transcript);
              next.set("mode", "ai");
              setParams(next);
              setTranscript("");
            }}
          >
            <Field label="Kiểm tra nội dung nhận dạng trước khi tìm">
              <input
                value={transcript}
                onChange={(e) => setTranscript(e.target.value)}
              />
            </Field>
            <button className="button">Xác nhận và tìm</button>
          </form>
        )}
        <Notice error={error || result.error} />
        {result.loading || uploading ? (
          <Loading />
        ) : products.length ? (
          <div className="product-grid">
            {products.map((p) => (
              <ProductCard key={p.id} product={p} />
            ))}
          </div>
        ) : (
          <Empty title="Chưa tìm thấy thiết kế phù hợp.">
            <p>Thử bỏ bớt bộ lọc hoặc tìm bằng tên sản phẩm, chất liệu.</p>
            <button
              className="text-button"
              onClick={() => {
                setParams({});
                setQuery("");
                setUploadResults(null);
              }}
            >
              Xem tất cả
            </button>
          </Empty>
        )}
        <div className="store-promises">
          <div>
            <Package size={22} />
            <p>
              <strong>Chọn đúng biến thể</strong>
              <span>Size và màu rõ ràng cho từng SKU.</span>
            </p>
          </div>
          <div>
            <ShieldCheck size={22} />
            <p>
              <strong>An tâm sau khi mua</strong>
              <span>Yêu cầu đổi trả trong 14 ngày theo chính sách.</span>
            </p>
          </div>
        </div>
      </section>
    </main>
  );
}

export function ProductPage() {
  const { slug } = useParams(),
    { user } = useAuth(),
    navigate = useNavigate();
  const result = useLoad<Product | null>(`/products/${slug}`, null),
    [size, setSize] = useState(""),
    [colour, setColour] = useState(""),
    [quantity, setQuantity] = useState(1),
    [message, setMessage] = useState(""),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const rec = useLoad<{ items: Product[] }>(
    result.data ? `/ai/recommend/${result.data.id}` : "",
    { items: [] },
  );
  const reviews = useLoad<
    { id: string; rating: number; text: string; author: string }[]
  >(result.data ? `/products/${result.data.id}/reviews` : "", []);
  const p = result.data,
    variant = p?.variants.find(
      (v) => v.size === size && v.colour === colour && v.active,
    );
  useEffect(() => {
    setSize("");
    setColour("");
    setMessage("");
    setError("");
  }, [slug]);
  async function add() {
    if (!user) {
      navigate(`/login?next=/products/${slug}`);
      return;
    }
    if (!variant) return;
    setBusy(true);
    setError("");
    try {
      const cart = await api<Cart>("/cart");
      const old = cart.lines.find((l) => l.sku === variant.sku)?.quantity || 0;
      await api("/cart", "PUT", {
        sku: variant.sku,
        quantity: old + quantity,
        revision: cart.revision,
      });
      setMessage("Đã thêm vào giỏ hàng. Tồn kho được giữ khi đặt đơn.");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (result.loading)
    return (
      <main className="page">
        <Loading />
      </main>
    );
  if (!p)
    return (
      <main className="page">
        <Notice error={result.error} />
        <Link to="/">Quay lại bộ sưu tập</Link>
      </main>
    );
  return (
    <main className="page">
      <nav className="breadcrumb">
        <Link to="/">Bộ sưu tập</Link>
        <span>/</span>
        <span>{p.title}</span>
      </nav>
      <section className="product-detail">
        <div className="detail-photo">
          <img src={p.images[0]} alt={p.title} />
        </div>
        <div className="detail-copy">
          <p className="product-category">
            {p.category} · {p.material}
          </p>
          <h1>{p.title}</h1>
          <p className="detail-price">
            {money(
              variant?.price ??
                Math.min(
                  ...p.variants.filter((v) => v.active).map((v) => v.price),
                ),
            )}
          </p>
          <p>{p.description}</p>
          <fieldset>
            <legend>Màu sắc{colour && `: ${colour}`}</legend>
            <div className="choices">
              {[
                ...new Set(
                  p.variants.filter((v) => v.active).map((v) => v.colour),
                ),
              ].map((c) => (
                <button
                  key={c}
                  className={colour === c ? "selected" : ""}
                  onClick={() => setColour(c)}
                  aria-pressed={colour === c}
                >
                  {c}
                </button>
              ))}
            </div>
          </fieldset>
          <fieldset>
            <legend>Kích cỡ</legend>
            <div className="choices">
              {[
                ...new Set(
                  p.variants.filter((v) => v.active).map((v) => v.size),
                ),
              ].map((s) => (
                <button
                  key={s}
                  className={size === s ? "selected" : ""}
                  onClick={() => setSize(s)}
                  aria-pressed={size === s}
                >
                  {s}
                </button>
              ))}
            </div>
          </fieldset>
          <div className="quantity">
            <button
              aria-label="Giảm số lượng"
              onClick={() => setQuantity((x) => Math.max(1, x - 1))}
            >
              <Minus size={16} />
            </button>
            <output>{quantity}</output>
            <button
              aria-label="Tăng số lượng"
              onClick={() => setQuantity((x) => Math.min(100, x + 1))}
            >
              <Plus size={16} />
            </button>
          </div>
          <p className="availability">
            {variant
              ? `${variant.sku} · ${variant.available > 0 ? `Còn ${variant.available} sản phẩm` : "Tạm hết hàng"}`
              : "Chọn màu và cỡ để xem tồn kho."}
          </p>
          <button
            className="button full"
            disabled={!variant || variant.available < quantity || busy}
            onClick={add}
          >
            <ShoppingBag size={18} />
            {busy ? "Đang thêm…" : "Thêm vào giỏ hàng"}
          </button>
          <Notice success={message} error={error} />
          {message && (
            <Link className="text-link" to="/cart">
              Xem giỏ hàng <ArrowRight size={16} />
            </Link>
          )}
          <details open>
            <summary>Chất liệu & chăm sóc</summary>
            <p>
              {p.material}. {p.care}
            </p>
          </details>
          {p.size_chart && (
            <details>
              <summary>Bảng cỡ tham khảo</summary>
              <p>
                {p.size_chart.name} · Phiên bản {p.size_chart.version}. Số đo
                mang tính tham khảo.
              </p>
              <Table headers={["Cỡ", "Ngực (cm)", "Eo (cm)"]}>
                {p.size_chart.measurements.map((r, i) => (
                  <tr key={i}>
                    <td>{r.size}</td>
                    <td>{r.chest_cm}</td>
                    <td>{r.waist_cm}</td>
                  </tr>
                ))}
              </Table>
            </details>
          )}
          <details>
            <summary>Giao hàng & đổi trả</summary>
            <p>
              Phí giao 30.000 ₫, miễn phí từ 1.000.000 ₫. Yêu cầu đổi trả trong
              14 ngày sau giao, theo điều kiện kiểm hàng.
            </p>
            <Link to="/help">Đọc chính sách</Link>
          </details>
        </div>
      </section>
      <section className="related">
        <h2>Có thể bạn cũng thích</h2>
        <p>
          Các thiết kế tương đồng về nội dung. Gợi ý không bảo đảm độ vừa và
          không giữ hàng.
        </p>
        <div className="product-grid">
          {rec.data.items.map((p) => (
            <ProductCard key={p.id} product={p} />
          ))}
        </div>
      </section>
      <section className="related">
        <h2>Đánh giá từ người đã mua</h2>
        {reviews.data.length ? (
          reviews.data.map((r) => (
            <blockquote key={r.id}>
              <p>
                {r.rating}/5 — {r.text}
              </p>
              <cite>{r.author}</cite>
            </blockquote>
          ))
        ) : (
          <p>Chưa có đánh giá được duyệt.</p>
        )}
      </section>
    </main>
  );
}

export function CartPage() {
  const { user, ready } = useAuth(),
    navigate = useNavigate(),
    cart = useLoad<Cart>("/cart", { revision: 0, lines: [] }),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  useEffect(() => {
    if (ready && !user) navigate("/login?next=/cart");
  }, [ready, user, navigate]);
  async function update(sku: string, quantity: number) {
    setBusy(true);
    setError("");
    try {
      cart.setData(
        await api<Cart>("/cart", "PUT", {
          sku,
          quantity,
          revision: cart.data.revision,
        }),
      );
    } catch (e) {
      setError((e as Error).message);
      cart.reload();
    } finally {
      setBusy(false);
    }
  }
  const total = cart.data.lines.reduce(
    (a, l) => a + l.variant.price * l.quantity,
    0,
  );
  return (
    <main className="page narrow">
      <h1>Giỏ hàng của bạn</h1>
      <p>
        Giỏ hàng lưu lựa chọn, chưa giữ tồn kho. Giá và tồn được kiểm tra khi
        đặt đơn.
      </p>
      <Notice error={error || cart.error} />
      {cart.loading ? (
        <Loading />
      ) : cart.data.lines.length ? (
        <div className="checkout-layout">
          <div>
            {cart.data.lines.map((l) => (
              <article className="cart-line" key={l.sku}>
                <img src={l.product.images[0]} alt={l.product.title} />
                <div>
                  <Link to={`/products/${l.product.slug}`}>
                    <h3>{l.product.title}</h3>
                  </Link>
                  <p>
                    {l.variant.size} / {l.variant.colour}
                  </p>
                  <small>
                    {l.sku} · Còn {l.available}
                  </small>
                  <div className="quantity">
                    <button
                      disabled={busy}
                      aria-label={`Giảm ${l.product.title}`}
                      onClick={() => update(l.sku, Math.max(0, l.quantity - 1))}
                    >
                      <Minus size={14} />
                    </button>
                    <output>{l.quantity}</output>
                    <button
                      disabled={busy || l.quantity >= 100}
                      aria-label={`Tăng ${l.product.title}`}
                      onClick={() => update(l.sku, l.quantity + 1)}
                    >
                      <Plus size={14} />
                    </button>
                    <button
                      aria-label={`Xóa ${l.product.title}`}
                      disabled={busy}
                      onClick={() => update(l.sku, 0)}
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>
                </div>
                <strong>{money(l.variant.price * l.quantity)}</strong>
              </article>
            ))}
          </div>
          <aside className="summary">
            <h2>Tạm tính</h2>
            <div className="summary-row">
              <span>Tiền hàng</span>
              <strong>{money(total)}</strong>
            </div>
            <p>Phí giao hàng được xác nhận ở bước tiếp theo.</p>
            <Link className="button full" to="/checkout">
              Tiếp tục đặt hàng <ArrowRight size={17} />
            </Link>
            <Link className="text-link" to="/">
              Tiếp tục mua sắm
            </Link>
          </aside>
        </div>
      ) : (
        <Empty title="Giỏ hàng đang trống.">
          <Link className="button" to="/">
            Khám phá bộ sưu tập
          </Link>
        </Empty>
      )}
    </main>
  );
}

export function CheckoutPage() {
  const navigate = useNavigate(),
    addresses = useLoad<Address[]>("/addresses", []),
    [addressId, setAddressId] = useState(""),
    [quote, setQuote] = useState<Quote | null>(null),
    [consent, setConsent] = useState(false),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  useEffect(() => {
    if (addresses.data.length && !addressId) setAddressId(addresses.data[0].id);
  }, [addresses.data, addressId]);
  async function refreshQuote() {
    setBusy(true);
    setError("");
    setConsent(false);
    try {
      setQuote(
        await api<Quote>("/checkout/quote", "POST", { address_id: addressId }),
      );
    } catch (e) {
      setError((e as Error).message);
      setQuote(null);
    } finally {
      setBusy(false);
    }
  }
  async function submit() {
    if (!quote || !consent) return;
    setBusy(true);
    setError("");
    const cacheKey = `checkout:${quote.quote_hash}`;
    let requestKey = sessionStorage.getItem(cacheKey);
    if (!requestKey) {
      requestKey = key();
      sessionStorage.setItem(cacheKey, requestKey);
    }
    try {
      const order = await api<Order>("/checkout", "POST", {
        address_id: addressId,
        quote_hash: quote.quote_hash,
        revision: quote.revision,
        request_key: requestKey,
      });
      navigate(`/orders/${order.id}`);
    } catch (e) {
      setError((e as Error).message);
      if (e instanceof ApiError && e.status === 409) {
        setQuote(null);
        setConsent(false);
      }
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="page narrow">
      <h1>Xác nhận đơn hàng</h1>
      <p>Kiểm tra địa chỉ, đúng size/màu và tổng tiền trước khi đặt.</p>
      <Notice error={error || addresses.error} />
      <div className="checkout-layout">
        <section>
          <h2>Địa chỉ nhận hàng</h2>
          {addresses.loading ? (
            <Loading />
          ) : addresses.data.length ? (
            <div className="address-list">
              {addresses.data.map((a) => (
                <label
                  key={a.id}
                  className={`address-option ${addressId === a.id ? "selected" : ""}`}
                >
                  <input
                    type="radio"
                    name="address"
                    checked={addressId === a.id}
                    onChange={() => {
                      setAddressId(a.id);
                      setQuote(null);
                      setConsent(false);
                    }}
                  />
                  <span>
                    <strong>
                      {a.recipient} · {a.phone}
                    </strong>
                    <br />
                    {a.line}, {a.city}
                  </span>
                </label>
              ))}
            </div>
          ) : (
            <p>
              Chưa có địa chỉ. <Link to="/account">Thêm địa chỉ nhận hàng</Link>
            </p>
          )}
          <button
            className="button secondary"
            disabled={!addressId || busy}
            onClick={refreshQuote}
          >
            Kiểm tra báo giá
          </button>
          {quote && (
            <>
              <h2>Sản phẩm đã xác nhận</h2>
              {quote.lines.map((l) => (
                <div className="order-line" key={l.sku}>
                  <div>
                    <strong>{l.snapshot.title}</strong>
                    <p>
                      {l.snapshot.size} / {l.snapshot.colour} · {l.sku}
                    </p>
                  </div>
                  <span>
                    {l.quantity} × {money(l.unit_price)}
                  </span>
                </div>
              ))}
            </>
          )}
        </section>
        <aside className="summary">
          <h2>Chi tiết thanh toán</h2>
          {quote ? (
            <>
              <div className="summary-row">
                <span>Tiền hàng</span>
                <span>{money(quote.total - quote.shipping)}</span>
              </div>
              <div className="summary-row">
                <span>Giao hàng</span>
                <span>{money(quote.shipping)}</span>
              </div>
              <div className="summary-row total">
                <strong>Tổng tiền</strong>
                <strong>{money(quote.total)}</strong>
              </div>
              <label className="check-label">
                <input
                  type="checkbox"
                  checked={consent}
                  onChange={(e) => setConsent(e.target.checked)}
                />
                <span>Tôi xác nhận sản phẩm, địa chỉ và tổng tiền trên.</span>
              </label>
              <button
                className="button full"
                disabled={!consent || busy}
                onClick={submit}
              >
                {busy ? "Đang đặt hàng…" : "Đặt hàng & thanh toán"}
              </button>
              <small>
                Giữ tồn kho 15 phút chờ xác nhận thanh toán. Trang trả về của
                nhà cung cấp không tự xác nhận đã trả tiền.
              </small>
            </>
          ) : (
            <p>Chọn địa chỉ và kiểm tra báo giá để tiếp tục.</p>
          )}
        </aside>
      </div>
    </main>
  );
}

export function OrdersPage() {
  const result = useLoad<Order[]>("/orders", []);
  return (
    <main className="page narrow">
      <h1>Đơn hàng của bạn</h1>
      <Notice error={result.error} />
      {result.loading ? (
        <Loading />
      ) : result.data.length ? (
        <div className="orders-list">
          {result.data.map((o) => (
            <Link className="order-list-row" to={`/orders/${o.id}`} key={o.id}>
              <div>
                <strong>Đơn #{o.id.slice(0, 8).toUpperCase()}</strong>
                <p>
                  {date(o.created_at)} ·{" "}
                  {o.lines.reduce((n, l) => n + l.quantity, 0)} sản phẩm
                </p>
              </div>
              <Badge value={o.status} />
              <strong>{money(o.total)}</strong>
              <ArrowRight size={18} />
            </Link>
          ))}
        </div>
      ) : (
        <Empty title="Bạn chưa có đơn hàng.">
          <Link className="button" to="/">
            Bắt đầu mua sắm
          </Link>
        </Empty>
      )}
    </main>
  );
}

export function OrderPage() {
  const { id } = useParams(),
    result = useLoad<Order | null>(`/orders/${id}`, null),
    health = useLoad<{ demo: boolean; payment_provider: string }>("/health", {
      demo: false,
      payment_provider: "",
    }),
    products = useLoad<Product[]>("/products", []);
  const [error, setError] = useState(""),
    [success, setSuccess] = useState(""),
    [busy, setBusy] = useState(false),
    [selected, setSelected] = useState(""),
    [remedy, setRemedy] = useState("refund");
  const order = result.data;
  useEffect(() => {
    if (!order || order.status !== "PendingPayment") return;
    const timer = setInterval(result.reload, 5000);
    return () => clearInterval(timer);
  }, [order?.status, id]);
  async function action(task: () => Promise<unknown>, message: string) {
    setBusy(true);
    setError("");
    try {
      await task();
      setSuccess(message);
      result.reload();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function tick() {
    await api("/demo/tick", "POST");
    await api("/demo/tick", "POST");
  }
  if (result.loading && !order)
    return (
      <main className="page">
        <Loading />
      </main>
    );
  if (!order)
    return (
      <main className="page">
        <Notice error={result.error} />
      </main>
    );
  const line = order.lines.find((x) => x.id === selected),
    p = products.data.find((x) => x.id === line?.snapshot.product_id);
  const payment =
    order.payments.find((x) => x.status === "Succeeded") || order.payments[0];
  return (
    <main className="page narrow">
      <Link className="text-link" to="/orders">
        Tất cả đơn hàng
      </Link>
      <div className="section-heading">
        <div>
          <h1>Đơn #{order.id.slice(0, 8).toUpperCase()}</h1>
          <p>{date(order.created_at)}</p>
        </div>
        <Badge value={order.status} />
      </div>
      <Notice error={error || result.error} success={success} />
      <div className="checkout-layout">
        <section>
          <div className="status-strip">
            <div>
              <span>Thanh toán</span>
              <Badge value={payment?.status || "Pending"} />
            </div>
            <div>
              <span>Giao hàng</span>
              <Badge value={order.shipment?.status || "Pending"} />
            </div>
            <div>
              <span>Hoàn tiền</span>
              <span>
                {order.refunds.length
                  ? order.refunds.map((r) => (
                      <Badge key={r.id} value={r.status} />
                    ))
                  : "Chưa có"}
              </span>
            </div>
          </div>
          <h2>Thông tin đã mua</h2>
          {order.lines.map((l) => (
            <div className="cart-line" key={l.id}>
              <img
                src={l.snapshot.image || "/assets/shirt.jpg"}
                alt={l.snapshot.title}
              />
              <div>
                <h3>{l.snapshot.title}</h3>
                <p>
                  {l.snapshot.size} / {l.snapshot.colour} · SL {l.quantity}
                </p>
                <small>{l.sku}</small>
              </div>
              <strong>{money(l.unit_price * l.quantity - l.discount)}</strong>
            </div>
          ))}
          {order.shipment && (
            <p>
              Mã vận đơn: <strong>{order.shipment.tracking_ref}</strong>
            </p>
          )}
          {order.status === "PendingPayment" && (
            <section className="payment-box">
              <h2>Hoàn tất thanh toán</h2>
              <p>
                Hạn giữ hàng: {date(order.expires_at)}. Chờ máy chủ xác nhận kết
                quả từ nhà cung cấp.
              </p>
              {health.data.demo && health.data.payment_provider === "mock" ? (
                <>
                  <p>Đây là thanh toán mô phỏng, không thu tiền thật.</p>
                  <div className="button-row">
                    <button
                      className="button secondary"
                      disabled={busy}
                      onClick={() =>
                        action(tick, "Đã xử lý tác vụ tạo phiên thanh toán.")
                      }
                    >
                      Chuẩn bị phiên thanh toán
                    </button>
                    <button
                      className="button"
                      disabled={busy || !payment?.provider_ref}
                      onClick={() =>
                        action(async () => {
                          await api(`/demo/orders/${order.id}/pay`, "POST");
                          await tick();
                        }, "Đã gửi và xử lý xác nhận thanh toán mô phỏng.")
                      }
                    >
                      Thanh toán mô phỏng
                    </button>
                  </div>
                </>
              ) : payment?.hosted_url ? (
                <a
                  className="button"
                  href={payment.hosted_url}
                  rel="noreferrer"
                >
                  Mở trang thanh toán
                </a>
              ) : (
                <p>
                  Đang tạo phiên thanh toán. Vui lòng chờ tác vụ nền hoặc tải
                  lại.
                </p>
              )}
            </section>
          )}
          {["PendingPayment", "Confirmed"].includes(order.status) && (
            <button
              className="text-button danger"
              disabled={busy}
              onClick={() =>
                action(
                  () => api(`/orders/${order.id}/cancel`, "POST"),
                  "Đã hủy đơn. Khoản hoàn được xử lý riêng nếu đã thu tiền.",
                )
              }
            >
              Hủy đơn trước đóng gói
            </button>
          )}
          {order.status === "Delivered" && (
            <details className="return-form">
              <summary>Yêu cầu đổi trả một phần đơn hàng</summary>
              <ActionForm
                label="Gửi yêu cầu đổi trả"
                submit={async (e) => {
                  const data = formData(e.currentTarget);
                  await api(`/orders/${order.id}/returns`, "POST", {
                    request_key: key(),
                    reason: data.reason,
                    remedy,
                    lines: [
                      {
                        order_line_id: data.order_line_id,
                        quantity: Number(data.quantity),
                        replacement_sku:
                          remedy === "exchange" ? data.replacement_sku : null,
                      },
                    ],
                  });
                  result.reload();
                }}
              >
                <Field label="Sản phẩm">
                  <select
                    required
                    name="order_line_id"
                    value={selected}
                    onChange={(e) => setSelected(e.target.value)}
                  >
                    <option value="">Chọn dòng sản phẩm</option>
                    {order.lines.map((l) => (
                      <option key={l.id} value={l.id}>
                        {l.snapshot.title} — {l.snapshot.size}/
                        {l.snapshot.colour}
                      </option>
                    ))}
                  </select>
                </Field>
                <Field label="Số lượng">
                  <input
                    name="quantity"
                    type="number"
                    required
                    min={1}
                    max={line?.quantity || 1}
                    defaultValue={1}
                  />
                </Field>
                <Field label="Phương án">
                  <select
                    value={remedy}
                    onChange={(e) => setRemedy(e.target.value)}
                  >
                    <option value="refund">Hoàn tiền sau kiểm hàng</option>
                    <option value="exchange">Đổi size/màu cùng giá</option>
                  </select>
                </Field>
                {remedy === "exchange" && (
                  <Field label="SKU muốn đổi">
                    <select name="replacement_sku" required>
                      <option value="">Chọn biến thể khác</option>
                      {p?.variants
                        .filter(
                          (v) =>
                            v.active &&
                            v.sku !== line?.sku &&
                            v.price === line?.unit_price,
                        )
                        .map((v) => (
                          <option key={v.sku} value={v.sku}>
                            {v.size} / {v.colour} — Còn {v.available}
                          </option>
                        ))}
                    </select>
                  </Field>
                )}
                <Field label="Lý do">
                  <textarea
                    name="reason"
                    required
                    minLength={5}
                    maxLength={1000}
                  />
                </Field>
                <p>
                  Số lượng còn đủ điều kiện và thời hạn 14 ngày sẽ được máy chủ
                  kiểm tra. Nhận hàng, kiểm hàng và hoàn tiền là các bước riêng.
                </p>
              </ActionForm>
            </details>
          )}
          {order.returns.length > 0 && (
            <section>
              <h2>Theo dõi đổi trả</h2>
              {order.returns.map((r) => (
                <div className="return-row" key={r.id}>
                  <div className="summary-row">
                    <strong>Yêu cầu #{r.id.slice(0, 8)}</strong>
                    <Badge value={r.status} />
                  </div>
                  <p>
                    {r.reason} ·{" "}
                    {r.remedy === "refund" ? "Hoàn tiền" : "Đổi hàng"}
                  </p>
                  {r.decision && <p>{r.decision}</p>}
                  {r.lines.map((l) => (
                    <p key={l.id}>
                      Đã nhận {l.received}/{l.quantity}, chấp nhận {l.accepted},
                      bán lại {l.saleable}
                      {l.exchange && (
                        <>
                          {" "}
                          · Hàng đổi <Badge value={l.exchange.status} />
                        </>
                      )}
                    </p>
                  ))}
                  {r.status === "AwaitingChoice" && (
                    <button
                      className="button secondary"
                      disabled={busy}
                      onClick={() =>
                        action(
                          () =>
                            api(`/returns/${r.id}/choice`, "POST", {
                              remedy: "refund",
                            }),
                          "Đã chọn hoàn tiền. Nhân viên tài chính sẽ tiếp nhận.",
                        )
                      }
                    >
                      Chọn hoàn tiền thay hàng đổi
                    </button>
                  )}
                </div>
              ))}
            </section>
          )}
          {order.status === "Delivered" && (
            <details>
              <summary>Viết đánh giá sản phẩm đã mua</summary>
              <ActionForm
                label="Gửi đánh giá chờ duyệt"
                submit={async (e) => {
                  const data = formData(e.currentTarget);
                  await api("/reviews", "POST", {
                    order_id: order.id,
                    product_id: data.product_id,
                    rating: Number(data.rating),
                    text: data.text,
                  });
                }}
              >
                <Field label="Sản phẩm">
                  <select name="product_id">
                    {[
                      ...new Map(
                        order.lines.map((l) => [
                          l.snapshot.product_id,
                          l.snapshot,
                        ]),
                      ).values(),
                    ].map((p) => (
                      <option key={p.product_id} value={p.product_id}>
                        {p.title}
                      </option>
                    ))}
                  </select>
                </Field>
                <Field label="Điểm đánh giá">
                  <select name="rating">
                    {[5, 4, 3, 2, 1].map((n) => (
                      <option key={n} value={n}>
                        {n}/5
                      </option>
                    ))}
                  </select>
                </Field>
                <Field label="Nhận xét">
                  <textarea
                    name="text"
                    required
                    minLength={5}
                    maxLength={2000}
                  />
                </Field>
              </ActionForm>
            </details>
          )}
        </section>
        <aside className="summary">
          <h2>Người nhận</h2>
          <p>
            <strong>{order.address.recipient}</strong>
            <br />
            {order.address.phone}
            <br />
            {order.address.line}, {order.address.city}
          </p>
          <div className="summary-row">
            <span>Tiền hàng</span>
            <span>{money(order.total - order.shipping)}</span>
          </div>
          <div className="summary-row">
            <span>Phí giao</span>
            <span>{money(order.shipping)}</span>
          </div>
          <div className="summary-row total">
            <strong>Tổng đơn</strong>
            <strong>{money(order.total)}</strong>
          </div>
          {order.refunds.map((r) => (
            <div key={r.id} className="refund-row">
              <span>Hoàn {money(r.amount)}</span>
              <Badge value={r.status} />
            </div>
          ))}
          <button className="text-button" onClick={result.reload}>
            Cập nhật trạng thái
          </button>
        </aside>
      </div>
    </main>
  );
}

export function AccountPage() {
  const { user } = useAuth(),
    addresses = useLoad<Address[]>("/addresses", []),
    notices = useLoad<
      { id: string; message: string; read: boolean; created_at: number }[]
    >("/notifications", []),
    [mfa, setMfa] = useState<{ secret: string; uri: string } | null>(null),
    [error, setError] = useState(""),
    [success, setSuccess] = useState(""),
    [editing, setEditing] = useState<Address | null>(null);
  return (
    <main className="page narrow">
      <h1>Tài khoản của bạn</h1>
      <Notice error={error} success={success} />
      <div className="account-layout">
        <section>
          <h2>Thông tin cá nhân</h2>
          <ActionForm
            submit={async (e) => {
              await api("/account", "PATCH", {
                name: formData(e.currentTarget).name,
              });
            }}
          >
            <Field label="Họ tên">
              <input
                name="name"
                defaultValue={user?.name}
                required
                minLength={2}
              />
            </Field>
            <p>{user?.email}</p>
          </ActionForm>
          <h2>Địa chỉ nhận hàng</h2>
          <Notice error={addresses.error} />
          {addresses.data.map((a) => (
            <div className="address-entry" key={a.id}>
              <strong>
                {a.recipient} · {a.phone}
              </strong>
              <p>
                {a.line}, {a.city}
              </p>
              <button className="text-button" onClick={() => setEditing(a)}>
                Sửa địa chỉ
              </button>
              <button
                className="text-button danger"
                onClick={async () => {
                  try {
                    await api(`/addresses/${a.id}`, "DELETE");
                    addresses.reload();
                  } catch (e) {
                    setError((e as Error).message);
                  }
                }}
              >
                Xóa
              </button>
            </div>
          ))}
          <details open={!!editing}>
            <summary>{editing ? "Sửa địa chỉ" : "Thêm địa chỉ mới"}</summary>
            <ActionForm
              key={editing?.id || "new"}
              label={editing ? "Cập nhật địa chỉ" : "Thêm địa chỉ"}
              submit={async (e) => {
                const data = formData(e.currentTarget);
                await api(
                  editing ? `/addresses/${editing.id}` : "/addresses",
                  editing ? "PUT" : "POST",
                  data,
                );
                setEditing(null);
                addresses.reload();
              }}
            >
              <Field label="Tên người nhận">
                <input
                  name="recipient"
                  defaultValue={editing?.recipient || ""}
                  required
                  minLength={2}
                  autoComplete="name"
                />
              </Field>
              <Field label="Số điện thoại">
                <input
                  name="phone"
                  type="tel"
                  defaultValue={editing?.phone || ""}
                  required
                  minLength={8}
                  autoComplete="tel"
                />
              </Field>
              <Field label="Địa chỉ">
                <input
                  name="line"
                  defaultValue={editing?.line || ""}
                  required
                  minLength={5}
                  autoComplete="street-address"
                />
              </Field>
              <Field label="Tỉnh / thành phố">
                <input
                  name="city"
                  defaultValue={editing?.city || ""}
                  required
                  minLength={2}
                  autoComplete="address-level1"
                />
              </Field>
            </ActionForm>
            {editing && (
              <button className="text-button" onClick={() => setEditing(null)}>
                Hủy sửa
              </button>
            )}
          </details>
          <h2>Xác thực hai bước</h2>
          <p>
            Nhân viên cần bật MFA khi triển khai thật. Lưu khóa vào ứng dụng xác
            thực trước khi xác nhận.
          </p>
          {!user?.mfa_enabled && !mfa && (
            <button
              className="button secondary"
              onClick={async () => {
                try {
                  setMfa(await api("/account/mfa/setup", "POST"));
                } catch (e) {
                  setError((e as Error).message);
                }
              }}
            >
              Thiết lập MFA
            </button>
          )}
          {mfa && (
            <>
              <p className="secret">
                Khóa thiết lập: <code>{mfa.secret}</code>
              </p>
              <ActionForm
                label="Xác nhận MFA"
                submit={async (e) => {
                  const code = formData(e.currentTarget).code;
                  await api(
                    `/account/mfa/confirm?code=${encodeURIComponent(code)}`,
                    "POST",
                  );
                  setMfa(null);
                  setSuccess("Đã bật xác thực hai bước.");
                }}
              >
                <Field label="Mã 6 chữ số">
                  <input
                    name="code"
                    required
                    pattern="[0-9]{6}"
                    inputMode="numeric"
                    maxLength={6}
                  />
                </Field>
              </ActionForm>
            </>
          )}
          {user?.mfa_enabled && (
            <p>
              <Check size={16} /> Xác thực hai bước đã bật.
            </p>
          )}
        </section>
        <section>
          <h2>Thông báo của bạn</h2>
          <Notice error={notices.error} />
          {notices.data.length ? (
            notices.data.map((n) => (
              <div
                className={`notice-entry ${n.read ? "read" : ""}`}
                key={n.id}
              >
                <p>{n.message}</p>
                <small>{date(n.created_at)}</small>
                {!n.read && (
                  <button
                    className="text-button"
                    onClick={async () => {
                      try {
                        await api(`/notifications/${n.id}/read`, "POST");
                        notices.reload();
                      } catch (e) {
                        setError((e as Error).message);
                      }
                    }}
                  >
                    Đánh dấu đã đọc
                  </button>
                )}
              </div>
            ))
          ) : (
            <p>Chưa có thông báo mới.</p>
          )}
        </section>
      </div>
    </main>
  );
}

export function HelpPage() {
  const { user } = useAuth(),
    policies = useLoad<
      { id: string; title: string; content: string; version: number }[]
    >("/policies", []),
    [answer, setAnswer] = useState<{
      answer: string;
      mode: string;
      sources: { id: string; title: string; version: number }[];
    } | null>(null);
  return (
    <main className="page narrow">
      <h1>Mua sắm cùng Atelier</h1>
      <p>Thông tin rõ ràng để bạn chọn đúng sản phẩm và theo dõi sau mua.</p>
      <div className="account-layout">
        <section>
          <h2>Chính sách cửa hàng</h2>
          <Notice error={policies.error} />
          {policies.data.map((p) => (
            <details open key={p.id}>
              <summary>{p.title}</summary>
              <p>{p.content}</p>
              <small>Phiên bản {p.version}</small>
            </details>
          ))}
        </section>
        <section className="advice">
          <h2>Hỏi Atelier</h2>
          <p>
            Câu trả lời dựa trên tài liệu cửa hàng đã duyệt. Trợ lý không thực
            hiện thay đổi đơn hàng hoặc tài chính.
          </p>
          {user ? (
            <ActionForm
              label="Gửi câu hỏi"
              submit={async (e) => {
                setAnswer(
                  await api("/ai/advice", "POST", {
                    question: formData(e.currentTarget).question,
                  }),
                );
              }}
            >
              <Field label="Câu hỏi của bạn">
                <textarea
                  name="question"
                  required
                  minLength={3}
                  maxLength={1000}
                  placeholder="Tôi được đổi size trong bao lâu?"
                />
              </Field>
            </ActionForm>
          ) : (
            <Link className="button" to="/login?next=/help">
              Đăng nhập để hỏi
            </Link>
          )}
          {answer && (
            <div className="advice-answer" role="status">
              <p>{answer.answer}</p>
              <h3>Nguồn thông tin</h3>
              {answer.sources.length ? (
                answer.sources.map((s) => (
                  <p key={s.id}>
                    {s.title} · v{s.version}
                  </p>
                ))
              ) : (
                <p>Chuyển chăm sóc khách hàng vì chưa có đủ bằng chứng.</p>
              )}
              <small>
                {answer.mode === "approved-document-extract"
                  ? "Trích nội dung được duyệt"
                  : "Tư vấn dựa trên tài liệu"}
              </small>
              <div className="button-row">
                <button
                  className="text-button"
                  onClick={() =>
                    api("/ai/feedback", "POST", {
                      feature: "advice",
                      helpful: true,
                    }).catch(() => {})
                  }
                >
                  Hữu ích
                </button>
                <button
                  className="text-button"
                  onClick={() =>
                    api("/ai/feedback", "POST", {
                      feature: "advice",
                      helpful: false,
                    }).catch(() => {})
                  }
                >
                  Chưa hữu ích
                </button>
              </div>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
