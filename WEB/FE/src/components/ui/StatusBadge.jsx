import { REGISTRATION_STATUS, LATE_BADGE } from "@/constants/status";
import Badge from "./Badge";

export default function StatusBadge({ status, isLate = false }) {
  const cfg = REGISTRATION_STATUS[status];
  return (
    <span className="inline-flex items-center gap-1">
      {cfg && <Badge tone={cfg.tone}>{cfg.label}</Badge>}
      {isLate && <Badge tone={LATE_BADGE.tone}>{LATE_BADGE.label}</Badge>}
    </span>
  );
}
