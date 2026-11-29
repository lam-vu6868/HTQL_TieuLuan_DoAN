import { ROLE_LABELS } from "@/constants/roles";
import { logout } from "@/services/authService";
import { useAuthStore } from "@/stores/authStore";

export default function PlaceholderPage({ title }) {
  const account = useAuthStore((s) => s.account);

  return (
    <div className="p-8 space-y-4">
      <h1 className="text-xl font-semibold">{title}</h1>
      {account && (
        <p>
          {account.email} ({ROLE_LABELS[account.role]})
        </p>
      )}
      <button onClick={logout} className="rounded border px-3 py-1">
        Đăng xuất
      </button>
    </div>
  );
}