import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router";

import Logo from "./Logo.jsx";
import { ROLE_LABELS, useAuth } from "../lib/auth.jsx";

// Top bar for signed-in pages: logo, links allowed for the user's role, and Sign Out.
export default function AppHeader() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [signingOut, setSigningOut] = useState(false);

  async function handleSignOut() {
    setSigningOut(true);
    await logout();
    navigate("/login", { replace: true });
  }

  const linkClass = ({ isActive }) =>
    `text-sm font-semibold px-3 py-2 rounded-xl transition-colors ${
      isActive ? "bg-brand-primary text-white" : "text-brand-dark hover:bg-brand-surface"
    }`;

  return (
    <header className="bg-white/70 border-b border-brand-border sticky top-0 z-10 backdrop-blur">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between gap-4">
        <Link to="/" aria-label="LeafGuard AI home">
          <Logo />
        </Link>

        <nav className="flex items-center gap-1 sm:gap-2">
          <NavLink to="/" end className={linkClass}>
            Home
          </NavLink>
          {user?.role === "admin" && (
            <NavLink to="/admin/users" className={linkClass}>
              Users
            </NavLink>
          )}
          <div className="hidden sm:flex flex-col items-end leading-tight ml-3 mr-1">
            <span className="text-sm font-semibold">{user?.full_name}</span>
            <span className="text-xs text-brand-muted">{ROLE_LABELS[user?.role] ?? ""}</span>
          </div>
          <button
            type="button"
            onClick={handleSignOut}
            disabled={signingOut}
            className="text-sm font-semibold px-3 py-2 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface transition-colors disabled:opacity-60"
          >
            Sign Out
          </button>
        </nav>
      </div>
    </header>
  );
}
