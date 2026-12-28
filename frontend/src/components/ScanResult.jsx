import { Link } from "react-router";

import { useLanguage } from "../lib/i18n.jsx";

const percent = (value) => Math.round(Number(value) * 100);
const button =
  "inline-flex items-center justify-center rounded-xl bg-brand-primary text-white text-sm font-bold px-4 py-2 hover:opacity-90 focus:outline-none focus:ring-2 focus:ring-brand-accent";

function Alternatives({ scan, skipFirst }) {
  const { t, language } = useLanguage();
  const list = (scan.top_predictions || []).slice(skipFirst ? 1 : 0);
  if (!list.length) return null;
  return (
    <div className="mt-4" data-testid="alternatives">
      <p className="text-sm font-bold mb-2">{t(skipFirst ? "result.otherPossibilities" : "result.bestGuesses")}</p>
      <ul className="space-y-2">
        {list.map((item) => (
          <li key={`${item.crop}-${item.disease}`} className="text-sm">
            <div className="flex justify-between gap-3">
              <span>{language === "ur" ? item.disease_ur : item.disease_en} <span className="text-brand-muted">· {language === "ur" ? item.crop_ur : item.crop_en}</span></span>
              <span className="font-semibold"><bdi>{percent(item.probability)}%</bdi></span>
            </div>
            <div className="h-1.5 rounded-full bg-brand-cream mt-1" aria-hidden="true">
              <div className="h-1.5 rounded-full bg-brand-muted" style={{ width: `${Math.max(2, percent(item.probability))}%` }} />
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

function Retake({ scan }) {
  const { t } = useLanguage();
  return (
    <Link to={scan.field ? `/scan/new?field=${scan.field}` : "/scan/new"} className={`${button} mt-4`}>
      {t("result.retake")}
    </Link>
  );
}

// The AI result of a scan (Sprint 3). Each status explains itself in plain words.
export default function ScanResult({ scan }) {
  const { t, language } = useLanguage();
  const cropName = (crop) => (crop ? (language === "ur" ? crop.name_ur : crop.name_en) : "");

  if (scan.status === "analysed") {
    const name = scan.is_healthy
      ? t("result.healthy")
      : language === "ur" ? scan.disease_detail?.name_ur : scan.disease_detail?.name_en;
    return (
      <div data-testid="scan-result">
        <p className={`text-2xl font-bold ${scan.is_healthy ? "text-green-800" : ""}`}>{name}</p>
        <p className="text-sm text-brand-muted mt-1">
          {cropName(scan.crop_detail)} · {t("result.confidence", { value: percent(scan.confidence) })}
        </p>
        <div className="h-2 rounded-full bg-brand-cream mt-2" aria-hidden="true">
          <div className="h-2 rounded-full bg-brand-primary" style={{ width: `${percent(scan.confidence)}%` }} />
        </div>
        {scan.crop_auto && <p className="text-sm mt-3">{t("result.cropAuto", { crop: cropName(scan.crop_detail) })}</p>}
        {scan.crop_mismatch && (
          <p className="text-sm mt-3 rounded-xl border border-amber-300 bg-amber-50 px-3 py-2" data-testid="crop-mismatch">
            {t("result.cropMismatch", { chosen: cropName(scan.crop_detail), found: cropName(scan.predicted_crop_detail) })}
          </p>
        )}
        <Alternatives scan={scan} skipFirst />
      </div>
    );
  }

  if (scan.status === "uncertain") {
    return (
      <div data-testid="scan-result">
        <p className="text-lg font-bold">{t("result.uncertainTitle")}</p>
        <p className="text-sm mt-1">{t("result.uncertainText")}</p>
        <Alternatives scan={scan} />
        <Retake scan={scan} />
      </div>
    );
  }

  if (scan.status === "not_leaf") {
    return (
      <div data-testid="scan-result">
        <p className="text-lg font-bold">{t("result.notLeafTitle")}</p>
        <p className="text-sm mt-1">{t("result.notLeafText")}</p>
        <Retake scan={scan} />
      </div>
    );
  }

  if (scan.status === "poor_quality") {
    return (
      <div data-testid="scan-result">
        <p className="text-lg font-bold">{t("result.poorTitle")}</p>
        <p className="text-sm mt-1">{t(`result.quality_${scan.quality_issue}`)}</p>
        <Retake scan={scan} />
      </div>
    );
  }

  if (scan.status === "unsupported") {
    return (
      <div data-testid="scan-result">
        <p className="text-lg font-bold">{t("result.unsupportedTitle")}</p>
        <p className="text-sm mt-1">
          {scan.crop_detail ? t("result.unsupportedCrop", { crop: cropName(scan.crop_detail) }) : t("result.unsupportedText")}
        </p>
        <Link to="/model-info" className="inline-block mt-3 text-sm font-bold text-brand-primary hover:underline">{t("scan.whatCanItDetect")}</Link>
      </div>
    );
  }

  return <p className="text-sm text-brand-muted">{t("scanDetail.waitingText")}</p>;
}
