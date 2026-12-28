import { useEffect, useState } from "react";
import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import Pager from "../components/Pager.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet, mediaUrl } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

const select = "border border-brand-input-border rounded-xl px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-brand-primary";
const formatDate = (value) => new Date(value).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

// ER-01: the expert's home page is the queue of cases sent by users.
export default function ExpertDashboardPage() {
  const { user } = useAuth();
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [filters, setFilters] = useState({ status: "waiting", crop: "", confidence: "" });
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [crops, setCrops] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => { apiGet("/api/crops/").then(setCrops).catch(() => setCrops([])); }, []);
  useEffect(() => {
    const q = new URLSearchParams({ ...Object.fromEntries(Object.entries(filters).filter(([, v]) => v)), page });
    apiGet(`/api/expert/cases/?${q}`).then(setData).catch((err) => setError(friendlyError(err, i18n)));
  }, [filters, page, i18n]);

  const change = (key) => (e) => { setPage(1); setFilters({ ...filters, [key]: e.target.value }); };
  const name = (d) => (language === "ur" ? d.name_ur : d.name_en);
  const aiText = (scan) =>
    scan.status === "analysed" ? (scan.is_healthy ? t("result.healthy") : scan.disease_detail && name(scan.disease_detail)) : t("scanStatus.uncertain");

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{t("expertQueue.title")}</h1>
        <p className="text-brand-muted mb-8">{t("home.signedInAs")} <span className="font-semibold text-brand-dark">{user.full_name}</span></p>

        <div className="flex flex-wrap gap-3 mb-6">
          <select aria-label={t("expertQueue.status")} className={select} value={filters.status} onChange={change("status")}>
            <option value="waiting">{t("review.waiting")}</option>
            <option value="reviewed">{t("review.reviewed")}</option>
          </select>
          <select aria-label={t("scan.crop")} className={select} value={filters.crop} onChange={change("crop")}>
            <option value="">{t("expertQueue.allCrops")}</option>
            {crops.map((c) => <option key={c.id} value={c.id}>{name(c)}</option>)}
          </select>
          <select aria-label={t("expertQueue.confidence")} className={select} value={filters.confidence} onChange={change("confidence")}>
            <option value="">{t("expertQueue.anyConfidence")}</option>
            <option value="low">{t("expertQueue.low")}</option>
            <option value="high">{t("expertQueue.high")}</option>
          </select>
        </div>

        {error && <StatusMessage tone="error">{error}</StatusMessage>}
        {data && data.results.length === 0 && <p className="text-brand-muted" data-testid="queue-empty">{t("expertQueue.empty")}</p>}
        {data && data.results.length > 0 && (
          <>
            <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" data-testid="queue">
              {data.results.map((c) => (
                <li key={c.id}>
                  <Link to={`/expert/cases/${c.id}`} className="block bg-white border border-brand-input-border rounded-2xl shadow-input overflow-hidden hover:border-brand-primary">
                    <img src={mediaUrl(c.scan.image_url)} alt="" className="w-full h-40 object-cover" />
                    <div className="p-4 space-y-1">
                      <div className="flex items-center justify-between gap-2">
                        <p className="font-bold">{c.scan.crop_detail ? name(c.scan.crop_detail) : t("scans.cropUnknown")}</p>
                        {c.low_confidence && <span className="rounded-full bg-amber-50 border border-amber-300 text-amber-900 text-xs font-semibold px-2 py-0.5">{t("expertQueue.lowTag")}</span>}
                      </div>
                      <p className="text-sm">{t("review.aiResult")}: {aiText(c.scan)}{c.scan.confidence && <> · <bdi>{Math.round(c.scan.confidence * 100)}%</bdi></>}</p>
                      <p className="text-xs text-brand-muted">{c.farmer_name} · <bdi>{formatDate(c.created_at)}</bdi></p>
                    </div>
                  </Link>
                </li>
              ))}
            </ul>
            <div className="mt-6"><Pager page={page} pages={Math.ceil(data.count / 20)} count={data.count} setPage={setPage} totalKey="expertQueue.total" /></div>
          </>
        )}
      </main>
    </div>
  );
}
