import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import { bootstrapAuth } from "@/services/authService";
import { setupInterceptors } from '@/services/interceptors';


setupInterceptors();
bootstrapAuth();

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);
