import clsx from "clsx";

const TONES = {
  neutral: "bg-muted/10 text-muted",
  success: "bg-success/10 text-success",
  warning: "bg-warning/10 text-warning",
  danger: "bg-danger/10 text-danger",
  info: "bg-info/10 text-info",
};

export default function Badge({ tone = "neutral", className, children }) {
  return (
    <span
      className={clsx("inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium", TONES[tone], className)}
    >
      {children}
    </span>
  );
}
