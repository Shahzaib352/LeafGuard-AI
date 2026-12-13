import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

// Plus Jakarta Sans font, stored inside the project so it works offline.
import "@fontsource/plus-jakarta-sans/400.css";
import "@fontsource/plus-jakarta-sans/500.css";
import "@fontsource/plus-jakarta-sans/600.css";
import "@fontsource/plus-jakarta-sans/700.css";
import "@fontsource/plus-jakarta-sans/800.css";
// Urdu font (Nastaliq). The browser downloads it only when Urdu text is shown.
import "@fontsource-variable/noto-nastaliq-urdu";

import "./index.css";
import App from "./App.jsx";
import { LanguageProvider } from "./lib/i18n.jsx";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <LanguageProvider>
      <App />
    </LanguageProvider>
  </StrictMode>
);
