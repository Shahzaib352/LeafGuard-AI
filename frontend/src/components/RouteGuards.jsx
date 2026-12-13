import { Link, Navigate, useLocation } from "react-router";

import Logo from "./Logo.jsx";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

function FullPageLoading() {
  const { t } = useLanguage();
  return (
    <div className="min-h-screen flex items-center justify-center" role="status" aria-label={t("common.loading")}>
      <span className="w-10 h-10 border-4 border-brand-accent border-t-transparent rounded-full animate-spin" />
    </div>
  );
}

function NotAllowed() {
  const { t } = useLanguage();
  return (
    <main className="min-h-screen flex flex-col items-center justify-center gap-4 p-6 text-center">
      <Logo />
      <h1 className="text-2xl font-bold">{t("notAllowed.title")}</h1>
      <p className="text-brand-muted text-sm max-w-sm">{t("notAllowed.text")}</p>
      <Link to="/" className="font-semibold text-brand-primary hover:text-brand-accent underline underline-offset-4">
        {t("notAllowed.home")}
      </Link>
    </main>
  );
}

/**
 * Pages that need a signed-in user (AS-03).
 * roles (optional) limits the page to certain roles, for example roles={["admin"]}.
 * An expert who still has the temporary password from the admin is sent to
 * the "choose your own password" page first.
 */
export function RequireAuth({ children, roles, passwordChangePage = false }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return <FullPageLoading />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  if (user.must_change_password && !passwordChangePage) return <Navigate to="/set-password" replace />;
  if (!user.must_change_password && passwordChangePage) return <Navigate to="/" replace />;
  if (roles && !roles.includes(user.role)) return <NotAllowed />;
  return children;
}

// Pages only for signed-out visitors, such as sign in and register.
export function GuestOnly({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <FullPageLoading />;
  if (user) return <Navigate to="/" replace />;
  return children;
}
