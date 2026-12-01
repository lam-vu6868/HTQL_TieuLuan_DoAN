import { Loader2 } from "lucide-react";
import clsx from "clsx";

export default function Spinner({ className }) {
  return (
    <div className={clsx("flex items-center justify-center p-8 text-muted", className)}>
      <Loader2 className="h-5 w-5 animate-spin" />
    </div>
  );
}
