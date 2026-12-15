import { useLanguage } from "../lib/i18n.jsx";

// Status label of a scan. Until the AI model is added (Sprint 3), every
// scan is "Waiting for analysis".
export default function ScanStatus({ status }) {
  const { t } = useLanguage();
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-50 border border-amber-200 text-amber-800 text-xs font-semibold px-2.5 py-1">
      <span className="h-1.5 w-1.5 rounded-full bg-amber-500" aria-hidden="true" />
      {t(`scanStatus.${status}`)}
    </span>
  );
}
