import { BrowserRouter, Route, Routes } from "react-router";

import { GuestOnly, RequireAuth } from "./components/RouteGuards.jsx";
import { AuthProvider } from "./lib/auth.jsx";
import AdminUsersPage from "./pages/AdminUsersPage.jsx";
import CheckEmailPage from "./pages/CheckEmailPage.jsx";
import ForgotPasswordPage from "./pages/ForgotPasswordPage.jsx";
import HomePage from "./pages/HomePage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import NotFoundPage from "./pages/NotFoundPage.jsx";
import PrivacyNoticePage from "./pages/PrivacyNoticePage.jsx";
import ProfilePage from "./pages/ProfilePage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import ResetPasswordPage from "./pages/ResetPasswordPage.jsx";
import SetupCheckPage from "./pages/SetupCheckPage.jsx";
import VerifyEmailPage from "./pages/VerifyEmailPage.jsx";

// All pages of the app are listed here. Each story adds its own page.
// RequireAuth = signed-in users only. GuestOnly = signed-out visitors only.
export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Signed-in pages (AS-03) */}
          <Route path="/" element={<RequireAuth><HomePage /></RequireAuth>} />
          <Route path="/profile" element={<RequireAuth><ProfilePage /></RequireAuth>} />
          <Route path="/admin/users" element={<RequireAuth roles={["admin"]}><AdminUsersPage /></RequireAuth>} />

          {/* AS-01 Registration and AS-03 Sign in */}
          <Route path="/register" element={<GuestOnly><RegisterPage /></GuestOnly>} />
          <Route path="/login" element={<GuestOnly><LoginPage /></GuestOnly>} />
          <Route path="/privacy" element={<PrivacyNoticePage />} />

          {/* AS-02 Email verification */}
          <Route path="/check-email" element={<CheckEmailPage />} />
          <Route path="/verify-email" element={<VerifyEmailPage />} />

          {/* AS-04 Password reset */}
          <Route path="/forgot-password" element={<GuestOnly><ForgotPasswordPage /></GuestOnly>} />
          <Route path="/reset-password" element={<ResetPasswordPage />} />

          <Route path="/setup-check" element={<SetupCheckPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
