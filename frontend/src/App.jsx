import { BrowserRouter, Navigate, Route, Routes } from "react-router";

import CheckEmailPage from "./pages/CheckEmailPage.jsx";
import NotFoundPage from "./pages/NotFoundPage.jsx";
import PrivacyNoticePage from "./pages/PrivacyNoticePage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import SetupCheckPage from "./pages/SetupCheckPage.jsx";
import VerifyEmailPage from "./pages/VerifyEmailPage.jsx";

// All pages of the app are listed here. Each story adds its own page.
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Until the home page exists, the start address opens registration. */}
        <Route path="/" element={<Navigate to="/register" replace />} />
        <Route path="/setup-check" element={<SetupCheckPage />} />

        {/* AS-01 Registration */}
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/privacy" element={<PrivacyNoticePage />} />

        {/* AS-02 Email verification */}
        <Route path="/check-email" element={<CheckEmailPage />} />
        <Route path="/verify-email" element={<VerifyEmailPage />} />

        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </BrowserRouter>
  );
}
