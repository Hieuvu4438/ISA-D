import {
  useState,
  useEffect,
  useId,
  useRef,
  cloneElement,
  isValidElement,
} from "react";
import type { ReactNode, FormEvent, ReactElement } from "react";
import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
} from "lucide-react";
import type { Product } from "./types";
import { api, labels, money } from "./api";

export function useLoad<T>(path: string, initial: T) {
  const [data, setData] = useState<T>(initial),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [version, setVersion] = useState(0);
  const previousPath = useRef("");
  useEffect(() => {
    let alive = true;
    if (!path) {
      setLoading(false);
      return;
    }
    setLoading(previousPath.current !== path);
    previousPath.current = path;
    setError("");
    api<T>(path)
      .then((x) => {
        if (alive) setData(x);
      })
      .catch((e) => {
        if (alive) setError(e.message);
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [path, version]);
  return {
    data,
    setData,
    loading,
    error,
    reload: () => setVersion((x) => x + 1),
  };
}
export function Notice({
  error,
  success,
}: {
  error?: string;
  success?: string;
}) {
  return error ? (
    <div role="alert" className="notice error">
      <AlertCircle size={18} />
      <span>{error}</span>
    </div>
  ) : success ? (
    <div role="status" className="notice success">
      <CheckCircle2 size={18} />
      <span>{success}</span>
    </div>
  ) : null;
}
export function Loading() {
  return (
    <p role="status" className="loading">
      <LoaderCircle size={18} className="spin" />
      Đang tải dữ liệu…
    </p>
  );
}
export function Badge({ value }: { value: string }) {
  return (
    <span className={`badge ${value.toLowerCase()}`}>
      {labels[value] || value}
    </span>
  );
}
export function Empty({
  title,
  children,
}: {
  title: string;
  children?: ReactNode;
}) {
  return (
    <div className="empty">
      <h2>{title}</h2>
      {children}
    </div>
  );
}
export function Field({
  label,
  children,
  hint,
}: {
  label: string;
  children: ReactNode;
  hint?: string;
}) {
  const id = useId();
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      {isValidElement(children)
        ? cloneElement(children as ReactElement<{ id?: string }>, { id })
        : children}
      {hint && <small>{hint}</small>}
    </div>
  );
}
export function ProductCard({ product }: { product: Product }) {
  const prices = product.variants.filter((v) => v.active).map((v) => v.price);
  const available = product.variants.some((v) => v.available > 0 && v.active);
  return (
    <article className="product">
      <Link
        to={`/products/${product.slug}`}
        className="product-image"
        aria-label={`Xem ${product.title}`}
      >
        <img
          src={product.images[0] || "/assets/shirt.jpg"}
          alt={product.title}
          loading="lazy"
        />
        {!available && <span className="image-label">Tạm hết hàng</span>}
        <span className="product-open">
          <ArrowUpRight size={20} />
        </span>
      </Link>
      <div className="product-meta">
        <div>
          <Link to={`/products/${product.slug}`}>
            <h3>{product.title}</h3>
          </Link>
          <p>{product.material}</p>
        </div>
        <strong>{money(Math.min(...prices))}</strong>
      </div>
      {product.explanation && <p className="reason">{product.explanation}</p>}
    </article>
  );
}
export function ActionForm({
  children,
  submit,
  label = "Lưu",
  className = "",
}: {
  children: ReactNode;
  submit: (e: FormEvent<HTMLFormElement>) => Promise<void>;
  label?: string;
  className?: string;
}) {
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [done, setDone] = useState("");
  return (
    <form
      className={`form ${className}`}
      onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        setError("");
        setDone("");
        try {
          await submit(e);
          setDone("Đã lưu thay đổi.");
        } catch (e) {
          setError((e as Error).message);
        } finally {
          setBusy(false);
        }
      }}
    >
      {children}
      <Notice error={error} success={done} />
      <button className="button" disabled={busy}>
        {busy ? "Đang xử lý…" : label}
      </button>
    </form>
  );
}
export const formData = (form: HTMLFormElement) =>
  Object.fromEntries(new FormData(form).entries()) as Record<string, string>;
export function Table({
  headers,
  children,
}: {
  headers: string[];
  children: ReactNode;
}) {
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            {headers.map((x) => (
              <th key={x}>{x}</th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  );
}
