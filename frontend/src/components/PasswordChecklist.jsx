import { CheckIcon } from "./icons.jsx";
import { useLanguage } from "../lib/i18n.jsx";
import { PASSWORD_RULES } from "../lib/passwordRules.js";

// Live list of the password rules; each one gets a green tick when it is met.
// Used on the registration (AS-01), reset password (AS-04) and profile (AS-05) pages.
export default function PasswordChecklist({ password }) {
  const { t } = useLanguage();

  return (
    <ul className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-1.5" aria-label={t("passwordRules.title")}>
      {PASSWORD_RULES.map((rule) => {
        const met = rule.test(password);
        return (
          <li key={rule.id} className={`flex items-center gap-2 text-xs ${met ? "text-brand-primary" : "text-brand-muted"}`}>
            <span
              className={`w-4 h-4 rounded-full flex items-center justify-center shrink-0 ${
                met ? "bg-brand-accent text-white" : "border border-brand-border bg-white"
              }`}
            >
              {met && <CheckIcon className="w-3 h-3" />}
            </span>
            {t(`passwordRules.${rule.id}`)}
            <span className="sr-only">{met ? t("passwordRules.done") : t("passwordRules.notYet")}</span>
          </li>
        );
      })}
    </ul>
  );
}
