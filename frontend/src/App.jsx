import { BrowserRouter, Route, Routes } from "react-router";

import { GuestOnly, RequireAuth } from "./components/RouteGuards.jsx";
import { AuthProvider, useAuth } from "./lib/auth.jsx";
import AdminAuditPage from "./pages/AdminAuditPage.jsx";
import AdminCatalogPage from "./pages/AdminCatalogPage.jsx";
import AdminDashboardPage from "./pages/AdminDashboardPage.jsx";
import AdminModelPage from "./pages/AdminModelPage.jsx";
import AdminExpertsPage from "./pages/AdminExpertsPage.jsx";
import AdminUsersPage from "./pages/AdminUsersPage.jsx";
import CheckEmailPage from "./pages/CheckEmailPage.jsx";
import ExpertCasePage from "./pages/ExpertCasePage.jsx";
import ExpertDashboardPage from "./pages/ExpertDashboardPage.jsx";
import FarmDetailPage from "./pages/FarmDetailPage.jsx";
import FarmsPage from "./pages/FarmsPage.jsx";
import DiseaseDetailPage from "./pages/DiseaseDetailPage.jsx";
import DiseaseLibraryPage from "./pages/DiseaseLibraryPage.jsx";
import FieldTimelinePage from "./pages/FieldTimelinePage.jsx";
import ForgotPasswordPage from "./pages/ForgotPasswordPage.jsx";
import HomePage from "./pages/HomePage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import ModelInfoPage from "./pages/ModelInfoPage.jsx";
import NewScanPage from "./pages/NewScanPage.jsx";
import NotFoundPage from "./pages/NotFoundPage.jsx";
import PrivacyNoticePage from "./pages/PrivacyNoticePage.jsx";
import ProfilePage from "./pages/ProfilePage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import ResetPasswordPage from "./pages/ResetPasswordPage.jsx";
import ScanDetailPage from "./pages/ScanDetailPage.jsx";
import ScansPage from "./pages/ScansPage.jsx";
import SetPasswordPage from "./pages/SetPasswordPage.jsx";
import SetupCheckPage from "./pages/SetupCheckPage.jsx";
import VerifyEmailPage from "./pages/VerifyEmailPage.jsx";

// The start page depends on the role: users, experts and admins each have their own.
function RoleHome() {
  const { user } = useAuth();
  if (user.role === "admin") return <AdminDashboardPage />;
  if (user.role === "expert") return <ExpertDashboardPage />;
  return <HomePage />;
}

// All pages of the app are listed here. Each story adds its own page.
// RequireAuth = signed-in users only. GuestOnly = signed-out visitors only.
export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Signed-in pages (AS-03, AS-05) */}
          <Route path="/" element={<RequireAuth><RoleHome /></RequireAuth>} />
          <Route path="/profile" element={<RequireAuth><ProfilePage /></RequireAuth>} />
          <Route path="/set-password" element={<RequireAuth passwordChangePage><SetPasswordPage /></RequireAuth>} />

          {/* Users only: farms and fields (FM-01, FM-02) */}
          <Route path="/farms" element={<RequireAuth roles={["user"]}><FarmsPage /></RequireAuth>} />
          <Route path="/farms/:farmId" element={<RequireAuth roles={["user"]}><FarmDetailPage /></RequireAuth>} />

          {/* Users only: leaf scans (DD-01, DD-02, DD-03, FM-03) */}
          <Route path="/scan/new" element={<RequireAuth roles={["user"]}><NewScanPage /></RequireAuth>} />
          <Route path="/diseases" element={<RequireAuth><DiseaseLibraryPage /></RequireAuth>} />
          <Route path="/diseases/:diseaseId" element={<RequireAuth><DiseaseDetailPage /></RequireAuth>} />
          <Route path="/model-info" element={<RequireAuth><ModelInfoPage /></RequireAuth>} />
          <Route path="/admin/model" element={<RequireAuth roles={["admin"]}><AdminModelPage /></RequireAuth>} />
          <Route path="/admin/audit" element={<RequireAuth roles={["admin"]}><AdminAuditPage /></RequireAuth>} />
          <Route path="/fields/:fieldId/timeline" element={<RequireAuth roles={["user"]}><FieldTimelinePage /></RequireAuth>} />
          <Route path="/scans" element={<RequireAuth roles={["user"]}><ScansPage /></RequireAuth>} />
          <Route path="/scans/:scanId" element={<RequireAuth roles={["user"]}><ScanDetailPage /></RequireAuth>} />

          {/* Admin only (AP-02 and expert accounts) */}
          <Route path="/admin/users" element={<RequireAuth roles={["admin"]}><AdminUsersPage /></RequireAuth>} />
          <Route path="/admin/crops" element={<RequireAuth roles={["admin"]}><AdminCatalogPage /></RequireAuth>} />
          <Route path="/expert/cases/:caseId" element={<RequireAuth roles={["expert"]}><ExpertCasePage /></RequireAuth>} />
          <Route path="/admin/experts" element={<RequireAuth roles={["admin"]}><AdminExpertsPage /></RequireAuth>} />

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
