import { useLanguage } from "../lib/i18n.jsx";

// Status label of a scan: "Waiting for analysis" until the model has looked at it.
export default function ScanStatus({ status }) {
  const { t } = useLanguage();
  const done = status === "analysed";
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border text-xs font-semibold px-2.5 py-1 ${done ? "bg-green-50 border-green-300 text-green-900" : "bg-amber-50 border-amber-200 text-amber-800"}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${done ? "bg-green-600" : "bg-amber-500"}`} aria-hidden="true" />
      {t(`scanStatus.${status}`)}
    </span>
  );
}
