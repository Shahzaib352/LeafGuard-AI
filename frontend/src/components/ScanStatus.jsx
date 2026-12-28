import { useLanguage } from "../lib/i18n.jsx";

const STYLES = {
  analysed: ["bg-green-50 border-green-300 text-green-900", "bg-green-600"],
  pending: ["bg-amber-50 border-amber-200 text-amber-800", "bg-amber-500"],
  uncertain: ["bg-amber-50 border-amber-300 text-amber-900", "bg-amber-500"],
  other: ["bg-gray-100 border-gray-300 text-gray-700", "bg-gray-500"],
};

// Status label of a scan: "Waiting for analysis" until the model has looked at it.
export default function ScanStatus({ status }) {
  const { t } = useLanguage();
  const style = STYLES[status] || STYLES.other;
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border text-xs font-semibold px-2.5 py-1 ${style[0]}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${style[1]}`} aria-hidden="true" />
      {t(`scanStatus.${status}`)}
    </span>
  );
}
