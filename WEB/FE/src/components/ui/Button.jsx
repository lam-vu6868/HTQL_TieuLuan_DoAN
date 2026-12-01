import clsx from "clsx";
import { Loader2 } from "lucide-react";

const VARIANTS = {
  primary: "bg-primary text-white hover:bg-primary-hover",
  secondary: "bg-surface text-fg border border-border hover:bg-bg",
  danger: "bg-danger text-white hover:bg-danger/90",
  ghost: "text-fg hover:bg-bg",
};
const SIZES = { sm: "h-8 px-3 text-sm", md: "h-10 px-4 text-sm" };

export default function Button({
  variant = "primary",
  size = "md",
  loading,
  disabled,
  icon: Icon,
  className,
  children,
  type = "button",
  ...rest
}) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={clsx(
        "inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors",
        "focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/40",
        "disabled:cursor-not-allowed disabled:opacity-50",
        VARIANTS[variant],
        SIZES[size],
        className,
      )}
      {...rest}
    >
      {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : Icon && <Icon className="h-4 w-4" />}
      {children}
    </button>
  );
}
