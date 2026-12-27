import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";
import { formatPhone } from "../lib/phone.js";

const buttonClass =
  "inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition";

// Home page for users (AS-03). Experts and admins have their own dashboards.
export default function HomePage() {
  const { user } = useAuth();
  const { t } = useLanguage();

  const details = [
    [t("home.name"), user.full_name],
    [t("home.email"), user.email, true],
    ...(user.phone ? [[t("home.phone"), formatPhone(user.phone), true]] : []),
    [t("home.accountType"), t(`roles.${user.role}`)],
    [t("home.language"), t(`languages.${user.preferred_language}`)],
  ];

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />

      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{t("home.title")}</h1>
        <p className="text-brand-muted mb-10">
          {t("home.signedInAs")} <span className="font-semibold text-brand-dark">{user.full_name}</span>
        </p>

        <section className="bg-brand-primary text-white rounded-2xl shadow-btn p-6 sm:p-8 mb-5 flex flex-col sm:flex-row sm:items-center justify-between gap-5">
          <div>
            <h2 className="font-bold text-xl sm:text-2xl mb-1">{t("home.scanTitle")}</h2>
            <p className="text-white/80 text-sm">{t("home.scanText")}</p>
          </div>
          <div className="flex flex-wrap gap-3 shrink-0">
            <Link to="/scan/new" className="inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-white text-brand-primary hover:bg-brand-cream transition">
              {t("home.scanButton")}
            </Link>
            <Link to="/scans" className="inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm border border-white/40 hover:bg-white/10 transition">
              {t("home.historyButton")}
            </Link>
          </div>
        </section>

        <div className="grid gap-5 md:grid-cols-2">
          <section className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6">
            <h2 className="font-bold text-lg mb-4">{t("home.account")}</h2>
            <dl className="space-y-3 mb-6">
              {details.map(([label, value, ltr]) => (
                <div key={label} className="flex justify-between gap-4 text-sm">
                  <dt className="text-brand-muted">{label}</dt>
                  <dd className="font-medium text-end break-all" dir={ltr ? "ltr" : undefined}>
                    {value}
                  </dd>
                </div>
              ))}
            </dl>
            <Link to="/profile" className={buttonClass}>
              {t("home.editProfile")}
            </Link>
          </section>

          <section className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6 flex flex-col">
            <h2 className="font-bold text-lg mb-2">{t("home.farmsTitle")}</h2>
            <p className="text-sm text-brand-muted mb-6 flex-1">{t("home.farmsText")}</p>
            <Link to="/farms" className={`${buttonClass} self-start`}>
              {t("home.farmsButton")}
            </Link>
          </section>

          <section className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6 flex flex-col">
            <h2 className="font-bold text-lg mb-2">{t("home.libraryTitle")}</h2>
            <p className="text-sm text-brand-muted mb-6 flex-1">{t("home.libraryText")}</p>
            <Link to="/diseases" className={`${buttonClass} self-start`}>
              {t("home.libraryButton")}
            </Link>
          </section>

          <section className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6 flex flex-col">
            <h2 className="font-bold text-lg mb-2">{t("home.modelTitle")}</h2>
            <p className="text-sm text-brand-muted mb-6 flex-1">{t("home.modelText")}</p>
            <Link to="/model-info" className={`${buttonClass} self-start`}>
              {t("home.modelButton")}
            </Link>
          </section>
        </div>
      </main>
    </div>
  );
}
