import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router";
import { AnimatePresence, motion } from "framer-motion";
import clsx from "clsx";
import { LogOut, Menu, X, Sun, Moon, ChevronsLeft, ChevronsRight } from "lucide-react";
import { NAVIGATION } from "@/constants/navigation";
import { ROLE_LABELS } from "@/constants/roles";
import { logout } from "@/services/authService";
import { useAuthStore } from "@/stores/authStore";
import { useThemeStore } from "@/stores/themeStore";
import IconButton from "@/components/ui/IconButton";

const COLLAPSE_KEY = "sidebar_collapsed";

function ThemeToggle() {
  const theme = useThemeStore((s) => s.theme);
  const toggle = useThemeStore((s) => s.toggleTheme);
  const Icon = theme === "dark" ? Sun : Moon;
  return <IconButton icon={Icon} label="Đổi giao diện sáng/tối" onClick={toggle} />;
}

function SidebarContent({ collapsed, onCloseMobile, onExpandToggle }) {
  const account = useAuthStore((s) => s.account);
  if (!account) return null;

  const items = NAVIGATION[account.role] ?? [];
  const displayName = account.full_name || account.email;
  const initials = (displayName?.trim()?.[0] ?? "U").toUpperCase();

  return (
    <div className="flex h-full flex-col">
      <div className={clsx("flex items-center gap-2 py-5", collapsed ? "justify-center px-2" : "px-5")}>
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary text-sm font-semibold text-white">
          H
        </div>
        {!collapsed && (
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold">HTTT07</p>
            <p className="truncate text-xs text-muted">Quản lý Tiểu luận &amp; Đồ án</p>
          </div>
        )}
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-2">
        {items.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              onClick={onCloseMobile}
              title={collapsed ? item.label : undefined}
              className={({ isActive }) =>
                clsx(
                  "flex items-center rounded-lg text-sm transition-colors",
                  collapsed ? "justify-center px-2 py-2" : "gap-2 px-3 py-2",
                  isActive ? "bg-primary/10 font-medium text-primary" : "text-fg hover:bg-bg",
                )
              }
            >
              {Icon && <Icon className="h-4 w-4 shrink-0" />}
              {!collapsed && <span className="truncate">{item.label}</span>}
            </NavLink>
          );
        })}
      </nav>

      <div className="border-t border-border" />

      <div className="px-2 py-3">
        <div className={clsx("flex items-center rounded-lg px-2 py-2", collapsed ? "justify-center" : "gap-2")}>
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-primary/10 text-sm font-semibold text-primary">
            {initials}
          </div>
          {!collapsed && (
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium">{displayName}</p>
              <p className="truncate text-xs text-muted">
                {ROLE_LABELS[account.role]}
                {account.full_name ? ` • ${account.email}` : ""}
              </p>
            </div>
          )}
        </div>

        <div className={clsx("mt-1 flex", collapsed ? "flex-col items-center gap-1" : "items-center gap-1")}>
          {onExpandToggle && (
            <IconButton
              icon={collapsed ? ChevronsRight : ChevronsLeft}
              label={collapsed ? "Mở rộng" : "Thu gọn"}
              onClick={onExpandToggle}
            />
          )}
          <ThemeToggle />
          <IconButton icon={LogOut} label="Đăng xuất" onClick={logout} />
        </div>
      </div>
    </div>
  );
}

export default function AppShell() {
  const account = useAuthStore((s) => s.account);
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(() => localStorage.getItem(COLLAPSE_KEY) === "1");
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    localStorage.setItem(COLLAPSE_KEY, collapsed ? "1" : "0");
  }, [collapsed]);

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  if (!account) return null;

  return (
    <div className="flex h-screen bg-bg text-fg">
      <aside
        className={clsx(
          "hidden shrink-0 flex-col border-r border-border bg-surface transition-[width] duration-200 lg:flex",
          collapsed ? "w-16" : "w-64",
        )}
      >
        <SidebarContent collapsed={collapsed} onExpandToggle={() => setCollapsed((v) => !v)} />
      </aside>

      <header className="fixed inset-x-0 top-0 z-30 flex h-14 items-center justify-between border-b border-border bg-surface px-3 lg:hidden">
        <IconButton icon={Menu} label="Mở menu" onClick={() => setMobileOpen(true)} />
        <span className="text-sm font-semibold">HTTT07</span>
        <ThemeToggle />
      </header>

      {/* Mobile drawer — animate */}
      <AnimatePresence>
        {mobileOpen && (
          <>
            <motion.div
              key="drawer-overlay"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
              className="fixed inset-0 z-40 bg-black/40 lg:hidden"
              onClick={() => setMobileOpen(false)}
            />
            <motion.aside
              key="drawer"
              initial={{ x: "-100%" }}
              animate={{ x: 0 }}
              exit={{ x: "-100%" }}
              transition={{ type: "tween", duration: 0.2, ease: "easeOut" }}
              className="fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-border bg-surface lg:hidden"
            >
              <div className="flex justify-end p-2">
                <IconButton icon={X} label="Đóng" onClick={() => setMobileOpen(false)} />
              </div>
              <div className="flex-1 overflow-hidden">
                <SidebarContent collapsed={false} onCloseMobile={() => setMobileOpen(false)} />
              </div>
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      <main className="flex-1 overflow-y-auto pt-14 lg:pt-0">
        <motion.div
          key={location.pathname}
          initial={{ opacity: 0, y: 4 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.2, ease: "easeOut" }}
          className="mx-auto max-w-6xl space-y-6 p-6"
        >
          <Outlet />
        </motion.div>
      </main>
    </div>
  );
}
