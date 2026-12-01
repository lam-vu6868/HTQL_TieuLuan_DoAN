import clsx from "clsx";
import { ChevronDown } from "lucide-react";
import { baseBorder, baseBackground, animateSlow } from "@/utils/style";

export default function Select({
  label,
  required = true,
  value,
  onChange,
  options = [],
  placeholder,
  error,
  hint,
  invalid,
  name,
  className,
}) {
  const showInvalid = invalid || !!error;

  return (
    <div className={clsx("flex flex-col", className)}>
      {label && (
        <p className="mb-1 text-start text-base font-semibold">
          {label}
          {required && <span className="ml-0.5 text-danger">*</span>}
        </p>
      )}
      <div
        className={clsx(
          "relative rounded-md border-2",
          baseBackground,
          animateSlow,
          showInvalid ? "border-danger" : `${baseBorder} focus-within:border-primary`,
        )}
      >
        <select
          name={name}
          value={value}
          onChange={onChange}
          required={required}
          className="w-full appearance-none bg-surface p-2 pr-9 text-sm text-fg focus:outline-none"
        >
          {placeholder && <option value="">{placeholder}</option>}
          {options.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>
        <ChevronDown className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
      </div>
      {error && <p className="mt-1 text-xs text-danger">{error}</p>}
      {hint && !error && <p className="mt-1 text-xs text-muted">{hint}</p>}
    </div>
  );
}
