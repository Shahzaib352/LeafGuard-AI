import { Link, Navigate, useLocation } from "react-router";

import Logo from "./Logo.jsx";
import { useAuth } from "../lib/auth.jsx";

function FullPageLoading() {
  return (
    <div className="min-h-screen flex items-center justify-center" role="status" aria-label="Loading">
      <span className="w-10 h-10 border-4 border-brand-accent border-t-transparent rounded-full animate-spin" />
    </div>
  );
}

function NotAllowed() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center gap-4 p-6 text-center">
      <Logo />
      <h1 className="text-2xl font-bold">You don't have access to this page</h1>
      <p className="text-brand-muted text-sm max-w-sm">
        This page is only for a different type of account. If you think this is a mistake, contact the LeafGuard AI team.
      </p>
      <Link to="/" className="font-semibold text-brand-primary hover:text-brand-accent underline underline-offset-4">
        Go to the home page
      </Link>
    </main>
  );
}

/**
 * Pages that need a signed-in user. roles (optional) limits the page to
 * certain roles, for example roles={["admin"]}. (AS-03)
 */
export function RequireAuth({ children, roles }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return <FullPageLoading />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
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
