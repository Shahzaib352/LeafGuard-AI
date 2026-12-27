import { useEffect, useState } from "react";
import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { pick } from "../lib/knowledge.js";

// DD-09: the Disease Library - every supported disease, grouped by crop.
export default function DiseaseLibraryPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [crops, setCrops] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([apiGet("/api/crops/"), apiGet("/api/diseases/")])
      .then(([cropList, diseaseList]) => {
        setCrops(cropList);
        setDiseases(diseaseList);
      })
      .catch(setError);
  }, []);

  const withDiseases = crops?.filter((c) => diseases.some((d) => d.crop === c.id)) ?? [];

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl font-bold tracking-tight mb-2">{t("knowledge.libraryTitle")}</h1>
        <p className="text-brand-muted mb-8">{t("knowledge.librarySubtitle")}</p>
        {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}
        {!crops && !error && <p className="text-brand-muted">{t("catalog.loading")}</p>}
        <div className="grid gap-5 sm:grid-cols-2" data-testid="library">
          {withDiseases.map((crop) => (
            <section key={crop.id} className="bg-white border border-brand-input-border rounded-2xl shadow-input p-5">
              <h2 className="font-bold text-lg mb-3">{pick(crop, "name", language)}</h2>
              <ul className="space-y-1">
                {diseases.filter((d) => d.crop === crop.id).map((d) => (
                  <li key={d.id}>
                    <Link to={`/diseases/${d.id}`} className="block rounded-xl px-3 py-2 -mx-3 font-semibold text-brand-primary hover:bg-brand-cream">
                      {pick(d, "name", language)}
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      </main>
    </div>
  );
}
