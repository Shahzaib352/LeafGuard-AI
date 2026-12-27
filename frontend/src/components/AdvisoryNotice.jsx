import { useLanguage } from "../lib/i18n.jsx";

// ET-07: shown with every AI diagnosis and every piece of advice.
export default function AdvisoryNotice({ className = "" }) {
  const { t } = useLanguage();
  return (
    <aside role="note" data-testid="advisory-notice" className={`flex gap-3 rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-950 ${className}`}>
      <svg viewBox="0 0 24 24" className="h-5 w-5 shrink-0 mt-0.5" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
        <circle cx="12" cy="12" r="10" /><path d="M12 8v5M12 16.5v.5" strokeLinecap="round" />
      </svg>
      <div>
        <p className="font-bold">{t("advisory.title")}</p>
        <p>{t("advisory.text")}</p>
      </div>
    </aside>
  );
}
