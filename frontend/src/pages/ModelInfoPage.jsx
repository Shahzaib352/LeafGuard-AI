import { useEffect, useState } from "react";
import { Link } from "react-router";

import AdvisoryNotice from "../components/AdvisoryNotice.jsx";
import AppHeader from "../components/AppHeader.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { modelLabel } from "../lib/model.js";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6 sm:p-7";

export function ComingSoon() {
  const { t } = useLanguage();
  return (
    <span className="inline-block align-middle text-[11px] font-bold uppercase tracking-wide px-2 py-0.5 rounded-full bg-brand-cream border border-brand-input-border text-brand-muted">
      {t("modelInfo.comingSoon")}
    </span>
  );
}

// ET-02: what users see about the model - its name and version, what it supports, and tips.
export default function ModelInfoPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [model, setModel] = useState(null);
  const [crops, setCrops] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [error, setError] = useState(null);
  const name = (item) => (language === "ur" ? item.name_ur : item.name_en);

  useEffect(() => {
    Promise.all([apiGet("/api/model/"), apiGet("/api/crops/"), apiGet("/api/diseases/")])
      .then(([info, cropList, diseaseList]) => {
        setModel(info);
        setCrops(cropList);
        setDiseases(diseaseList);
      })
      .catch(setError);
  }, []);

  const supported = crops?.filter((c) => diseases.some((d) => d.crop === c.id)) ?? [];
  // Before the first release, the planned model is shown with "Coming soon".
  const shown = model?.current ?? model?.upcoming;
  const next = model?.current ? model.upcoming : null;

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight mb-2">{t("modelInfo.title")}</h1>
          <p className="text-brand-muted">{t("modelInfo.subtitle")}</p>
        </div>
        {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}

        {model && (
          <section className={card} data-testid="model-card">
            <p className="text-sm text-brand-muted mb-1">{t("modelInfo.model")}</p>
            <p className="text-2xl font-bold" dir="ltr">
              {shown ? modelLabel(shown) : "–"} {!model.current && shown && <ComingSoon />}
            </p>
            {next && (
              <p className="text-sm text-brand-muted mt-2" dir="ltr">{modelLabel(next)} <ComingSoon /></p>
            )}
          </section>
        )}

        <section className={card}>
          <h2 className="font-bold text-lg mb-4">{t("modelInfo.supportedTitle")}</h2>
          {!crops && !error && <p className="text-sm text-brand-muted">{t("catalog.loading")}</p>}
          <div className="grid gap-4 sm:grid-cols-2" data-testid="supported-list">
            {supported.map((crop) => (
              <div key={crop.id} className="rounded-2xl border border-brand-input-border p-4">
                <h3 className="font-bold mb-2">{name(crop)}</h3>
                <ul className="list-disc ps-5 text-sm space-y-1">
                  {diseases.filter((d) => d.crop === crop.id).map((d) => (
                    <li key={d.id}><Link to={`/diseases/${d.id}`} className="hover:underline">{name(d)}</Link></li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>

        <section className={card}>
          <h2 className="font-bold text-lg mb-3">{t("modelInfo.tipsTitle")}</h2>
          <ul className="list-disc ps-5 text-sm space-y-2">
            {t("modelInfo.tips").split("|").map((line) => <li key={line}>{line}</li>)}
          </ul>
        </section>

        <AdvisoryNotice />
      </main>
    </div>
  );
}
