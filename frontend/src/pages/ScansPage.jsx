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

// Scan history: all scans, one field's scans, or scans without a field
// (the "general history" of FM-03).
export default function ScansPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [params, setParams] = useSearchParams();
  const filter = params.get("field") ?? "";
  const page = Number(params.get("page") ?? 1);
  const [data, setData] = useState(null);
  const [fields, setFields] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    apiGet("/api/fields/").then(setFields).catch(() => setFields([]));
  }, []);

  useEffect(() => {
    setData(null);
    setError(null);
    const query = new URLSearchParams({ page: String(page) });
    if (filter) query.set("field", filter);
    apiGet(`/api/scans/?${query}`).then(setData).catch(setError);
  }, [filter, page]);

  function update(next) {
    const merged = { field: filter, page: String(page), ...next };
    setParams(Object.fromEntries(Object.entries(merged).filter(([, v]) => v && v !== "1")));
  }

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

        <div className="mb-6">
          <label htmlFor="scan_filter" className="sr-only">{t("scans.filter")}</label>
          <select id="scan_filter" value={filter} onChange={(e) => update({ field: e.target.value, page: "1" })} className={`${selectClass} w-full sm:w-auto`}>
            <option value="">{t("scans.allScans")}</option>
            <option value="none">{t("scans.generalHistory")}</option>
            {fields.map((field) => (
              <option key={field.id} value={field.id}>{field.farm_name} · {field.name}</option>
            ))}
          </select>
        </div>

        {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}
        {!data && !error && <p className="text-brand-muted">{t("farms.loading")}</p>}

        {data && data.count === 0 && (
          <div className="bg-white border border-dashed border-brand-input-border rounded-2xl p-10 text-center">
            <h2 className="font-bold text-lg mb-1">{t(filter ? "scans.emptyFiltered" : "scans.emptyTitle")}</h2>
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
              <Pager page={page} pages={Math.ceil(data.count / PAGE_SIZE)} count={data.count} setPage={(p) => update({ page: String(p) })} />
            )}
          </>
        )}
      </main>
    </div>
  );
}
