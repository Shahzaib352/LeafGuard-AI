import { useCallback, useEffect, useState } from "react";

import AppHeader from "../components/AppHeader.jsx";
import Pager from "../components/Pager.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { formatDateTime } from "../lib/format.js";
import { useLanguage } from "../lib/i18n.jsx";
import { selectClass } from "./AdminUsersPage.jsx";

const ACTIONS = [
  "login", "user_suspended", "user_reactivated", "expert_created", "expert_updated", "expert_deleted",
  "account_deleted", "crop_added", "crop_changed", "disease_added", "disease_changed",
  "model_added", "model_changed", "model_released",
];
const PAGE_SIZE = 25;

// Short description of what changed, from the entry's details.
function EntryDetails({ entry }) {
  const { t } = useLanguage();
  const d = entry.details || {};
  const parts = [];
  if (entry.target_email) parts.push(entry.target_email);
  if (d.crop) parts.push(d.disease ? `${d.crop}: ${d.disease}` : d.crop);
  if (entry.action === "account_deleted") parts.push(t("audit.deletedCounts", { farms: d.farms ?? 0, scans: d.scans ?? 0 }));
  const changes = Object.entries(d.changes || {});
  const value = (field, v) => (field === "status" ? t(`catalog.status_${v}`) : v);
  return (
    <div className="text-sm text-brand-dark space-y-0.5">
      {parts.length > 0 && <p><bdi>{parts.join(" · ")}</bdi></p>}
      {changes.map(([field, [before, after]]) => (
        <p key={field} className="text-brand-muted">
          {t(`audit.field_${field}`)}: <bdi>{value(field, before)}</bdi> → <bdi>{value(field, after)}</bdi>
        </p>
      ))}
      {entry.reason && <p className="text-brand-muted">{t("audit.reason")}: <bdi>{entry.reason}</bdi></p>}
    </div>
  );
}

// AP-09: read-only audit log for the administrator.
export default function AdminAuditPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState({ q: "", action: "", page: 1 });
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setError(null);
    const params = new URLSearchParams({ page: query.page });
    if (query.q) params.set("q", query.q);
    if (query.action) params.set("action", query.action);
    try {
      setData(await apiGet(`/api/admin/audit/?${params}`));
    } catch (err) {
      setError(err);
    }
  }, [query]);

  useEffect(() => {
    load();
  }, [load]);

  function handleSearch(event) {
    event.preventDefault();
    setQuery({ ...query, q: search.trim(), page: 1 });
  }

  const who = (entry) =>
    entry.actor.email
      ? <><span className="font-semibold">{entry.actor.name || entry.actor.email}</span><br /><span className="text-xs text-brand-muted">{entry.actor.email}</span></>
      : <span className="text-brand-muted">{t("audit.deletedUser", { id: entry.actor.deleted_user_id ?? "?" })}</span>;

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl font-bold tracking-tight mb-2">{t("audit.title")}</h1>
        <p className="text-brand-muted mb-6 max-w-3xl">{t("audit.subtitle")}</p>

        <form onSubmit={handleSearch} className="flex flex-col md:flex-row gap-3 mb-6">
          <input
            type="search"
            aria-label={t("audit.search")}
            placeholder={t("audit.search")}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className={`${selectClass} flex-1`}
          />
          <select
            aria-label={t("audit.allActions")}
            value={query.action}
            onChange={(e) => setQuery({ ...query, action: e.target.value, page: 1 })}
            className={selectClass}
          >
            <option value="">{t("audit.allActions")}</option>
            {ACTIONS.map((a) => <option key={a} value={a}>{t(`audit.action_${a}`)}</option>)}
          </select>
          <button type="submit" className="rounded-2xl bg-brand-primary text-white font-bold px-6 py-3 text-sm">
            {t("audit.searchButton")}
          </button>
        </form>

        {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}
        {data && data.count === 0 && <p className="text-brand-muted">{t("audit.empty")}</p>}

        {data && data.count > 0 && (
          <>
            <div className="bg-white border border-brand-input-border rounded-2xl shadow-input overflow-hidden">
              <div className="hidden md:grid grid-cols-[170px_220px_200px_1fr] gap-4 px-5 py-3 bg-brand-cream text-xs font-bold uppercase tracking-wide text-brand-muted">
                <span>{t("audit.colTime")}</span>
                <span>{t("audit.colUser")}</span>
                <span>{t("audit.colAction")}</span>
                <span>{t("audit.colDetails")}</span>
              </div>
              <ul className="divide-y divide-brand-input-border" data-testid="audit-list">
                {data.results.map((entry) => (
                  <li key={entry.id} className="grid md:grid-cols-[170px_220px_200px_1fr] gap-1 md:gap-4 px-5 py-4 text-sm">
                    <span className="text-brand-muted"><bdi>{formatDateTime(entry.created_at)}</bdi></span>
                    <span className="break-all">{who(entry)}</span>
                    <span className="font-semibold">{t(`audit.action_${entry.action}`)}</span>
                    <EntryDetails entry={entry} />
                  </li>
                ))}
              </ul>
            </div>
            <div className="mt-5">
              <Pager
                page={query.page}
                pages={Math.ceil(data.count / PAGE_SIZE)}
                count={data.count}
                setPage={(page) => setQuery({ ...query, page })}
                totalKey="audit.count"
              />
            </div>
          </>
        )}
      </main>
    </div>
  );
}
