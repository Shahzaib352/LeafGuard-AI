import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6";

// The expert's home page. The review queue is added in the expert review stories.
export default function ExpertDashboardPage() {
  const { user } = useAuth();
  const { t } = useLanguage();

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{t("home.title")}</h1>
        <p className="text-brand-muted mb-10">
          {t("expertDash.subtitle")} · {t("home.signedInAs")}{" "}
          <span className="font-semibold text-brand-dark">{user.full_name}</span>
        </p>

        <div className="grid gap-5 md:grid-cols-2">
          <section className={card}>
            <h2 className="font-bold text-lg mb-2">{t("expertDash.queueTitle")}</h2>
            <p className="text-sm text-brand-muted">{t("expertDash.queueText")}</p>
          </section>
          <section className={card}>
            <h2 className="font-bold text-lg mb-4">{t("home.account")}</h2>
            <dl className="space-y-3 mb-6 text-sm">
              <div className="flex justify-between gap-4">
                <dt className="text-brand-muted">{t("home.email")}</dt>
                <dd className="font-medium" dir="ltr">{user.email}</dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-brand-muted">{t("home.accountType")}</dt>
                <dd className="font-medium">{t(`roles.${user.role}`)}</dd>
              </div>
            </dl>
            <Link
              to="/profile"
              className="inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition"
            >
              {t("home.editProfile")}
            </Link>
          </section>
        </div>
      </main>
    </div>
  );
}
