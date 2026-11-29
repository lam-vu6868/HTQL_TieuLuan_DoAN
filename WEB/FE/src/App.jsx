import { BrowserRouter, Routes, Route } from "react-router";
import LoginPage from "@/pages/auth/LoginPage";
import { useAuthStore } from "@/stores/authStore";
import { logout } from "@/services/authService";

function TempHome() {
  const account = useAuthStore((s) => s.account);
  return (
    <div className="p-8 space-y-4">
      <p>{account ? `${account.email} (${account.role})` : "Chưa đăng nhập"}</p>
      <button onClick={logout} className="rounded border px-3 py-1">Đăng xuất</button>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="*" element={<TempHome />} />
      </Routes>
    </BrowserRouter>
  );
}