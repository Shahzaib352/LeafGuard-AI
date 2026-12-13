import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";
import { formatPhone } from "../lib/phone.js";

const buttonClass =
  "inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition";

// First page after signing in (AS-03). The full dashboard comes in a later story.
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

          {user.role === "admin" && (
            <section className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6">
              <h2 className="font-bold text-lg mb-2">{t("home.adminTitle")}</h2>
              <p className="text-sm text-brand-muted mb-5">{t("home.adminText")}</p>
              <Link to="/admin/users" className={buttonClass}>
                {t("home.adminButton")}
              </Link>
            </section>
          )}
        </div>
      </main>
    </div>
  );
}
