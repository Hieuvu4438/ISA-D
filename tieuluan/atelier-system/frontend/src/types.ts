export type User = {
  id: string;
  name: string;
  email: string;
  roles: string[];
  active: boolean;
  mfa_enabled: boolean;
};
export type Variant = {
  sku: string;
  product_id: string;
  size: string;
  colour: string;
  price: number;
  active: boolean;
  available: number;
};
export type Product = {
  id: string;
  slug: string;
  title: string;
  description: string;
  material: string;
  care: string;
  images: string[];
  published: boolean;
  revision: number;
  category_id: string;
  category: string;
  size_chart_id: string | null;
  variants: Variant[];
  matching_skus?: string[];
  size_chart: {
    name: string;
    version: number;
    measurements: Record<string, string>[];
  } | null;
  score?: number;
  explanation?: string;
};
export type Address = {
  id: string;
  recipient: string;
  phone: string;
  line: string;
  city: string;
};
export type Cart = {
  revision: number;
  lines: {
    id: string;
    sku: string;
    quantity: number;
    available: number;
    variant: Variant;
    product: Product;
  }[];
};
export type Quote = {
  revision: number;
  quote_hash: string;
  address: Omit<Address, "id">;
  lines: {
    sku: string;
    quantity: number;
    unit_price: number;
    discount: number;
    snapshot: Snapshot;
  }[];
  shipping: number;
  total: number;
  currency: string;
};
export type Snapshot = {
  title: string;
  size: string;
  colour: string;
  image: string | null;
  product_id: string;
};
export type OrderLine = {
  id: string;
  sku: string;
  quantity: number;
  unit_price: number;
  discount: number;
  snapshot: Snapshot;
};
export type Payment = {
  id: string;
  order_id: string;
  status: string;
  amount: number;
  provider_ref: string | null;
  hosted_url: string | null;
  error: string | null;
};
export type Refund = {
  id: string;
  payment_id: string;
  request_id: string | null;
  amount: number;
  status: string;
  operation_key: string;
  error: string | null;
  provider_ref: string | null;
};
export type ReturnLine = {
  id: string;
  order_line_id: string;
  quantity: number;
  received: number;
  accepted: number;
  saleable: number;
  replacement_sku: string | null;
  exchange: {
    id: string;
    sku: string;
    quantity: number;
    status: string;
    tracking_ref: string | null;
  } | null;
};
export type ReturnRequest = {
  id: string;
  order_id: string;
  status: string;
  reason: string;
  remedy: string;
  decision: string | null;
  lines: ReturnLine[];
};
export type Order = {
  id: string;
  user_id: string;
  created_at: number;
  status: string;
  address: Omit<Address, "id">;
  total: number;
  shipping: number;
  version: number;
  expires_at: number;
  delivered_at: number | null;
  lines: OrderLine[];
  payments: Payment[];
  refunds: Refund[];
  returns: ReturnRequest[];
  shipment: { id: string; tracking_ref: string; status: string } | null;
};
export type Inventory = {
  sku: string;
  title: string;
  size: string;
  colour: string;
  on_hand: number;
  reserved: number;
  available: number;
  damaged: number;
};
export type Job = {
  id: string;
  status: string;
  kind?: string;
  provider?: string;
  attempts: number;
  error: string | null;
  operation_key?: string;
  event_id?: string;
};
export type Report = {
  timezone: string;
  orders: number;
  order_value: number;
  captured: number;
  refunded: number;
  net_cash: number;
  daily: {
    date: string;
    order_value: number;
    captured: number;
    refunded: number;
  }[];
  sku_units_dispatched: Record<string, number>;
  definition: string;
};
