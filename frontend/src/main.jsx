/*
 * src/main.jsx
 * ============
 * React entry point. The provider order matters:
 *   BrowserRouter  -> enables routing/navigation hooks everywhere
 *     AuthProvider -> makes auth state available to every route
 *       App        -> declares the routes
 */

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import App from "./App.jsx";
import { AuthProvider } from "./context/AuthContext";
import "./index.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>
);
