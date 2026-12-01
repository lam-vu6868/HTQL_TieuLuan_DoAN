import clsx from "clsx";

export default function Card({ title, actions, className, children }) {
  return (
    <div className={clsx("rounded-xl border border-border bg-surface shadow-sm", className)}>
      {(title || actions) && (
        <div className="flex items-center justify-between border-b border-border px-5 py-4">
          {title && <h2 className="text-lg font-semibold">{title}</h2>}
          {actions && <div className="flex items-center gap-2">{actions}</div>}
        </div>
      )}
      <div className="p-5">{children}</div>
    </div>
  );
}
