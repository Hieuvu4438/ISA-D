import { useState } from "react";
import { Link, NavLink, Outlet } from "react-router-dom";
import {
  BarChart3,
  Boxes,
  ClipboardList,
  CornerDownLeft,
  LayoutDashboard,
  Package,
  ShieldCheck,
  Wallet,
  ArrowUpRight,
  Download,
  RefreshCw,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { useAuth } from "./auth";
import { api, date, key, money } from "./api";
import {
  ActionForm,
  Badge,
  Empty,
  Field,
  Loading,
  Notice,
  Table,
  formData,
  useLoad,
} from "./ui";
import type {
  Inventory,
  Job,
  Order,
  Payment,
  Product,
  Refund,
  Report,
  ReturnRequest,
  User,
  Variant,
} from "./types";

type StaffLink = {
  path: string;
  label: string;
  roles: string[];
  icon: LucideIcon;
};
const links: StaffLink[] = [
  { path: "/staff", label: "Tổng quan", roles: [], icon: LayoutDashboard },
  {
    path: "/staff/catalogue",
    label: "Sản phẩm",
    roles: ["merchandiser"],
    icon: Package,
  },
  {
    path: "/staff/inventory",
    label: "Kho hàng",
    roles: ["warehouse", "manager"],
    icon: Boxes,
  },
  {
    path: "/staff/orders",
    label: "Đơn hàng",
    roles: ["warehouse", "service", "finance", "manager"],
    icon: ClipboardList,
  },
  {
    path: "/staff/returns",
    label: "Đổi trả",
    roles: ["warehouse", "service", "finance"],
    icon: CornerDownLeft,
  },
  {
    path: "/staff/finance",
    label: "Thanh toán & hoàn tiền",
    roles: ["finance"],
    icon: Wallet,
  },
  {
    path: "/staff/reports",
    label: "Báo cáo",
    roles: ["manager", "finance"],
    icon: BarChart3,
  },
  {
    path: "/staff/access",
    label: "Quyền & nhật ký",
    roles: ["admin", "manager"],
    icon: ShieldCheck,
  },
];
export function StaffLayout() {
  const { user } = useAuth();
  return (
    <div className="staff-shell">
      <aside className="staff-sidebar">
        <Link to="/" className="staff-brand">
          Atelier<span>Không gian vận hành</span>
        </Link>
        <nav aria-label="Điều hướng nhân viên">
          {links
            .filter(
              (l) =>
                !l.roles.length || l.roles.some((r) => user?.roles.includes(r)),
            )
            .map((l) => (
              <NavLink end={l.path === "/staff"} to={l.path} key={l.path}>
                <l.icon size={19} />
                {l.label}
              </NavLink>
            ))}
        </nav>
        <div className="staff-person">
          <strong>{user?.name}</strong>
          <span>{user?.roles.join(", ")}</span>
          <Link to="/account">
            Tài khoản & MFA <ArrowUpRight size={14} />
          </Link>
        </div>
      </aside>
      <main className="staff-main">
        <Outlet />
      </main>
    </div>
  );
}

export function Overview() {
  const { user } = useAuth(),
    r = useLoad<{
      orders: number;
      packing_queue: number;
      return_queue: number;
      exceptions: number;
      roles: string[];
    } | null>("/staff/overview", null),
    health = useLoad<{ demo: boolean }>("/health", { demo: false }),
    [error, setError] = useState(""),
    [success, setSuccess] = useState("");
  return (
    <>
      <div className="section-heading">
        <div>
          <h1>Công việc hôm nay</h1>
          <p>Chào {user?.name}. Các chức năng hiển thị theo vai trò của bạn.</p>
        </div>
        <button className="button secondary" onClick={r.reload}>
          <RefreshCw size={16} />
          Cập nhật
        </button>
      </div>
      <Notice error={error || r.error} success={success} />
      {r.loading ? (
        <Loading />
      ) : (
        r.data && (
          <>
            <div className="overview-totals">
              <div>
                <span>Tổng đơn hàng</span>
                <strong>{r.data.orders}</strong>
              </div>
              <div>
                <span>Chờ đóng gói / xuất kho</span>
                <strong>{r.data.packing_queue}</strong>
              </div>
              <div>
                <span>Đổi trả đang mở</span>
                <strong>{r.data.return_queue}</strong>
              </div>
              <div>
                <span>Sự kiện cần xử lý</span>
                <strong>{r.data.exceptions}</strong>
              </div>
            </div>
            <section className="work-guide">
              <h2>Luồng vận hành</h2>
              <ol>
                <li>
                  Khách xác nhận báo giá và đặt đơn. Hàng được giữ 15 phút chờ
                  thanh toán.
                </li>
                <li>
                  Tiền được xác thực trước khi kho đóng gói, kiểm SKU và xuất
                  hàng.
                </li>
                <li>
                  Sự kiện vận chuyển cập nhật trạng thái giao; giao thất bại
                  vĩnh viễn cần CSKH duyệt.
                </li>
                <li>
                  Hàng hoàn được kiểm tra trước khi kho nhập lại, xuất đổi hoặc
                  tài chính hoàn tiền.
                </li>
              </ol>
              <p>
                Trạng thái giao hàng, thanh toán và hoàn tiền được theo dõi
                riêng.
              </p>
            </section>
            {health.data.demo && (
              <div className="demo-note">
                <h2>Môi trường thử nghiệm</h2>
                <p>
                  Danh mục và tài khoản được tạo bằng dữ liệu giả lập. Nút sau
                  chạy hàng đợi tác vụ và sự kiện; không thu hoặc chuyển tiền
                  thật.
                </p>
                <button
                  className="button secondary"
                  onClick={async () => {
                    try {
                      await api("/demo/tick", "POST");
                      await api("/demo/tick", "POST");
                      setSuccess("Đã chạy hàng đợi tác vụ.");
                      r.reload();
                    } catch (e) {
                      setError((e as Error).message);
                    }
                  }}
                >
                  Chạy tác vụ mô phỏng
                </button>
              </div>
            )}
          </>
        )
      )}
    </>
  );
}

export function InventoryPage() {
  const { user } = useAuth(),
    r = useLoad<Inventory[]>("/staff/inventory", []),
    movements = useLoad<
      {
        id: string;
        sku: string;
        quantity: number;
        reference: string;
        reason: string;
        created_at: number;
      }[]
    >("/staff/inventory/movements", []),
    [q, setQ] = useState("");
  const items = r.data.filter((x) =>
    `${x.sku} ${x.title}`.toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <>
      <h1>Kho hàng theo SKU</h1>
      <p>Khả dụng = tồn bán được − đang giữ. Hàng hỏng được ghi riêng.</p>
      <Notice error={r.error} />
      <Field label="Tìm SKU hoặc sản phẩm">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="AT-01-M-1"
        />
      </Field>
      {r.loading ? (
        <Loading />
      ) : (
        <Table
          headers={[
            "SKU / Sản phẩm",
            "Size / Màu",
            "Tồn bán được",
            "Đang giữ",
            "Khả dụng",
            "Hàng hỏng",
          ]}
        >
          {items.map((x) => (
            <tr key={x.sku}>
              <td>
                <strong>{x.sku}</strong>
                <small>{x.title}</small>
              </td>
              <td>
                {x.size} / {x.colour}
              </td>
              <td>{x.on_hand}</td>
              <td>{x.reserved}</td>
              <td className={x.available === 0 ? "danger-text" : ""}>
                {x.available}
              </td>
              <td>{x.damaged}</td>
            </tr>
          ))}
        </Table>
      )}
      {user?.roles.includes("warehouse") && (
        <details>
          <summary>Nhập hàng / điều chỉnh có chứng từ</summary>
          <ActionForm
            className="inline-form"
            label="Ghi phiếu kho"
            submit={async (e) => {
              const data = formData(e.currentTarget);
              await api("/staff/inventory/movements", "POST", {
                ...data,
                quantity: Number(data.quantity),
                damaged: Number(data.damaged),
              });
              r.reload();
              movements.reload();
            }}
          >
            <Field label="SKU">
              <select name="sku" required>
                {r.data.map((x) => (
                  <option key={x.sku}>{x.sku}</option>
                ))}
              </select>
            </Field>
            <Field label="Thay đổi tồn bán được">
              <input name="quantity" type="number" required defaultValue={1} />
            </Field>
            <Field label="Số hàng hỏng nhận thêm">
              <input
                name="damaged"
                type="number"
                min={0}
                required
                defaultValue={0}
              />
            </Field>
            <Field label="Mã phiếu duy nhất">
              <input
                name="reference"
                required
                minLength={5}
                defaultValue={`RCV-${key().slice(0, 8)}`}
              />
            </Field>
            <Field label="Lý do">
              <input name="reason" required minLength={3} />
            </Field>
          </ActionForm>
        </details>
      )}
      <h2>Lịch sử biến động</h2>
      <Notice error={movements.error} />
      <Table headers={["Thời điểm", "SKU", "Thay đổi", "Tham chiếu", "Lý do"]}>
        {movements.data.slice(0, 40).map((m) => (
          <tr key={m.id}>
            <td>{date(m.created_at)}</td>
            <td>{m.sku}</td>
            <td>
              {m.quantity > 0 ? "+" : ""}
              {m.quantity}
            </td>
            <td>{m.reference}</td>
            <td>{m.reason}</td>
          </tr>
        ))}
      </Table>
    </>
  );
}

export function StaffOrders() {
  const { user } = useAuth(),
    r = useLoad<Order[]>("/staff/orders", []),
    health = useLoad<{ demo: boolean }>("/health", { demo: false }),
    [status, setStatus] = useState(""),
    [error, setError] = useState(""),
    [success, setSuccess] = useState("");
  async function perform(task: () => Promise<unknown>, message: string) {
    setError("");
    try {
      await task();
      setSuccess(message);
      r.reload();
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <>
      <div className="section-heading">
        <div>
          <h1>Đơn hàng & giao nhận</h1>
          <p>Chỉ đơn đã xác thực thanh toán mới được đóng gói.</p>
        </div>
        <button className="button secondary" onClick={r.reload}>
          Cập nhật
        </button>
      </div>
      <Notice error={error || r.error} success={success} />
      <Field label="Trạng thái đơn">
        <select value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">Tất cả</option>
          {[
            "PendingPayment",
            "Confirmed",
            "Packing",
            "Shipped",
            "Delivered",
            "Cancelled",
            "Expired",
            "DeliveryFailed",
          ].map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </Field>
      {r.loading ? (
        <Loading />
      ) : r.data.length === 0 ? (
        <Empty title="Chưa có đơn hàng." />
      ) : (
        r.data
          .filter((o) => !status || o.status === status)
          .map((o) => (
            <details key={o.id} className="order-operation">
              <summary>
                <span>
                  #{o.id.slice(0, 8).toUpperCase()} · {o.address.recipient} ·{" "}
                  {money(o.total)}
                </span>
                <Badge value={o.status} />
              </summary>
              <div className="operation-body">
                <p>
                  {date(o.created_at)} · {o.address.phone} · {o.address.line},{" "}
                  {o.address.city}
                </p>
                <p>
                  Thanh toán:{" "}
                  {o.payments.map((p) => (
                    <Badge key={p.id} value={p.status} />
                  ))}{" "}
                  {o.shipment && ` · Vận đơn ${o.shipment.tracking_ref}`}
                </p>
                <Table
                  headers={["SKU", "Sản phẩm", "Size/màu", "Số lượng cần lấy"]}
                >
                  {o.lines.map((l) => (
                    <tr key={l.id}>
                      <td>{l.sku}</td>
                      <td>{l.snapshot.title}</td>
                      <td>
                        {l.snapshot.size}/{l.snapshot.colour}
                      </td>
                      <td>{l.quantity}</td>
                    </tr>
                  ))}
                </Table>
                {user?.roles.includes("warehouse") &&
                  o.status === "Confirmed" && (
                    <button
                      className="button"
                      onClick={() =>
                        perform(
                          () =>
                            api(`/staff/orders/${o.id}/transition`, "POST", {
                              action: "pack",
                              version: o.version,
                            }),
                          "Đã chuyển sang đóng gói.",
                        )
                      }
                    >
                      Bắt đầu đóng gói
                    </button>
                  )}
                {user?.roles.includes("warehouse") &&
                  o.status === "Packing" && (
                    <ActionForm
                      label={
                        o.shipment
                          ? "Kiểm đủ SKU & xuất kho"
                          : "Kiểm hàng & tạo vận đơn"
                      }
                      submit={async (e) => {
                        const values = formData(e.currentTarget),
                          scans = Object.fromEntries(
                            o.lines.map((l) => [l.sku, Number(values[l.sku])]),
                          );
                        const result = await api<{
                          pending_registration?: boolean;
                          message?: string;
                        }>(`/staff/orders/${o.id}/transition`, "POST", {
                          action: "dispatch",
                          version: o.version,
                          scans,
                        });
                        if (result.pending_registration && health.data.demo)
                          await api("/demo/tick", "POST");
                        setSuccess(result.message || "Đã xuất kho.");
                        r.reload();
                      }}
                    >
                      <p>
                        Nhập số lượng thực kiểm của từng SKU. Máy chủ đối chiếu
                        trước khi xuất kho.
                      </p>
                      <div className="inline-form">
                        {o.lines.map((l) => (
                          <Field
                            key={l.id}
                            label={`${l.sku} (cần ${l.quantity})`}
                          >
                            <input
                              name={l.sku}
                              type="number"
                              min={0}
                              required
                              defaultValue={0}
                            />
                          </Field>
                        ))}
                      </div>
                    </ActionForm>
                  )}
                {health.data.demo &&
                  user?.roles.includes("warehouse") &&
                  o.shipment &&
                  o.status === "Shipped" && (
                    <ActionForm
                      label="Gửi sự kiện vận chuyển mô phỏng"
                      submit={async (e) => {
                        const data = formData(e.currentTarget);
                        await api("/demo/carrier", "POST", {
                          event_id: `demo-${key()}`,
                          tracking_ref: o.shipment!.tracking_ref,
                          status: data.status,
                          occurred_at: Math.floor(Date.now() / 1000),
                        });
                        await api("/demo/tick", "POST");
                        r.reload();
                      }}
                    >
                      <Field label="Kết quả hãng vận chuyển">
                        <select name="status">
                          <option value="Delivered">Đã giao</option>
                          <option value="DeliveryFailed">Giao thất bại</option>
                          <option value="ReturnedToSender">
                            Đã trả người gửi
                          </option>
                        </select>
                      </Field>
                    </ActionForm>
                  )}
                {user?.roles.includes("service") &&
                  ["PendingPayment", "Confirmed"].includes(o.status) && (
                    <button
                      className="button secondary"
                      onClick={() =>
                        perform(
                          () => api(`/orders/${o.id}/cancel`, "POST"),
                          "Đã hủy đơn trước đóng gói.",
                        )
                      }
                    >
                      Hủy theo yêu cầu khách
                    </button>
                  )}
                {user?.roles.includes("service") && o.status === "Shipped" && (
                  <ActionForm
                    label="Đóng giao thất bại vĩnh viễn"
                    submit={async (e) => {
                      await api(`/staff/orders/${o.id}/transition`, "POST", {
                        action: "close_failure",
                        version: o.version,
                        evidence: formData(e.currentTarget).evidence,
                      });
                      r.reload();
                    }}
                  >
                    <Field label="Bằng chứng và lý do (cần sự kiện hãng vận chuyển đã xác thực)">
                      <textarea name="evidence" required minLength={10} />
                    </Field>
                  </ActionForm>
                )}
                {user?.roles.includes("warehouse") &&
                  o.status === "DeliveryFailed" && (
                    <ActionForm
                      label="Nhận hoàn từ vận chuyển"
                      submit={async (e) => {
                        const data = formData(e.currentTarget),
                          quantities = Object.fromEntries(
                            o.lines.map((l) => [
                              l.sku,
                              Number(data[`saleable-${l.id}`]),
                            ]),
                          ),
                          damaged = Object.fromEntries(
                            o.lines.map((l) => [
                              l.sku,
                              Number(data[`damaged-${l.id}`]),
                            ]),
                          );
                        await api(`/staff/shipments/${o.id}/receipt`, "POST", {
                          receipt_ref: data.receipt_ref,
                          quantities,
                          damaged,
                        });
                        r.reload();
                      }}
                    >
                      <p>
                        Cần sự kiện trả về người gửi. Chỉ số lượng bán lại được
                        mới tăng tồn bán được.
                      </p>
                      <Field label="Mã nhận hoàn">
                        <input
                          name="receipt_ref"
                          required
                          minLength={5}
                          defaultValue={`CR-${key().slice(0, 8)}`}
                        />
                      </Field>
                      {o.lines.map((l) => (
                        <div className="inline-form" key={l.id}>
                          <Field label={`${l.sku} — bán lại được`}>
                            <input
                              name={`saleable-${l.id}`}
                              type="number"
                              min={0}
                              max={l.quantity}
                              defaultValue={0}
                            />
                          </Field>
                          <Field label={`${l.sku} — hỏng`}>
                            <input
                              name={`damaged-${l.id}`}
                              type="number"
                              min={0}
                              max={l.quantity}
                              defaultValue={0}
                            />
                          </Field>
                        </div>
                      ))}
                    </ActionForm>
                  )}
              </div>
            </details>
          ))
      )}
    </>
  );
}

export function StaffReturns() {
  const { user } = useAuth(),
    r = useLoad<ReturnRequest[]>("/staff/returns", []),
    reviews = useLoad<
      { id: string; rating: number; text: string; published: boolean }[]
    >(user?.roles.includes("service") ? "/staff/reviews" : "/categories", []),
    [error, setError] = useState("");
  return (
    <>
      <h1>Đổi trả & kiểm hàng</h1>
      <p>
        Yêu cầu, nhận hàng thực tế, hàng bán lại và phương án tài chính được ghi
        riêng.
      </p>
      <Notice error={error || r.error} />
      <button className="button secondary" onClick={r.reload}>
        Cập nhật
      </button>
      {r.loading ? (
        <Loading />
      ) : !r.data.length ? (
        <Empty title="Chưa có yêu cầu đổi trả." />
      ) : (
        r.data.map((request) => (
          <details key={request.id} className="order-operation" open>
            <summary>
              <span>
                Yêu cầu #{request.id.slice(0, 8)} · Đơn #
                {request.order_id.slice(0, 8)}
              </span>
              <Badge value={request.status} />
            </summary>
            <div className="operation-body">
              <p>
                {request.reason} ·{" "}
                {request.remedy === "refund" ? "Hoàn tiền" : "Đổi hàng"}
              </p>
              {request.decision && <p>{request.decision}</p>}
              <Table
                headers={[
                  "Dòng đơn",
                  "Yêu cầu",
                  "Đã nhận",
                  "Chấp nhận",
                  "Bán lại",
                  "SKU đổi",
                ]}
              >
                {request.lines.map((l) => (
                  <tr key={l.id}>
                    <td>{l.order_line_id.slice(0, 10)}</td>
                    <td>{l.quantity}</td>
                    <td>{l.received}</td>
                    <td>{l.accepted}</td>
                    <td>{l.saleable}</td>
                    <td>{l.replacement_sku || "—"}</td>
                  </tr>
                ))}
              </Table>
              {user?.roles.includes("service") &&
                request.status === "Requested" && (
                  <ActionForm
                    label="Ghi quyết định"
                    submit={async (e) => {
                      const data = formData(e.currentTarget);
                      await api(
                        `/staff/returns/${request.id}/decision`,
                        "POST",
                        {
                          approved: data.approved === "true",
                          reason: data.reason,
                        },
                      );
                      r.reload();
                    }}
                  >
                    <Field label="Quyết định">
                      <select name="approved">
                        <option value="true">Duyệt nhận hàng</option>
                        <option value="false">Từ chối có lý do</option>
                      </select>
                    </Field>
                    <Field label="Lý do">
                      <input name="reason" required minLength={3} />
                    </Field>
                  </ActionForm>
                )}
              {user?.roles.includes("warehouse") &&
                ["Approved", "Received"].includes(request.status) &&
                request.lines
                  .filter((l) => l.received < l.quantity)
                  .map((l) => (
                    <ActionForm
                      key={l.id}
                      label="Ghi nhận kiểm hàng"
                      submit={async (e) => {
                        const data = formData(e.currentTarget);
                        await api(
                          `/staff/returns/${request.id}/inspect`,
                          "POST",
                          {
                            return_line_id: l.id,
                            receipt_ref: data.receipt_ref,
                            received: Number(data.received),
                            accepted: Number(data.accepted),
                            saleable: Number(data.saleable),
                          },
                        );
                        r.reload();
                      }}
                    >
                      <h3>Kiểm dòng #{l.order_line_id.slice(0, 8)}</h3>
                      <div className="inline-form">
                        <Field label="Mã biên nhận">
                          <input
                            name="receipt_ref"
                            required
                            minLength={5}
                            defaultValue={`INS-${key().slice(0, 8)}`}
                          />
                        </Field>
                        <Field label="Số nhận lần này">
                          <input
                            name="received"
                            type="number"
                            min={1}
                            max={l.quantity - l.received}
                            required
                            defaultValue={l.quantity - l.received}
                          />
                        </Field>
                        <Field label="Chấp nhận đổi/hoàn">
                          <input
                            name="accepted"
                            type="number"
                            min={0}
                            max={l.quantity - l.received}
                            required
                            defaultValue={l.quantity - l.received}
                          />
                        </Field>
                        <Field label="Có thể bán lại">
                          <input
                            name="saleable"
                            type="number"
                            min={0}
                            max={l.quantity - l.received}
                            required
                            defaultValue={l.quantity - l.received}
                          />
                        </Field>
                      </div>
                    </ActionForm>
                  ))}
              {user?.roles.includes("finance") &&
                request.status === "Inspected" &&
                request.remedy === "refund" && (
                  <ActionForm
                    label="Cam kết và yêu cầu hoàn tiền"
                    submit={async () => {
                      await api("/staff/refunds", "POST", {
                        return_id: request.id,
                        request_key: key(),
                      });
                      r.reload();
                    }}
                  >
                    <p>
                      Hoàn đúng giá trị gốc của đơn vị hàng được chấp nhận;
                      không gồm phí giao sau khi đã giao.
                    </p>
                  </ActionForm>
                )}
              {user?.roles.includes("warehouse") &&
                request.lines
                  .filter((l) => l.exchange?.status === "Allocated")
                  .map((l) => (
                    <ActionForm
                      key={l.id}
                      label={
                        l.exchange?.tracking_ref
                          ? "Xuất hàng đổi"
                          : "Tạo vận đơn hàng đổi"
                      }
                      submit={async (e) => {
                        const data = formData(e.currentTarget);
                        const response = await api<{
                          pending_registration?: boolean;
                        }>(
                          `/staff/exchanges/${l.exchange!.id}/dispatch`,
                          "POST",
                          {
                            scans: { [l.exchange!.sku]: Number(data.quantity) },
                          },
                        );
                        if (response.pending_registration) {
                          const h = await api<{ demo: boolean }>("/health");
                          if (h.demo) await api("/demo/tick", "POST");
                        }
                        r.reload();
                      }}
                    >
                      <Field
                        label={`Thực kiểm ${l.exchange!.sku} — cần ${l.exchange!.quantity}`}
                      >
                        <input
                          name="quantity"
                          required
                          type="number"
                          min={0}
                          defaultValue={0}
                        />
                      </Field>
                    </ActionForm>
                  ))}
            </div>
          </details>
        ))
      )}
      {user?.roles.includes("service") && (
        <section>
          <h2>Đánh giá chờ duyệt</h2>
          {reviews.data
            .filter((x) => x.text)
            .map((x) => (
              <div className="review-operation" key={x.id}>
                <p>
                  {x.rating}/5 · {x.text}
                </p>
                <button
                  className="button secondary"
                  onClick={async () => {
                    try {
                      await api(
                        `/staff/reviews/${x.id}/moderate?published=${!x.published}`,
                        "POST",
                      );
                      reviews.reload();
                    } catch (e) {
                      setError((e as Error).message);
                    }
                  }}
                >
                  {x.published ? "Ẩn đánh giá" : "Duyệt đánh giá"}
                </button>
              </div>
            ))}
          <h2>Tạo phiên bản chính sách</h2>
          <ActionForm
            label="Lưu chính sách"
            submit={async (e) => {
              const data = formData(e.currentTarget);
              await api("/staff/policies", "POST", {
                title: data.title,
                content: data.content,
                version: Number(data.version),
                approved: data.approved === "on",
              });
            }}
          >
            <Field label="Tên">
              <input name="title" required minLength={3} />
            </Field>
            <Field label="Nội dung">
              <textarea name="content" required minLength={20} />
            </Field>
            <Field label="Phiên bản">
              <input name="version" type="number" min={1} defaultValue={1} />
            </Field>
            <label className="check-label">
              <input name="approved" type="checkbox" />
              Duyệt dùng làm tài liệu trợ lý
            </label>
          </ActionForm>
        </section>
      )}
    </>
  );
}

export function FinancePage() {
  const r = useLoad<{
      payments: Payment[];
      refunds: Refund[];
      inbox: Job[];
      outbox: Job[];
    }>("/staff/finance", { payments: [], refunds: [], inbox: [], outbox: [] }),
    [error, setError] = useState(""),
    [success, setSuccess] = useState("");
  async function execute(task: () => Promise<unknown>) {
    setError("");
    try {
      await task();
      setSuccess("Đã đưa tác vụ vào hàng đợi.");
      r.reload();
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <>
      <div className="section-heading">
        <div>
          <h1>Thanh toán & đối soát</h1>
          <p>
            Timeout là kết quả chưa rõ. Thử lại cùng khóa thao tác, không tạo
            khoản thu/hoàn mới.
          </p>
        </div>
        <button className="button secondary" onClick={r.reload}>
          Cập nhật
        </button>
      </div>
      <Notice error={error || r.error} success={success} />
      {r.loading ? (
        <Loading />
      ) : (
        <>
          <h2>Thanh toán</h2>
          <Table
            headers={[
              "Đơn",
              "Tham chiếu nhà cung cấp",
              "Số tiền",
              "Trạng thái",
              "Đối soát",
            ]}
          >
            {r.data.payments.map((p) => (
              <tr key={p.id}>
                <td>#{p.order_id.slice(0, 8)}</td>
                <td>{p.provider_ref || "Chưa có"}</td>
                <td>{money(p.amount)}</td>
                <td>
                  <Badge value={p.status} />
                </td>
                <td>
                  <button
                    className="text-button"
                    onClick={() =>
                      execute(() =>
                        api(`/staff/payments/${p.id}/reconcile`, "POST"),
                      )
                    }
                  >
                    Truy vấn nhà cung cấp
                  </button>
                </td>
              </tr>
            ))}
          </Table>
          <h2>Cam kết hoàn tiền</h2>
          <Table
            headers={["Khoản hoàn", "Số tiền", "Trạng thái", "Khóa thao tác"]}
          >
            {r.data.refunds.map((x) => (
              <tr key={x.id}>
                <td>{x.id.slice(0, 8)}</td>
                <td>{money(x.amount)}</td>
                <td>
                  <Badge value={x.status} />
                </td>
                <td>{x.operation_key}</td>
              </tr>
            ))}
          </Table>
          {(["inbox", "outbox"] as const).map((kind) => (
            <section key={kind}>
              <h2>{kind === "inbox" ? "Sự kiện nhận vào" : "Tác vụ gửi đi"}</h2>
              <Table
                headers={[
                  "Loại / mã",
                  "Trạng thái",
                  "Số lần thử",
                  "Lỗi gần nhất",
                  "Thao tác",
                ]}
              >
                {r.data[kind].map((x) => (
                  <tr key={x.id}>
                    <td>
                      {x.kind || x.provider}
                      <small>{x.event_id || x.operation_key}</small>
                    </td>
                    <td>
                      <Badge value={x.status} />
                    </td>
                    <td>{x.attempts}</td>
                    <td>{x.error || "—"}</td>
                    <td>
                      {["Exception", "Retry"].includes(x.status) && (
                        <button
                          className="text-button"
                          onClick={() =>
                            execute(() =>
                              api(`/staff/jobs/${kind}/${x.id}/retry`, "POST"),
                            )
                          }
                        >
                          Thử lại cùng tác vụ
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </Table>
            </section>
          ))}
        </>
      )}
    </>
  );
}

export function ReportsPage() {
  const [start, setStart] = useState(""),
    [end, setEnd] = useState(""),
    [range, setRange] = useState(""),
    r = useLoad<Report | null>(`/staff/reports${range}`, null);
  function download() {
    if (!r.data) return;
    const rows = [
      ["date", "order_value_vnd", "captured_vnd", "refunded_vnd"],
      ...r.data.daily.map((x) => [
        x.date,
        x.order_value,
        x.captured,
        x.refunded,
      ]),
    ];
    const blob = new Blob(
      ["\ufeff" + rows.map((x) => x.join(",")).join("\n")],
      { type: "text/csv;charset=utf-8" },
    );
    const url = URL.createObjectURL(blob),
      anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "atelier-daily-report.csv";
    anchor.click();
    URL.revokeObjectURL(url);
  }
  return (
    <>
      <h1>Báo cáo vận hành</h1>
      <p>Ngày báo cáo theo Asia/Bangkok. Dữ liệu lấy từ giao dịch đã lưu.</p>
      <form
        className="report-filter"
        onSubmit={(e) => {
          e.preventDefault();
          setRange(`?${new URLSearchParams({ start, end })}`);
        }}
      >
        <Field label="Từ ngày">
          <input
            type="date"
            value={start}
            onChange={(e) => setStart(e.target.value)}
          />
        </Field>
        <Field label="Đến ngày">
          <input
            type="date"
            value={end}
            onChange={(e) => setEnd(e.target.value)}
          />
        </Field>
        <button className="button">Xem báo cáo</button>
        <button
          type="button"
          className="button secondary"
          disabled={!r.data}
          onClick={download}
        >
          <Download size={16} />
          Xuất CSV
        </button>
      </form>
      <Notice error={r.error} />
      {r.loading ? (
        <Loading />
      ) : (
        r.data && (
          <>
            <div className="report-measures">
              <div>
                <span>Giá trị đơn đã đặt</span>
                <strong>{money(r.data.order_value)}</strong>
              </div>
              <div>
                <span>Tiền thu xác thực</span>
                <strong>{money(r.data.captured)}</strong>
              </div>
              <div>
                <span>Tiền hoàn thành công</span>
                <strong>{money(r.data.refunded)}</strong>
              </div>
              <div>
                <span>Dòng tiền ròng</span>
                <strong>{money(r.data.net_cash)}</strong>
              </div>
            </div>
            <p className="report-definition">{r.data.definition}</p>
            <h2>Theo ngày phát sinh</h2>
            <Table headers={["Ngày", "Giá trị đơn", "Thu tiền", "Hoàn tiền"]}>
              {r.data.daily.length ? (
                r.data.daily.map((x) => (
                  <tr key={x.date}>
                    <td>{x.date}</td>
                    <td>{money(x.order_value)}</td>
                    <td>{money(x.captured)}</td>
                    <td>{money(x.refunded)}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={4}>Chưa có giao dịch trong khoảng đã chọn.</td>
                </tr>
              )}
            </Table>
            <h2>Số lượng SKU đã xuất kho</h2>
            <Table headers={["SKU", "Đơn vị đã xuất"]}>
              {Object.entries(r.data.sku_units_dispatched).map(([sku, n]) => (
                <tr key={sku}>
                  <td>{sku}</td>
                  <td>{n}</td>
                </tr>
              ))}
            </Table>
          </>
        )
      )}
    </>
  );
}

export function AccessPage() {
  const { user } = useAuth(),
    admin = user?.roles.includes("admin"),
    users = useLoad<User[]>(admin ? "/staff/users" : "/categories", []),
    events = useLoad<
      {
        id: string;
        created_at: number;
        actor_id: string | null;
        action: string;
        reference: string;
      }[]
    >("/staff/audit", []),
    [error, setError] = useState("");
  const allRoles = [
    "customer",
    "merchandiser",
    "warehouse",
    "service",
    "finance",
    "manager",
    "admin",
  ];
  return (
    <>
      <h1>Quyền truy cập & nhật ký</h1>
      <p>
        Quản trị viên cấp vai trò; mỗi vai trò chỉ có quyền nghiệp vụ được giao.
      </p>
      <Notice error={error || events.error} />
      {admin && (
        <>
          <Table headers={["Người dùng", "Vai trò", "Trạng thái", "Thao tác"]}>
            {users.data.map((x) => (
              <tr key={x.id}>
                <td>
                  <strong>{x.name}</strong>
                  <small>{x.email}</small>
                </td>
                <td>{x.roles.join(", ")}</td>
                <td>{x.active ? "Hoạt động" : "Đã khóa"}</td>
                <td>
                  <details>
                    <summary>Sửa quyền</summary>
                    <ActionForm
                      label="Lưu & thu hồi phiên cũ"
                      submit={async (e) => {
                        const f = new FormData(e.currentTarget);
                        await api(`/staff/users/${x.id}`, "PATCH", {
                          active: f.get("active") === "on",
                          roles: f.getAll("roles"),
                        });
                        users.reload();
                      }}
                    >
                      <label className="check-label">
                        <input
                          type="checkbox"
                          name="active"
                          defaultChecked={x.active}
                        />
                        Hoạt động
                      </label>
                      {allRoles.map((role) => (
                        <label className="check-label" key={role}>
                          <input
                            type="checkbox"
                            name="roles"
                            value={role}
                            defaultChecked={x.roles.includes(role)}
                          />
                          {role}
                        </label>
                      ))}
                    </ActionForm>
                  </details>
                </td>
              </tr>
            ))}
          </Table>
          <details>
            <summary>Tạo tài khoản nhân viên</summary>
            <ActionForm
              label="Cấp tài khoản"
              submit={async (e) => {
                const data = formData(e.currentTarget);
                await api("/staff/users", "POST", {
                  name: data.name,
                  email: data.email,
                  password: data.password,
                  roles: [data.role],
                });
                users.reload();
              }}
            >
              <div className="inline-form">
                <Field label="Họ tên">
                  <input name="name" required minLength={2} />
                </Field>
                <Field label="Email">
                  <input name="email" type="email" required />
                </Field>
                <Field label="Mật khẩu ban đầu">
                  <input
                    name="password"
                    type="password"
                    autoComplete="new-password"
                    required
                    minLength={10}
                  />
                </Field>
                <Field label="Vai trò">
                  <select name="role">
                    {allRoles
                      .filter((x) => x !== "customer")
                      .map((role) => (
                        <option key={role}>{role}</option>
                      ))}
                  </select>
                </Field>
              </div>
            </ActionForm>
          </details>
        </>
      )}
      <h2>Nhật ký nghiệp vụ</h2>
      <Table
        headers={["Thời điểm", "Người thực hiện", "Hành động", "Tham chiếu"]}
      >
        {events.data.map((x) => (
          <tr key={x.id}>
            <td>{date(x.created_at)}</td>
            <td>
              {x.actor_id?.slice(0, 8) || "Sự kiện đã xác thực / hệ thống"}
            </td>
            <td>{x.action}</td>
            <td>{x.reference}</td>
          </tr>
        ))}
      </Table>
    </>
  );
}

const blankVariant = (): Variant => ({
  sku: "",
  product_id: "",
  size: "M",
  colour: "Ngà",
  price: 399000,
  active: true,
  available: 0,
});
export function CataloguePage() {
  const r = useLoad<Product[]>("/staff/products", []),
    categories = useLoad<{ id: string; name: string }[]>("/categories", []),
    charts = useLoad<{ id: string; name: string; version: number }[]>(
      "/staff/size-charts",
      [],
    ),
    [editing, setEditing] = useState<Product | null>(null),
    [open, setOpen] = useState(false),
    [variants, setVariants] = useState<Variant[]>([blankVariant()]);
  function edit(p: Product | null) {
    setEditing(p);
    setVariants(p ? p.variants.map((v) => ({ ...v })) : [blankVariant()]);
    setOpen(true);
  }
  function update(
    i: number,
    field: keyof Variant,
    value: string | number | boolean,
  ) {
    setVariants((v) =>
      v.map((row, j) => (i === j ? { ...row, [field]: value } : row)),
    );
  }
  return (
    <>
      <div className="section-heading">
        <div>
          <h1>Sản phẩm & biến thể</h1>
          <p>
            Giữ nguyên định danh SKU. Chỉnh giá không làm thay đổi đơn đã mua.
          </p>
        </div>
        <button className="button" onClick={() => edit(null)}>
          Thêm sản phẩm
        </button>
      </div>
      <Notice error={r.error} />
      {r.loading ? (
        <Loading />
      ) : (
        <Table
          headers={["Thiết kế", "Danh mục", "Biến thể", "Xuất bản", "Thao tác"]}
        >
          {r.data.map((p) => (
            <tr key={p.id}>
              <td>
                <div className="catalogue-name">
                  <img src={p.images[0] || "/assets/shirt.jpg"} alt="" />
                  <strong>{p.title}</strong>
                </div>
              </td>
              <td>{p.category}</td>
              <td>{p.variants.length} SKU</td>
              <td>{p.published ? "Đang bán" : "Bản nháp"}</td>
              <td>
                <button className="text-button" onClick={() => edit(p)}>
                  Chỉnh sửa
                </button>
              </td>
            </tr>
          ))}
        </Table>
      )}
      {open && (
        <section className="catalogue-editor">
          <div className="section-heading">
            <h2>{editing ? "Chỉnh sửa thiết kế" : "Thiết kế mới"}</h2>
            <button className="text-button" onClick={() => setOpen(false)}>
              Đóng trình sửa
            </button>
          </div>
          <ActionForm
            key={editing?.id || "new"}
            label="Lưu thiết kế & SKU"
            submit={async (e) => {
              const data = formData(e.currentTarget);
              await api(
                editing ? `/staff/products/${editing.id}` : "/staff/products",
                editing ? "PUT" : "POST",
                {
                  slug: data.slug,
                  title: data.title,
                  description: data.description,
                  material: data.material,
                  care: data.care,
                  category_id: data.category_id,
                  size_chart_id: data.size_chart_id || null,
                  images: data.image ? [data.image] : [],
                  published: data.published === "on",
                  variants: variants.map(
                    ({ sku, size, colour, price, active }) => ({
                      sku,
                      size,
                      colour,
                      price: Number(price),
                      active,
                    }),
                  ),
                },
              );
              r.reload();
              setOpen(false);
            }}
          >
            <div className="inline-form">
              <Field label="Tên sản phẩm">
                <input
                  name="title"
                  required
                  minLength={3}
                  defaultValue={editing?.title}
                />
              </Field>
              <Field label="Đường dẫn (slug)">
                <input
                  name="slug"
                  required
                  pattern="[a-z0-9-]+"
                  minLength={3}
                  defaultValue={editing?.slug}
                />
              </Field>
              <Field label="Danh mục">
                <select name="category_id" defaultValue={editing?.category_id}>
                  {categories.data.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="Chất liệu">
                <input
                  name="material"
                  required
                  minLength={2}
                  defaultValue={editing?.material}
                />
              </Field>
              <Field label="Đường dẫn ảnh nội bộ hoặc HTTPS">
                <input
                  name="image"
                  defaultValue={editing?.images[0] || "/assets/shirt.jpg"}
                />
              </Field>
              <Field label="Bảng cỡ">
                <select
                  name="size_chart_id"
                  defaultValue={editing?.size_chart_id || ""}
                >
                  <option value="">Không áp dụng</option>
                  {charts.data.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name} v{c.version}
                    </option>
                  ))}
                </select>
              </Field>
            </div>
            <Field label="Mô tả">
              <textarea
                name="description"
                required
                minLength={10}
                defaultValue={editing?.description}
              />
            </Field>
            <Field label="Hướng dẫn chăm sóc">
              <textarea
                name="care"
                required
                minLength={2}
                defaultValue={editing?.care}
              />
            </Field>
            <label className="check-label">
              <input
                name="published"
                type="checkbox"
                defaultChecked={editing?.published}
              />
              Xuất bản (cần ảnh và SKU hợp lệ)
            </label>
            <h3>Danh sách biến thể</h3>
            {variants.map((v, i) => (
              <div className="variant-editor" key={i}>
                <Field label="SKU">
                  <input
                    value={v.sku}
                    readOnly={!!editing?.variants.some((x) => x.sku === v.sku)}
                    required
                    minLength={3}
                    onChange={(e) => update(i, "sku", e.target.value)}
                  />
                </Field>
                <Field label="Cỡ">
                  <input
                    value={v.size}
                    required
                    onChange={(e) => update(i, "size", e.target.value)}
                  />
                </Field>
                <Field label="Màu">
                  <input
                    value={v.colour}
                    required
                    onChange={(e) => update(i, "colour", e.target.value)}
                  />
                </Field>
                <Field label="Giá VND">
                  <input
                    value={v.price}
                    type="number"
                    min={0}
                    required
                    onChange={(e) => update(i, "price", Number(e.target.value))}
                  />
                </Field>
                <label className="check-label">
                  <input
                    type="checkbox"
                    checked={v.active}
                    onChange={(e) => update(i, "active", e.target.checked)}
                  />
                  Đang bán
                </label>
              </div>
            ))}
            <button
              type="button"
              className="button secondary"
              onClick={() => setVariants((v) => [...v, blankVariant()])}
            >
              Thêm biến thể
            </button>
          </ActionForm>
        </section>
      )}
      <details>
        <summary>Thêm danh mục</summary>
        <ActionForm
          label="Lưu danh mục"
          submit={async (e) => {
            await api("/staff/categories", "POST", {
              name: formData(e.currentTarget).name,
            });
            categories.reload();
          }}
        >
          <Field label="Tên danh mục">
            <input name="name" required minLength={2} />
          </Field>
        </ActionForm>
      </details>
      <details>
        <summary>Tạo bảng cỡ phiên bản mới</summary>
        <ActionForm
          label="Lưu bảng cỡ"
          submit={async (e) => {
            const data = formData(e.currentTarget);
            await api("/staff/size-charts", "POST", {
              name: data.name,
              version: Number(data.version),
              measurements: [
                { size: "S", chest_cm: data.s_chest, waist_cm: data.s_waist },
                { size: "M", chest_cm: data.m_chest, waist_cm: data.m_waist },
                { size: "L", chest_cm: data.l_chest, waist_cm: data.l_waist },
              ],
            });
            charts.reload();
          }}
        >
          <Field label="Tên bảng">
            <input name="name" required minLength={2} />
          </Field>
          <Field label="Phiên bản">
            <input
              name="version"
              type="number"
              min={1}
              required
              defaultValue={1}
            />
          </Field>
          {["s", "m", "l"].map((size) => (
            <div className="inline-form" key={size}>
              <Field label={`${size.toUpperCase()} — Ngực (cm)`}>
                <input name={`${size}_chest`} required />
              </Field>
              <Field label={`${size.toUpperCase()} — Eo (cm)`}>
                <input name={`${size}_waist`} required />
              </Field>
            </div>
          ))}
        </ActionForm>
      </details>
    </>
  );
}
