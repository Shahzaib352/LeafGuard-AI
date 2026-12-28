import { useEffect, useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router";

import LanguageSwitch from "./LanguageSwitch.jsx";
import Logo from "./Logo.jsx";
import NavIcon from "./NavIcons.jsx";
import NotificationBell from "./NotificationBell.jsx";
import { apiGet } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// Links in the side panel for each role.
const LINKS = {
  user: [["/", "nav.home", "home"], ["/scan/new", "nav.newScan", "camera"], ["/scans", "nav.scans", "scans"], ["/farms", "nav.farms", "farm"],
    ["/diseases", "nav.library", "book"], ["/model-info", "nav.about", "info"], ["/profile", "nav.profile", "user"]],
  expert: [["/", "nav.home", "home"], ["/expert/cases", "nav.cases", "inbox"], ["/diseases", "nav.library", "book"], ["/profile", "nav.profile", "user"]],
  admin: [["/", "nav.home", "home"], ["/admin/users", "nav.users", "users"], ["/admin/experts", "nav.experts", "expert"], ["/admin/crops", "nav.catalog", "leaf"],
    ["/admin/model", "nav.aiModel", "chip"], ["/admin/audit", "nav.audit", "list"], ["/profile", "nav.profile", "user"]],
};

const STORE_KEY = "leafguard.panel";
const desktop = () => typeof window !== "undefined" && window.matchMedia("(min-width: 768px)").matches;
function savedOpen() {
  try { return localStorage.getItem(STORE_KEY) !== "closed"; } catch { return true; }
}

// Recent scans in the panel (users only), like "Recents" in chat apps.
function RecentScans({ onOpen }) {
  const { t, language } = useLanguage();
  const { pathname } = useLocation();
  const [scans, setScans] = useState([]);
  useEffect(() => {
    apiGet("/api/scans/?page_size=5").then((d) => setScans((d.results || d).slice(0, 5))).catch(() => setScans([]));
  }, [pathname]);
  if (!scans.length) return null;
  const label = (s) => {
    if (s.status === "analysed") return s.is_healthy ? t("result.healthy") : s.disease_detail ? (language === "ur" ? s.disease_detail.name_ur : s.disease_detail.name_en) : t("scanStatus.analysed");
    return t(`scanStatus.${s.status}`);
  };
  return (
    <div className="mt-6" data-testid="recent-scans">
      <p className="px-3 text-xs font-semibold text-brand-muted mb-1">{t("nav.recent")}</p>
      {scans.map((s) => (
        <NavLink key={s.id} to={`/scans/${s.id}`} onClick={onOpen}
          className={({ isActive }) => `flex items-center gap-2 px-3 py-1.5 rounded-xl text-sm ${isActive ? "bg-brand-input-border" : "hover:bg-brand-surface"}`}>
          <span className="truncate">{label(s)}</span>
          <span className="ms-auto text-xs text-brand-muted shrink-0"><bdi>{new Date(s.created_at).toLocaleDateString("en-GB", { day: "numeric", month: "short" })}</bdi></span>
        </NavLink>
      ))}
    </div>
  );
}

// Side panel for signed-in pages (replaces the old top bar). It opens and
// closes on computers and slides over the page on phones.
export default function AppHeader() {
  const { user, logout } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();
  const [open, setOpen] = useState(() => (desktop() ? savedOpen() : false));
  const [signingOut, setSigningOut] = useState(false);

  useEffect(() => {
    document.documentElement.dataset.panel = open ? "open" : "closed";
    if (desktop()) { try { localStorage.setItem(STORE_KEY, open ? "open" : "closed"); } catch { /* not saved */ } }
  }, [open]);
  useEffect(() => () => { delete document.documentElement.dataset.panel; }, []);

  const closeOnPhone = () => { if (!desktop()) setOpen(false); };

  async function handleSignOut() {
    setSigningOut(true);
    await logout();
    navigate("/login", { replace: true });
  }

  const linkClass = ({ isActive }) =>
    `flex items-center gap-3 px-3 py-2 rounded-xl text-sm font-semibold transition-colors ${
      isActive ? "bg-brand-primary text-white" : "text-brand-dark hover:bg-brand-surface"
    }`;

  return (
    <>
      {/* Bar with the open button: always on phones, and on computers while the panel is closed */}
      <div className={`fixed top-0 inset-x-0 z-20 h-14 flex items-center gap-3 px-4 bg-white/80 backdrop-blur border-b border-brand-border md:border-0 md:bg-transparent md:backdrop-blur-none md:inset-x-auto ${open ? "md:hidden" : ""}`}>
        <button type="button" onClick={() => setOpen(true)} aria-label={t("nav.openPanel")} aria-expanded={open}
          className="p-2 rounded-xl hover:bg-brand-surface md:bg-white md:border md:border-brand-input-border" data-testid="panel-open">
          <NavIcon name="panel" className="h-5 w-5 hidden md:block" /><NavIcon name="menu" className="h-5 w-5 md:hidden" />
        </button>
        <Link to="/" aria-label={t("common.homeLink")} className="md:hidden"><Logo /></Link>
      </div>

      {open && <div className="fixed inset-0 bg-black/30 z-30 md:hidden" onClick={() => setOpen(false)} aria-hidden="true" />}

      <aside data-app-panel aria-label={t("nav.panel")}
        className={`fixed top-0 bottom-0 start-0 z-40 w-64 bg-[#f3f1e6] border-e border-brand-border flex flex-col transition-transform duration-200 ${
          open ? "translate-x-0" : "ltr:-translate-x-full rtl:translate-x-full"}`}>
        <div className="flex items-center justify-between px-4 h-16 shrink-0">
          <Link to="/" aria-label={t("common.homeLink")} onClick={closeOnPhone}><Logo /></Link>
          <button type="button" onClick={() => setOpen(false)} aria-label={t("nav.closePanel")} className="p-2 rounded-xl hover:bg-brand-surface text-brand-muted" data-testid="panel-close">
            <NavIcon name="panel" className="h-5 w-5 hidden md:block" /><NavIcon name="close" className="h-5 w-5 md:hidden" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 pb-4">
          <div className="space-y-1">
            {(LINKS[user?.role] || LINKS.user).map(([to, key, icon]) => (
              <NavLink key={to} to={to} end={to === "/" || to === "/scans"} className={linkClass} onClick={closeOnPhone}>
                <NavIcon name={icon} /> {t(key)}
              </NavLink>
            ))}
          </div>
          {user?.role === "user" && <RecentScans onOpen={closeOnPhone} />}
        </nav>

        <div className="border-t border-brand-border p-3 shrink-0 space-y-3">
          <div className="flex items-center gap-2">
            <span className="h-9 w-9 shrink-0 rounded-full bg-brand-primary text-white flex items-center justify-center text-sm font-bold" aria-hidden="true">
              {(user?.full_name || "?").split(" ").map((w) => w[0]).slice(0, 2).join("").toUpperCase()}
            </span>
            <div className="min-w-0 leading-tight">
              <p className="text-sm font-semibold truncate">{user?.full_name}</p>
              <p className="text-xs text-brand-muted">{user ? t(`roles.${user.role}`) : ""}</p>
            </div>
            {user?.role === "user" && <div className="ms-auto"><NotificationBell /></div>}
          </div>
          <div className="flex items-center gap-2">
            <LanguageSwitch />
            <button type="button" onClick={handleSignOut} disabled={signingOut}
              className="ms-auto flex items-center gap-1.5 text-sm font-semibold px-3 py-1.5 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface disabled:opacity-60">
              <NavIcon name="logout" className="h-4 w-4" /> {t("common.signOut")}
            </button>
          </div>
        </div>
      </aside>
    </>
  );
}
