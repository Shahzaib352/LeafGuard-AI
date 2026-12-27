import { useLanguage } from "../lib/i18n.jsx";

// ET-07: one short line shown with every AI result and every piece of advice.
export default function AdvisoryNotice({ className = "" }) {
  const { t } = useLanguage();
  return (
    <p role="note" data-testid="advisory-notice" className={`flex items-start gap-2 text-xs text-brand-muted ${className}`}>
      <svg viewBox="0 0 24 24" className="h-4 w-4 shrink-0" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
        <circle cx="12" cy="12" r="10" /><path d="M12 8v5M12 16.5v.5" strokeLinecap="round" />
      </svg>
      <span>{t("advisory.text")}</span>
    </p>
  );
}
