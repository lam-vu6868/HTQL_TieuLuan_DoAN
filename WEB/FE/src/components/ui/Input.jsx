import { useState } from "react";
import clsx from "clsx";
import { Eye, EyeOff } from "lucide-react";
import { baseBorder, baseBackground, animateSlow } from "@/utils/style";

export default function Input({
  inputType = "text",
  Icon,
  label,
  required = true,
  placeHolder,
  isPassword = false,
  value,
  onChange,
  error,
  hint,
  invalid,
  name,
  className,
  showRequiredMark = true, // ← THÊM
}) {
  const [showPassword, setShowPassword] = useState(false);
  const showInvalid = invalid || !!error;

  return (
    <div className={clsx("flex flex-col", className)}>
      {label && (
        <p className="mb-1 text-start text-base font-semibold">
          {label}
          {required && showRequiredMark && <span className="ml-0.5 text-danger">*</span>}
        </p>
      )}
      <div
        className={clsx(
          "relative flex items-center rounded-md border-2",
          baseBackground,
          animateSlow,
          showInvalid ? "border-danger" : `${baseBorder} focus-within:border-primary`,
        )}
      >
        {Icon && <Icon className="pointer-events-none absolute left-3 h-4 w-4 text-muted" />}
        <input
          name={name}
          value={value}
          onChange={onChange}
          required={required}
          placeholder={placeHolder}
          type={!isPassword ? inputType : showPassword ? "text" : "password"}
          className={clsx(
            "w-full bg-surface p-2 text-sm text-fg placeholder:text-muted focus:outline-none",
            Icon && "pl-9",
            isPassword && "pr-10",
          )}
        />
        {isPassword && (
          <button
            type="button"
            aria-label="Hiện/ẩn mật khẩu"
            onClick={() => setShowPassword((v) => !v)}
            className="absolute right-3 text-muted hover:text-fg"
          >
            {showPassword ? <Eye className="h-4 w-4" /> : <EyeOff className="h-4 w-4" />}
          </button>
        )}
      </div>
      {error && <p className="mt-1 text-xs text-danger">{error}</p>}
      {hint && !error && <p className="mt-1 text-xs text-muted">{hint}</p>}
    </div>
  );
}
