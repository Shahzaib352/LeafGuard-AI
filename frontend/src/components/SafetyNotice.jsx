import { useLanguage } from "../lib/i18n.jsx";

// AA-10: shown wherever advice mentions a chemical treatment.
export default function SafetyNotice({ className = "" }) {
  const { t } = useLanguage();
  return (
    <p role="note" data-testid="safety-notice" className={`flex items-start gap-2 rounded-xl border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-950 ${className}`}>
      <svg viewBox="0 0 24 24" className="h-4 w-4 shrink-0 mt-0.5" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
        <path d="M12 3 2 20h20L12 3z" strokeLinejoin="round" /><path d="M12 10v4M12 17v.5" strokeLinecap="round" />
      </svg>
      <span>{t("knowledge.safety")}</span>
    </p>
  );
}
