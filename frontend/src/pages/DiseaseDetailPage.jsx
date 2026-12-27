import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import AdvisoryNotice from "../components/AdvisoryNotice.jsx";
import AppHeader from "../components/AppHeader.jsx";
import { BackIcon } from "../components/FarmIcons.jsx";
import SafetyNotice from "../components/SafetyNotice.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { pick } from "../lib/knowledge.js";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6 sm:p-7";

function AdviceList({ items, language }) {
  const { t } = useLanguage();
  return (
    <ol className="space-y-3">
      {items.map((item, index) => (
        <li key={item.id} className="flex gap-3" data-chemical={item.mentions_chemical ? "yes" : "no"}>
          <span className="h-6 w-6 shrink-0 rounded-full bg-brand-cream border border-brand-input-border text-xs font-bold flex items-center justify-center">{index + 1}</span>
          <div className="text-sm">
            <p>
              {pick(item, "text", language)}
              {item.mentions_chemical && <span className="ms-2 inline-block text-[11px] font-bold px-1.5 py-0.5 rounded border border-amber-300 bg-amber-50 text-amber-900 align-middle">{t("knowledge.chemical")}</span>}
            </p>
            <a href={item.source.url} target="_blank" rel="noreferrer" className="text-xs text-brand-muted hover:underline">
              {t("knowledge.source")}: <bdi>{item.source.publisher}</bdi>
            </a>
          </div>
        </li>
      ))}
    </ol>
  );
}

// DD-09 and AA-01: description, symptoms, treatment and prevention of one disease, with sources.
export default function DiseaseDetailPage() {
  const { diseaseId } = useParams();
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [disease, setDisease] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    setDisease(null);
    apiGet(`/api/diseases/${diseaseId}/`).then(setDisease).catch(setError);
  }, [diseaseId]);

  useEffect(() => {
    // Opened from a scan result with #advice: go straight to the advice.
    if (disease && window.location.hash === "#advice") document.getElementById("advice")?.scrollIntoView();
  }, [disease]);

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-6">
        <Link to="/diseases" className="inline-flex items-center gap-2 text-sm font-semibold text-brand-primary hover:underline">
          <BackIcon /> {t("knowledge.libraryTitle")}
        </Link>
        {error && <StatusMessage tone="error">{error.status === 404 ? t("knowledge.notFound") : friendlyError(error, i18n)}</StatusMessage>}
        {!disease && !error && <p className="text-brand-muted">{t("catalog.loading")}</p>}
        {disease && (
          <>
            <div>
              <p className="text-sm font-semibold text-brand-muted mb-1">{pick(disease.crop, "name", language)}</p>
              <h1 className="text-3xl font-bold tracking-tight mb-3">{pick(disease, "name", language)}</h1>
              <p className="text-brand-dark" data-testid="description">{pick(disease, "description", language)}</p>
            </div>

            <section className={card}>
              <h2 className="font-bold text-lg mb-3">{t("knowledge.symptoms")}</h2>
              <ul className="list-disc ps-5 text-sm space-y-2" data-testid="symptoms">
                {disease[`symptoms_${language === "ur" ? "ur" : "en"}`].map((line) => <li key={line}>{line}</li>)}
              </ul>
            </section>

            <section id="advice" className={`${card} space-y-6 scroll-mt-24`}>
              <h2 className="font-bold text-lg">{t("knowledge.adviceTitle")}</h2>
              {disease.has_chemical_advice && <SafetyNotice />}
              <div>
                <h3 className="font-bold mb-3">{t("knowledge.treatment")}</h3>
                <AdviceList items={disease.treatment} language={language} />
              </div>
              <div>
                <h3 className="font-bold mb-3">{t("knowledge.prevention")}</h3>
                <AdviceList items={disease.prevention} language={language} />
              </div>
            </section>

            <section className={card}>
              <h2 className="font-bold text-lg mb-3">{t("knowledge.sources")}</h2>
              <ul className="text-sm space-y-2" data-testid="sources">
                {disease.sources.map((s) => (
                  <li key={s.id}>
                    <a href={s.url} target="_blank" rel="noreferrer" className="font-semibold text-brand-primary hover:underline"><bdi>{s.title}</bdi></a>
                    <span className="text-brand-muted"> · <bdi>{s.publisher}</bdi></span>
                  </li>
                ))}
              </ul>
            </section>
            <AdvisoryNotice />
          </>
        )}
      </main>
    </div>
  );
}
