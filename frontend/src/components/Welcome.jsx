import { Link } from "react-router";

import AppHeader from "./AppHeader.jsx";
import NavIcon from "./NavIcons.jsx";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// The clean start page for every role: the welcome line in the middle.
// Users also get the two ways to check a leaf; everything else is in the side panel.
export default function Welcome() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const first = (user.full_name || "").split(" ")[0];

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="min-h-[calc(100vh-3.5rem)] md:min-h-screen flex flex-col items-center justify-center px-4 sm:px-6 py-12 text-center">
        <h1 className="text-4xl sm:text-5xl font-bold tracking-tight mb-3" data-testid="welcome-title">{t("home.title")}</h1>
        <p className="text-brand-muted mb-10">{t("welcome.hello", { name: first })} · {t(`welcome.${user.role}`)}</p>
        {user.role === "user" && (
          <div className="flex flex-col sm:flex-row gap-3 w-full max-w-md" data-testid="welcome-actions">
            <Link to="/scan/new" className="flex-1 inline-flex items-center justify-center gap-2 py-4 px-5 rounded-2xl font-bold bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition">
              <NavIcon name="upload" /> {t("welcome.upload")}
            </Link>
            <Link to="/scan/new?mode=camera" className="flex-1 inline-flex items-center justify-center gap-2 py-4 px-5 rounded-2xl font-bold bg-white border border-brand-input-border hover:bg-brand-surface text-brand-dark transition">
              <NavIcon name="camera" /> {t("welcome.camera")}
            </Link>
          </div>
        )}
      </main>
    </div>
  );
}
