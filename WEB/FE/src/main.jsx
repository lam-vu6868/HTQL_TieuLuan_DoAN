import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource-variable/inter";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MotionConfig } from "framer-motion";
import { Toaster } from "sonner";
import "./index.css";
import App from "./App.jsx";
import { bootstrapAuth } from "@/services/authService";
import { setupInterceptors } from "@/services/interceptors";
import { useThemeStore } from "@/stores/themeStore";

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: false, refetchOnWindowFocus: false } },
});

setupInterceptors();
bootstrapAuth();
useThemeStore.getState().init();

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <MotionConfig reducedMotion="user">
        <App />
        <Toaster richColors position="top-right" />
      </MotionConfig>
    </QueryClientProvider>
  </StrictMode>,
);
