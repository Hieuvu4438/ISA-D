let csrf = "";
export function setCsrf(value: string) {
  csrf = value;
}
export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}
export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const headers: Record<string, string> = {};
  if (method !== "GET") headers["X-CSRF-Token"] = csrf;
  const multipart = body instanceof FormData;
  if (body !== undefined && !multipart)
    headers["Content-Type"] = "application/json";
  const response = await fetch(`/api${path}`, {
    method,
    credentials: "include",
    headers,
    body:
      body === undefined ? undefined : multipart ? body : JSON.stringify(body),
  });
  const data = await response
    .json()
    .catch(() => ({ detail: "Máy chủ chưa trả về dữ liệu hợp lệ." }));
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail
          .map(
            (x: { loc: string[]; msg: string }) =>
              `${x.loc.slice(1).join(".")}: ${x.msg}`,
          )
          .join("; ")
      : data.detail;
    throw new ApiError(
      detail || "Không thực hiện được. Vui lòng thử lại.",
      response.status,
    );
  }
  return data as T;
}
export const money = (amount: number) =>
  new Intl.NumberFormat("vi-VN", {
    style: "currency",
    currency: "VND",
    maximumFractionDigits: 0,
  }).format(amount);
export const date = (seconds: number) =>
  new Date(seconds * 1000).toLocaleString("vi-VN");
export const key = () => crypto.randomUUID();
export const labels: Record<string, string> = {
  PendingPayment: "Chờ thanh toán",
  Confirmed: "Đã xác nhận",
  Packing: "Đang đóng gói",
  Shipped: "Đang giao",
  Delivered: "Đã giao",
  Cancelled: "Đã hủy",
  Expired: "Hết hạn",
  DeliveryFailed: "Giao thất bại",
  Pending: "Đang chờ",
  Processing: "Đang xử lý",
  Succeeded: "Thành công",
  Failed: "Cần đối soát",
  Requested: "Đã yêu cầu",
  Approved: "Đã duyệt",
  Rejected: "Từ chối",
  Received: "Đang nhận hàng",
  Inspected: "Đã kiểm hàng",
  AwaitingChoice: "Chờ chọn phương án",
  Resolved: "Hoàn tất",
  Withdrawn: "Đã rút",
  Registered: "Đã tạo vận đơn",
  InTransit: "Đang vận chuyển",
  ReturnedToSender: "Đã trả người gửi",
  Allocated: "Đã giữ hàng đổi",
  Exception: "Cần xử lý",
  Retry: "Chờ thử lại",
  Done: "Hoàn tất",
};
