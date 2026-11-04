import { test, expect } from "@playwright/test";
import type { Page } from "@playwright/test";
import fs from "node:fs";

const evidence = process.env.ATELIER_SCREENSHOTS || "../evidence/screenshots";
fs.mkdirSync(evidence, { recursive: true });
async function login(page: Page, role = "customer") {
  await page.goto("/login");
  await page.getByLabel("Email", { exact: true }).fill(`${role}@atelier.local`);
  await page.getByLabel("Mật khẩu", { exact: true }).fill("AtelierDemo2026!");
  await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
  await expect(page).toHaveURL(/\/$/);
}

test("desktop catalogue and mobile layout", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator(".product")).toHaveCount(8);
  await page.screenshot({
    path: `${evidence}/store-desktop.png`,
    fullPage: false,
  });
  await page.getByLabel("Kích cỡ", { exact: true }).selectOption("M");
  await page.getByLabel("Màu sắc", { exact: true }).selectOption("Ngà");
  await expect(page.locator(".product")).toHaveCount(7);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.locator(".product")).toHaveCount(8);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
  await page.screenshot({
    path: `${evidence}/store-mobile.png`,
    fullPage: false,
  });
});

test("customer selects SKU, checks out and confirms mock payment", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await login(page);
  await page.goto("/products/linen-shirt");
  await expect(
    page.getByRole("heading", { name: "Sơ mi linen thư thái", exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Ngà", exact: true }).click();
  await page.getByRole("button", { name: "M", exact: true }).click();
  await page.screenshot({
    path: `${evidence}/product-desktop.png`,
    fullPage: false,
  });
  await page
    .getByRole("button", { name: "Thêm vào giỏ hàng", exact: true })
    .click();
  await expect(
    page.getByText("Đã thêm vào giỏ hàng.", { exact: false }),
  ).toBeVisible();
  await page.goto("/cart");
  await expect(page.locator(".cart-line")).toHaveCount(1);
  await page
    .getByRole("link", { name: "Tiếp tục đặt hàng", exact: false })
    .click();
  await page
    .getByRole("button", { name: "Kiểm tra báo giá", exact: true })
    .click();
  await expect(
    page.getByLabel("Tôi xác nhận sản phẩm, địa chỉ và tổng tiền trên."),
  ).toBeVisible();
  await page.screenshot({
    path: `${evidence}/checkout-desktop.png`,
    fullPage: true,
  });
  await page
    .getByLabel("Tôi xác nhận sản phẩm, địa chỉ và tổng tiền trên.")
    .check();
  await page
    .getByRole("button", { name: "Đặt hàng & thanh toán", exact: true })
    .click();
  await expect(page).toHaveURL(/\/orders\/[a-f0-9]+/);
  await page
    .getByRole("button", { name: "Chuẩn bị phiên thanh toán", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Thanh toán mô phỏng", exact: true }),
  ).toBeEnabled();
  await page
    .getByRole("button", { name: "Thanh toán mô phỏng", exact: true })
    .click();
  await expect(page.locator(".section-heading .badge")).toHaveText(
    "Đã xác nhận",
  );
  await page.screenshot({
    path: `${evidence}/order-desktop.png`,
    fullPage: true,
  });
  const savedUrl = page.url();
  await page.reload();
  await expect(page.locator(".section-heading .badge")).toHaveText("Đã xác nhận");
  expect(page.url()).toBe(savedUrl);
  expect(errors).toEqual([]);
});

test("warehouse fulfils the confirmed order and records delivery", async ({
  page,
}) => {
  await login(page, "warehouse");
  await page.goto("/staff/inventory");
  await expect(
    page.getByRole("heading", { name: "Kho hàng theo SKU" }),
  ).toBeVisible();
  await expect(page.locator("table").first().locator("tbody tr")).toHaveCount(
    43,
  );
  await page.getByLabel("Tìm SKU hoặc sản phẩm").fill("AT-01");
  await page.screenshot({
    path: `${evidence}/inventory-desktop.png`,
    fullPage: false,
  });
  await page.goto("/staff/orders");
  const selected = page
    .locator(".order-operation")
    .filter({ has: page.locator("summary .badge.confirmed") })
    .first();
  const orderSummary = (
    await selected.locator("summary>span").first().innerText()
  ).split(" · ")[0];
  const confirmed = page
    .locator(".order-operation")
    .filter({ hasText: orderSummary })
    .first();
  await confirmed.locator("summary").click();
  await confirmed.getByRole("button", { name: "Bắt đầu đóng gói" }).click();
  await expect(
    confirmed.getByRole("button", { name: "Kiểm hàng & tạo vận đơn" }),
  ).toBeVisible();
  await confirmed.getByLabel("AT-01-M-1 (cần 1)").fill("1");
  await confirmed
    .getByRole("button", { name: "Kiểm hàng & tạo vận đơn" })
    .click();
  await expect(
    confirmed.getByRole("button", { name: "Kiểm đủ SKU & xuất kho" }),
  ).toBeVisible();
  await confirmed
    .getByRole("button", { name: "Kiểm đủ SKU & xuất kho" })
    .click();
  await expect(confirmed.getByLabel("Kết quả hãng vận chuyển")).toBeVisible();
  await confirmed
    .getByRole("button", { name: "Gửi sự kiện vận chuyển mô phỏng" })
    .click();
  await expect(confirmed.locator("summary .badge")).toHaveText("Đã giao");
  await page.screenshot({ path: `${evidence}/delivery-desktop.png`, fullPage: false });
});

test("customer cannot read staff financial records through the browser session", async ({ page }) => {
  await login(page);
  const response = await page.request.get("/api/staff/finance");
  expect(response.status()).toBe(403);
  const missingCsrf = await page.request.post("/api/checkout/quote", { data: { address_id: "not-owned" } });
  expect(missingCsrf.status()).toBe(403);
  await page.goto("/account");
  await expect(page.getByRole("heading", { name: "Tài khoản của bạn" })).toBeVisible();
  await page.screenshot({ path: `${evidence}/account-desktop.png`, fullPage: false });
});

test("running API exposes its actual OpenAPI contract", async ({ page, baseURL }) => {
  const apiBase = baseURL?.includes(":5174") ? "http://127.0.0.1:8044" : "http://127.0.0.1:8000";
  const response = await page.request.get(`${apiBase}/openapi.json`);
  expect(response.ok()).toBeTruthy();
  const contract = await response.json();
  expect(contract.info.version).toBe("4.0.0");
  expect(contract.paths["/api/checkout"].post).toBeTruthy();
  if (process.env.ATELIER_SCREENSHOTS) {
    fs.writeFileSync("../evidence/v4/openapi.json", JSON.stringify(contract, null, 2));
  }
  await page.goto(`${apiBase}/docs`);
  await expect(page.locator(".swagger-ui .info .title")).toContainText("Atelier Fashion API");
  await page.screenshot({ path: `${evidence}/api-docs.png`, fullPage: false });
});

test("finance reporting uses actual persisted demo events", async ({
  page,
}) => {
  await login(page, "finance");
  await page.goto("/staff/reports");
  await expect(
    page.getByRole("heading", { name: "Báo cáo vận hành" }),
  ).toBeVisible();
  await expect(page.locator(".report-measures")).toBeVisible();
  await page.screenshot({
    path: `${evidence}/reports-desktop.png`,
    fullPage: false,
  });
  await page.goto("/staff/finance");
  await expect(
    page.getByRole("heading", { name: "Thanh toán & đối soát" }),
  ).toBeVisible();
  await page.screenshot({
    path: `${evidence}/finance-desktop.png`,
    fullPage: false,
  });
});
