import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// Button that switches between English and Urdu (AS-05).
// For a signed-in user the choice is also saved to their profile.
export default function LanguageSwitch({ className = "" }) {
  const { language, setLanguage, t } = useLanguage();
  const { user, saveProfile } = useAuth();
  const next = language === "ur" ? "en" : "ur";

  async function handleClick() {
    setLanguage(next);
    if (user) {
      try {
        await saveProfile({ preferred_language: next });
      } catch {
        // the page language still changes; it will be saved next time
      }
    }
  }

  return (
    <button
      type="button"
      onClick={handleClick}
      aria-label={t("common.changeLanguage")}
      className={`text-sm font-semibold px-3 py-1.5 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface text-brand-dark transition-colors ${className}`}
    >
      <span lang={next}>{next === "ur" ? "اردو" : "English"}</span>
    </button>
  );
}
