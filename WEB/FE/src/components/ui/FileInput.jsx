import { useRef, useState } from "react";
import clsx from "clsx";
import { Upload, X } from "lucide-react";

export default function FileInput({ accept, maxSizeMB = 10, value, onChange, error }) {
  const inputRef = useRef(null);
  const [internalError, setInternalError] = useState("");
  const displayError = error || internalError;

  const handleSelect = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (maxSizeMB && file.size > maxSizeMB * 1024 * 1024) {
      setInternalError(`File vượt quá ${maxSizeMB}MB`);
      return;
    }
    setInternalError("");
    onChange?.(file);
  };

  return (
    <div>
      <div
        className={clsx(
          "flex items-center gap-2 rounded-lg border-2 border-dashed px-3 py-2",
          displayError ? "border-danger" : "border-border",
        )}
      >
        <input ref={inputRef} type="file" accept={accept} onChange={handleSelect} className="hidden" />
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="inline-flex items-center gap-2 text-sm font-medium text-primary hover:text-primary-hover"
        >
          <Upload className="h-4 w-4" /> Chọn file
        </button>
        {value && (
          <>
            <span className="truncate text-sm">{value.name}</span>
            <button
              type="button"
              aria-label="Bỏ chọn"
              onClick={() => {
                onChange?.(null);
                if (inputRef.current) inputRef.current.value = "";
              }}
              className="text-muted hover:text-danger"
            >
              <X className="h-4 w-4" />
            </button>
          </>
        )}
      </div>
      {displayError && <p className="mt-1 text-xs text-danger">{displayError}</p>}
    </div>
  );
}
