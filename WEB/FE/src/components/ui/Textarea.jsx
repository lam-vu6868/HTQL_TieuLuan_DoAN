import clsx from "clsx";
import { baseBorder, baseBackground, animateSlow } from "@/utils/style";

export default function Textarea({
  label,
  required = true,
  placeHolder,
  value,
  onChange,
  rows = 4,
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
          "rounded-md border-2",
          baseBackground,
          animateSlow,
          showInvalid ? "border-danger" : `${baseBorder} focus-within:border-primary`,
        )}
      >
        <textarea
          name={name}
          value={value}
          onChange={onChange}
          required={required}
          placeholder={placeHolder}
          rows={rows}
          className="w-full resize-y bg-surface p-2 text-sm text-fg placeholder:text-muted focus:outline-none"
        />
      </div>
      {error && <p className="mt-1 text-xs text-danger">{error}</p>}
      {hint && !error && <p className="mt-1 text-xs text-muted">{hint}</p>}
    </div>
  );
}
