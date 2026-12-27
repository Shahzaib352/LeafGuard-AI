import { useEffect, useState } from "react";
import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6 sm:p-7";

// ET-02: what the model can detect, its status and its known limits.
export default function ModelInfoPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [crops, setCrops] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [error, setError] = useState(null);
  const name = (item) => (language === "ur" ? item.name_ur : item.name_en);

  useEffect(() => {
    Promise.all([apiGet("/api/crops/"), apiGet("/api/diseases/")])
      .then(([cropList, diseaseList]) => {
        setCrops(cropList);
        setDiseases(diseaseList);
      })
      .catch(setError);
  }, []);

  const supported = crops?.filter((c) => diseases.some((d) => d.crop === c.id)) ?? [];
  const notYet = crops?.filter((c) => !diseases.some((d) => d.crop === c.id)) ?? [];

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight mb-2">{t("modelInfo.title")}</h1>
          <p className="text-brand-muted">{t("modelInfo.subtitle")}</p>
        </div>

        <section className={card}>
          <h2 className="font-bold text-lg mb-3">{t("modelInfo.statusTitle")}</h2>
          <dl className="grid sm:grid-cols-[180px_1fr] gap-x-4 gap-y-2 text-sm">
            <dt className="text-brand-muted">{t("modelInfo.version")}</dt>
            <dd className="font-semibold">{t("modelInfo.versionValue")}</dd>
            <dt className="text-brand-muted">{t("modelInfo.status")}</dt>
            <dd><span className="inline-block text-xs font-bold px-2.5 py-1 rounded-full border bg-amber-50 text-amber-900 border-amber-300">{t("modelInfo.statusValue")}</span></dd>
          </dl>
          <p className="text-sm text-brand-dark mt-4">{t("modelInfo.statusText")}</p>
        </section>

        <section className={card}>
          <h2 className="font-bold text-lg mb-1">{t("modelInfo.supportedTitle")}</h2>
          <p className="text-sm text-brand-muted mb-4">{t("modelInfo.supportedText")}</p>
          {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}
          {!crops && !error && <p className="text-sm text-brand-muted">{t("catalog.loading")}</p>}
          <div className="grid gap-4 sm:grid-cols-2" data-testid="supported-list">
            {supported.map((crop) => (
              <div key={crop.id} className="rounded-2xl border border-brand-input-border p-4">
                <h3 className="font-bold mb-2">{name(crop)}</h3>
                <ul className="list-disc ps-5 text-sm space-y-1">
                  {diseases.filter((d) => d.crop === crop.id).map((d) => <li key={d.id}>{name(d)}</li>)}
                  <li className="text-brand-muted">{t("modelInfo.healthy")}</li>
                </ul>
              </div>
            ))}
          </div>
          {notYet.length > 0 && (
            <p className="text-sm text-brand-muted mt-4">
              {t("modelInfo.notYet", { crops: notYet.map(name).join(language === "ur" ? "، " : ", ") })}
            </p>
          )}
        </section>

        <section className={card}>
          <h2 className="font-bold text-lg mb-3">{t("modelInfo.limitsTitle")}</h2>
          <ul className="list-disc ps-5 text-sm space-y-2">
            {t("modelInfo.limits").split("|").map((line) => <li key={line}>{line}</li>)}
          </ul>
        </section>

        <section className={card}>
          <h2 className="font-bold text-lg mb-2">{t("modelInfo.dataTitle")}</h2>
          <p className="text-sm text-brand-dark mb-3">{t("modelInfo.dataText")}</p>
          <Link to="/profile" className="text-sm font-bold text-brand-primary hover:underline">{t("modelInfo.dataLink")}</Link>
        </section>
      </main>
    </div>
  );
}
