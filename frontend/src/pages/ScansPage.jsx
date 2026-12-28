import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import Pager from "../components/Pager.jsx";
import ScanStatus from "../components/ScanStatus.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet, mediaUrl } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { cropName } from "../lib/farms.js";
import { formatDate } from "../lib/format.js";
import { useLanguage } from "../lib/i18n.jsx";
import { selectClass } from "./AdminUsersPage.jsx";

const buttonClass =
  "inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition";
const PAGE_SIZE = 12;
const FILTERS = ["field", "crop", "disease", "date_from", "date_to"];

// Scan history: all scans, one field's scans, or scans without a field
// (the "general history" of FM-03).
export default function ScansPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [params, setParams] = useSearchParams();
  // FM-04: every filter lives in the address, so a filtered list can be reloaded or shared.
  const filters = Object.fromEntries(FILTERS.map((key) => [key, params.get(key) ?? ""]));
  const filter = filters.field;
  const filtered = FILTERS.some((key) => filters[key]);
  const page = Number(params.get("page") ?? 1);
  const [data, setData] = useState(null);
  const [fields, setFields] = useState([]);
  const [crops, setCrops] = useState([]);
  const [diseases, setDiseases] = useState([]);
  const [error, setError] = useState(null);
  const queryKey = params.toString();

  useEffect(() => {
    apiGet("/api/fields/").then(setFields).catch(() => setFields([]));
    apiGet("/api/crops/").then(setCrops).catch(() => setCrops([]));
    apiGet("/api/diseases/").then(setDiseases).catch(() => setDiseases([]));
  }, []);

  useEffect(() => {
    setData(null);
    setError(null);
    const query = new URLSearchParams(queryKey);
    if (!query.get("page")) query.set("page", "1");
    apiGet(`/api/scans/?${query}`).then(setData).catch(setError);
  }, [queryKey]);

  function update(next) {
    const merged = { ...filters, page: String(page), ...next };
    if ("crop" in next && next.crop !== filters.crop) merged.disease = "";
    setParams(Object.fromEntries(Object.entries(merged).filter(([key, v]) => v && !(key === "page" && v === "1"))));
  }

  const diseaseChoices = diseases.filter((d) => !filters.crop || String(d.crop) === filters.crop);

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-6">
          <div>
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{t("scans.title")}</h1>
            <p className="text-brand-muted">{t("scans.subtitle")}</p>
          </div>
          <Link to="/scan/new" className={buttonClass}>+ {t("nav.newScan")}</Link>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5 mb-3" data-testid="scan-filters">
          <div>
            <label htmlFor="scan_filter" className="block text-xs font-semibold text-brand-muted mb-1">{t("scans.filterField")}</label>
            <select id="scan_filter" value={filter} onChange={(e) => update({ field: e.target.value, page: "1" })} className={`${selectClass} w-full`}>
              <option value="">{t("scans.allScans")}</option>
              <option value="none">{t("scans.generalHistory")}</option>
              {fields.map((field) => (
                <option key={field.id} value={field.id}>{field.farm_name} · {field.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="filter_crop" className="block text-xs font-semibold text-brand-muted mb-1">{t("scans.filterCrop")}</label>
            <select id="filter_crop" value={filters.crop} onChange={(e) => update({ crop: e.target.value, page: "1" })} className={`${selectClass} w-full`}>
              <option value="">{t("scans.allCrops")}</option>
              {crops.map((crop) => <option key={crop.id} value={crop.id}>{cropName(crop, language)}</option>)}
            </select>
          </div>
          <div>
            <label htmlFor="filter_disease" className="block text-xs font-semibold text-brand-muted mb-1">{t("scans.filterDisease")}</label>
            <select id="filter_disease" value={filters.disease} onChange={(e) => update({ disease: e.target.value, page: "1" })} className={`${selectClass} w-full`}>
              <option value="">{t("scans.allDiseases")}</option>
              <option value="none">{t("scans.noDiseaseYet")}</option>
              {diseaseChoices.map((d) => <option key={d.id} value={d.id}>{language === "ur" ? d.name_ur : d.name_en}</option>)}
            </select>
          </div>
          <div>
            <label htmlFor="filter_from" className="block text-xs font-semibold text-brand-muted mb-1">{t("scans.dateFrom")}</label>
            <input id="filter_from" type="date" value={filters.date_from} max={filters.date_to || undefined} onChange={(e) => update({ date_from: e.target.value, page: "1" })} className={`${selectClass} w-full`} />
          </div>
          <div>
            <label htmlFor="filter_to" className="block text-xs font-semibold text-brand-muted mb-1">{t("scans.dateTo")}</label>
            <input id="filter_to" type="date" value={filters.date_to} min={filters.date_from || undefined} onChange={(e) => update({ date_to: e.target.value, page: "1" })} className={`${selectClass} w-full`} />
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-4 mb-6 text-sm">
          {filtered && (
            <button type="button" onClick={() => setParams({})} className="font-bold text-brand-primary hover:underline">{t("scans.clearFilters")}</button>
          )}
          {filter && filter !== "none" && (
            <Link to={`/fields/${filter}/timeline`} className="font-bold text-brand-primary hover:underline">{t("timeline.open")}</Link>
          )}
        </div>

        {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}
        {!data && !error && <p className="text-brand-muted">{t("farms.loading")}</p>}

        {data && data.count === 0 && (
          <div className="bg-white border border-dashed border-brand-input-border rounded-2xl p-10 text-center">
            <h2 className="font-bold text-lg mb-1">{t(filtered ? "scans.emptyFiltered" : "scans.emptyTitle")}</h2>
            <p className="text-brand-muted mb-5">{t("scans.emptyText")}</p>
            <Link to="/scan/new" className={buttonClass}>+ {t("nav.newScan")}</Link>
          </div>
        )}

        {data && data.count > 0 && (
          <>
            <ul className="grid gap-5 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
              {data.results.map((scan) => (
                <li key={scan.id}>
                  <Link to={`/scans/${scan.id}`} className="block h-full bg-white border border-brand-input-border rounded-2xl shadow-input overflow-hidden hover:border-brand-accent transition-colors">
                    <img src={mediaUrl(scan.image_url)} alt={t("scans.photoAlt")} loading="lazy" className="w-full aspect-[4/3] object-cover bg-brand-cream" />
                    <div className="p-4 space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-bold">{scan.crop_detail ? cropName(scan.crop_detail, language) : t("scans.cropUnknown")}</span>
                        <ScanStatus status={scan.status} />
                      </div>
                      {scan.status === "analysed" && scan.is_healthy && (
                        <p className="text-sm font-semibold text-green-800">{t("result.healthy")}</p>
                      )}
                      {scan.disease_detail && (
                        <p className="text-sm font-semibold">
                          {language === "ur" ? scan.disease_detail.name_ur : scan.disease_detail.name_en}
                          {scan.confidence && <span className="font-normal text-brand-muted"> · {t("scans.confidence", { value: Math.round(Number(scan.confidence) * 100) })}</span>}
                        </p>
                      )}
                      <p className="text-sm text-brand-muted break-words">
                        {scan.field_detail ? `${scan.field_detail.farm_name} · ${scan.field_detail.name}` : t("scans.noField")}
                      </p>
                      <p className="text-xs text-brand-muted">{formatDate(scan.created_at)} · {t(`scanSource.${scan.source}`)}</p>
                    </div>
                  </Link>
                </li>
              ))}
            </ul>
            {data.count > PAGE_SIZE && (
              <Pager page={page} pages={Math.ceil(data.count / PAGE_SIZE)} count={data.count} setPage={(p) => update({ page: String(p) })} totalKey="scans.count" />
            )}
          </>
        )}
      </main>
    </div>
  );
}
