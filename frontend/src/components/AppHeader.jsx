import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router";

import LanguageSwitch from "./LanguageSwitch.jsx";
import NotificationBell from "./NotificationBell.jsx";
import Logo from "./Logo.jsx";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// Links in the top bar for each role.
const LINKS = {
  user: [["/", "nav.home"], ["/scan/new", "nav.newScan"], ["/scans", "nav.scans"], ["/farms", "nav.farms"], ["/profile", "nav.profile"]],
  expert: [["/", "nav.dashboard"], ["/profile", "nav.profile"]],
  admin: [["/", "nav.dashboard"], ["/admin/users", "nav.users"], ["/admin/experts", "nav.experts"], ["/admin/crops", "nav.catalog"], ["/admin/model", "nav.aiModel"], ["/admin/audit", "nav.audit"], ["/profile", "nav.profile"]],
};

// Top bar for signed-in pages: logo, links allowed for the user's role,
// language switch and Sign Out.
export default function AppHeader() {
  const { user, logout } = useAuth();
  const { t } = useLanguage();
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
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-3">
        <Link to="/" aria-label={t("common.homeLink")}>
          <Logo />
        </Link>

        <nav className="flex flex-wrap items-center gap-1 sm:gap-2">
          {(LINKS[user?.role] || LINKS.user).map(([to, key]) => (
            <NavLink key={to} to={to} end={to === "/"} className={linkClass}>
              {t(key)}
            </NavLink>
          ))}
          <div className="hidden md:flex flex-col items-end leading-tight ms-3 me-1">
            <span className="text-sm font-semibold">{user?.full_name}</span>
            <span className="text-xs text-brand-muted">{user ? t(`roles.${user.role}`) : ""}</span>
          </div>
          {user?.role === "user" && <NotificationBell />}
          <LanguageSwitch />
          <button
            type="button"
            onClick={handleSignOut}
            disabled={signingOut}
            className="text-sm font-semibold px-3 py-2 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface transition-colors disabled:opacity-60"
          >
            {t("common.signOut")}
          </button>
        </nav>
      </div>
    </header>
  );
}
