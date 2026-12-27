import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import AdvisoryNotice from "../components/AdvisoryNotice.jsx";
import AppHeader from "../components/AppHeader.jsx";
import { BackIcon } from "../components/FarmIcons.jsx";
import ScanStatus from "../components/ScanStatus.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { cropName } from "../lib/farms.js";
import { formatDate } from "../lib/format.js";
import { useLanguage } from "../lib/i18n.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-5 sm:p-6";
const LEVELS = ["healthy", "low", "medium", "high"];

// Each severity has its own shape and label, so the chart does not rely on colour alone.
function Marker({ level, x, y }) {
  const common = { stroke: "#173E23", strokeWidth: 2 };
  if (level === "healthy") return <circle cx={x} cy={y} r={7} fill="#ffffff" {...common} />;
  if (level === "low") return <polygon points={`${x},${y - 8} ${x + 8},${y + 6} ${x - 8},${y + 6}`} fill="#E8F3E4" {...common} />;
  if (level === "medium") return <rect x={x - 7} y={y - 7} width={14} height={14} fill="#FDE68A" {...common} />;
  return <polygon points={`${x},${y - 9} ${x + 9},${y} ${x},${y + 9} ${x - 9},${y}`} fill="#B91C1C" {...common} />;
}

// FM-05: severity over time for one field.
function SeverityChart({ points }) {
  const { t } = useLanguage();
  const width = Math.max(560, points.length * 90 + 140);
  const height = 260;
  const left = 110, right = 60, top = 30, bottom = 50;
  const x = (i) => left + (points.length === 1 ? (width - left - right) / 2 : (i * (width - left - right)) / (points.length - 1));
  const y = (level) => top + ((3 - LEVELS.indexOf(level)) * (height - top - bottom)) / 3;
  const description = points.map((p) => `${formatDate(p.created_at)}: ${t(`severity.${p.severity}`)}`).join("; ");

  return (
    <div className="overflow-x-auto" dir="ltr">
      <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height} role="img" aria-label={`${t("timeline.chartTitle")}. ${description}`} data-testid="severity-chart">
        {LEVELS.map((level) => (
          <g key={level}>
            <line x1={left} x2={width - right} y1={y(level)} y2={y(level)} stroke="#E3E0D1" strokeDasharray="4 4" />
            <text x={left - 12} y={y(level) + 4} textAnchor="end" fontSize="13" fill="#627063">{t(`severity.${level}`)}</text>
          </g>
        ))}
        <polyline fill="none" stroke="#173E23" strokeWidth="2" points={points.map((p, i) => `${x(i)},${y(p.severity)}`).join(" ")} />
        {points.map((p, i) => (
          <g key={p.id}>
            <Marker level={p.severity} x={x(i)} y={y(p.severity)} />
            <text x={x(i)} y={y(p.severity) - 14} textAnchor="middle" fontSize="12" fontWeight="700" fill="#122619">{t(`severity.${p.severity}`)}</text>
            <text x={x(i)} y={height - bottom + 24} textAnchor="middle" fontSize="12" fill="#627063">{formatDate(p.created_at)}</text>
          </g>
        ))}
      </svg>
    </div>
  );
}

export default function FieldTimelinePage() {
  const { fieldId } = useParams();
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    apiGet(`/api/fields/${fieldId}/timeline/`).then(setData).catch(setError);
  }, [fieldId]);

  const rated = data?.scans.filter((s) => s.status === "analysed" && s.severity) ?? [];
  const diseaseName = (s) => (s.disease_detail ? (language === "ur" ? s.disease_detail.name_ur : s.disease_detail.name_en) : "–");

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-6">
        {error && <StatusMessage tone="error">{error.status === 404 ? t("timeline.notFound") : friendlyError(error, i18n)}</StatusMessage>}
        {!data && !error && <p className="text-brand-muted">{t("farms.loading")}</p>}
        {data && (
          <>
            <div>
              <Link to={`/farms/${data.field.farm_id}`} className="inline-flex items-center gap-2 text-sm font-semibold text-brand-primary hover:underline mb-4">
                <BackIcon /> {data.field.farm_name}
              </Link>
              <h1 className="text-3xl font-bold tracking-tight mb-1">{t("timeline.title", { field: data.field.name })}</h1>
              <p className="text-brand-muted">
                {cropName(data.field.crop, language)} · {t("timeline.scanCount", { count: data.scans.length })}
              </p>
            </div>

            <section className={card}>
              <h2 className="font-bold text-lg mb-1">{t("timeline.chartTitle")}</h2>
              <p className="text-sm text-brand-muted mb-4">{t("timeline.chartText")}</p>
              {rated.length > 0 ? <SeverityChart points={rated} /> : (
                <p className="text-sm rounded-2xl bg-brand-cream p-4" data-testid="chart-empty">{t("timeline.noResults")}</p>
              )}
            </section>

            <section className={card}>
              <h2 className="font-bold text-lg mb-4">{t("timeline.listTitle")}</h2>
              {data.scans.length === 0 ? (
                <div className="text-sm">
                  <p className="mb-3">{t("timeline.empty")}</p>
                  <Link to={`/scan/new?field=${data.field.id}`} className="font-bold text-brand-primary hover:underline">+ {t("nav.newScan")}</Link>
                </div>
              ) : (
                <ol className="relative border-s-2 border-brand-input-border ms-2 space-y-5" data-testid="timeline-list">
                  {data.scans.map((scan) => (
                    <li key={scan.id} className="ps-5 relative">
                      <span className="absolute -start-[7px] top-1.5 h-3 w-3 rounded-full bg-brand-primary" aria-hidden="true" />
                      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                        <span className="font-semibold"><bdi>{formatDate(scan.created_at)}</bdi></span>
                        <ScanStatus status={scan.status} />
                      </div>
                      <p className="text-sm mt-1">
                        {t("scanDetail.disease")}: <span className="font-semibold">{diseaseName(scan)}</span>
                        {" · "}{t("scanDetail.severity")}: <span className="font-semibold">{scan.severity ? t(`severity.${scan.severity}`) : "–"}</span>
                      </p>
                      <Link to={`/scans/${scan.id}`} className="text-sm font-bold text-brand-primary hover:underline">{t("timeline.openScan")}</Link>
                    </li>
                  ))}
                </ol>
              )}
            </section>
            <AdvisoryNotice />
          </>
        )}
      </main>
    </div>
  );
}
