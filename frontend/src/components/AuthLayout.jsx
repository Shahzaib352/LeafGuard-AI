import { useNavigate } from "react-router";

import LanguageSwitch from "./LanguageSwitch.jsx";
import { useLanguage } from "../lib/i18n.jsx";

/**
 * Shared layout for sign-in style pages (register, login, verify email,
 * forgot password). Form on one side, farmer photo on the other.
 * The photo is hidden on phones. In Urdu the sides are mirrored.
 *
 * showBack: shows a back button in the top corner.
 */
export default function AuthLayout({ children, showBack = false }) {
  const navigate = useNavigate();
  const { t } = useLanguage();

  return (
    <main className="min-h-screen w-full flex flex-col lg:flex-row lg:items-start">
      {/* Form side */}
      <section className="w-full lg:w-1/2 min-h-screen flex flex-col justify-between p-6 sm:p-10 lg:p-16 bg-brand-cream">
        <div className="h-10 flex items-center justify-between">
          {showBack ? (
            <button
              type="button"
              onClick={() => navigate(-1)}
              aria-label={t("common.back")}
              className="w-10 h-10 rounded-full bg-white border border-brand-border shadow-sm flex items-center justify-center text-brand-primary hover:bg-brand-surface transition-colors focus:outline-none focus:ring-2 focus:ring-brand-primary"
            >
              <svg className="w-5 h-5 rtl:rotate-180" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 19.5L8.25 12l7.5-7.5" />
              </svg>
            </button>
          ) : (
            <span />
          )}
          <LanguageSwitch />
        </div>

        <div className="w-full max-w-[420px] mx-auto my-auto py-8">{children}</div>

        <footer className="text-center text-xs text-brand-muted">{t("common.footer")}</footer>
      </section>

      {/* Farmer photo (laptop and larger screens only) */}
      <section className="hidden lg:block lg:w-1/2 lg:sticky lg:top-0 lg:h-screen relative overflow-hidden bg-brand-primary">
        <img src="/images/farmer.jpg" alt={t("common.photoAlt")} className="absolute inset-0 w-full h-full object-cover" />
        <div className="absolute inset-0 bg-linear-to-r rtl:bg-linear-to-l from-black/20 via-transparent to-transparent pointer-events-none" />
        <div className="absolute bottom-8 end-8 bg-black/40 backdrop-blur-md border border-white/20 px-4 py-2 rounded-xl text-white/90 text-xs font-medium tracking-wide flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-brand-accent-light animate-pulse" />
          {t("common.badge")}
        </div>
      </section>
    </main>
  );
}
