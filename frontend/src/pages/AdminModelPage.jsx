import { useCallback, useEffect, useState } from "react";

import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import Dialog from "../components/Dialog.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { apiGet, apiPost, apiRequest } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { formatDate } from "../lib/format.js";
import { useLanguage } from "../lib/i18n.jsx";
import { modelLabel } from "../lib/model.js";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-5 sm:p-6";
const smallButton =
  "text-sm font-semibold px-3 py-1.5 rounded-xl border border-brand-input-border bg-white hover:bg-brand-cream transition focus:outline-none focus:ring-2 focus:ring-brand-primary";
const pill = {
  upcoming: "bg-amber-50 text-amber-900 border-amber-300",
  active: "bg-green-100 text-green-900 border-green-300",
  retired: "bg-gray-100 text-gray-700 border-gray-300",
};

// Add a version, or edit its name, version and notes.
function ReleaseDialog({ release, onSaved, onClose }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const [form, setForm] = useState({ name: release?.name ?? "Vision", version: release?.version ?? "", notes: release?.notes ?? "" });
  const [errors, setErrors] = useState({});
  const [problem, setProblem] = useState(null);
  const [saving, setSaving] = useState(false);
  const locked = release && release.status !== "upcoming";

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setErrors({});
    setProblem(null);
    try {
      const body = locked ? { notes: form.notes } : form;
      if (release) await apiRequest(`/api/admin/models/${release.id}/`, { method: "PATCH", body });
      else await apiPost("/api/admin/models/", body);
      onSaved(release ? "adminModel.saved" : "adminModel.added_ok");
    } catch (err) {
      if (err.status === 400) setErrors(fieldErrors(err.data, i18n));
      else setProblem(err);
      setSaving(false);
    }
  }

  return (
    <Dialog title={t(release ? "adminModel.edit" : "adminModel.add")} onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {problem && <StatusMessage tone="error">{friendlyError(problem, i18n)}</StatusMessage>}
        <div className="grid grid-cols-2 gap-3">
          <TextInput id="model_name" label={t("adminModel.name")} placeholder={t("adminModel.name")} ltr disabled={locked}
            value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} error={errors.name} />
          <TextInput id="model_version" label={t("adminModel.version")} placeholder={t("adminModel.versionExample")} ltr disabled={locked}
            value={form.version} onChange={(e) => setForm({ ...form, version: e.target.value })} error={errors.version} />
        </div>
        <div>
          <label htmlFor="model_notes" className="block text-sm font-semibold mb-1">{t("adminModel.notes")}</label>
          <textarea id="model_notes" rows={5} value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })}
            placeholder={t("adminModel.notesHint")}
            className="w-full border border-brand-input-border rounded-2xl p-3 text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary" />
        </div>
        <div className="flex flex-col sm:flex-row gap-3">
          <Button type="button" variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
          <Button type="submit" loading={saving}>{t("catalog.save")}</Button>
        </div>
      </form>
    </Dialog>
  );
}

// Releasing or retiring is confirmed first.
function ConfirmDialog({ release, status, again, onConfirm, onClose }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const label = modelLabel(release);

  async function confirm() {
    setBusy(true);
    try {
      await onConfirm();
    } catch (err) {
      setError(err);
      setBusy(false);
    }
  }

  return (
    <Dialog title={t(status === "active" ? (again ? "adminModel.useAgainTitle" : "adminModel.releaseTitle") : "adminModel.retireTitle", { model: label })} onClose={onClose}>
      <p className="text-sm text-brand-dark mb-5">{t(status === "active" ? (again ? "adminModel.useAgainText" : "adminModel.releaseText") : "adminModel.retireText")}</p>
      {error && <div className="mb-4"><StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage></div>}
      <div className="flex flex-col sm:flex-row gap-3">
        <Button variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
        <Button variant={status === "active" ? "primary" : "danger"} loading={busy} onClick={confirm}>
          {t(status === "active" ? (again ? "adminModel.useAgain" : "adminModel.release") : "adminModel.retire")}
        </Button>
      </div>
    </Dialog>
  );
}

// AP-06: the confidence threshold. Below it, results are shown as "not sure" (ET-05).
function ThresholdCard() {
  const i18n = useLanguage();
  const { t } = i18n;
  const [data, setData] = useState(null);
  const [value, setValue] = useState("");
  const [message, setMessage] = useState(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    apiGet("/api/admin/ai-settings/").then((d) => {
      setData(d);
      setValue(String(Math.round(Number(d.confidence_threshold) * 100)));
    }).catch((err) => setMessage({ tone: "error", text: friendlyError(err, i18n) }));
  }, [i18n]);

  async function save(event) {
    event.preventDefault();
    setSaving(true);
    setMessage(null);
    try {
      const d = await apiRequest("/api/admin/ai-settings/", { method: "PATCH", body: { confidence_threshold: (Number(value) / 100).toFixed(2) } });
      setData(d);
      setMessage({ tone: "success", text: t("adminModel.thresholdSaved") });
    } catch (err) {
      setMessage({ tone: "error", text: err.status === 400 ? t("adminModel.thresholdRange") : friendlyError(err, i18n) });
    } finally {
      setSaving(false);
    }
  }

  if (!data) return message ? <StatusMessage tone={message.tone}>{message.text}</StatusMessage> : null;
  const current = Math.round(Number(data.confidence_threshold) * 100);
  return (
    <section className={card} data-testid="threshold-card">
      <h2 className="font-bold text-lg mb-1">{t("adminModel.thresholdTitle")}</h2>
      <p className="text-sm text-brand-muted mb-4">{t("adminModel.thresholdText")}</p>
      {message && <div className="mb-4"><StatusMessage tone={message.tone}>{message.text}</StatusMessage></div>}
      <form onSubmit={save} className="flex flex-wrap items-end gap-3 mb-5">
        <div>
          <label htmlFor="threshold" className="block text-sm font-semibold mb-1">{t("adminModel.thresholdLabel")}</label>
          <div className="flex items-center gap-2">
            <input id="threshold" type="number" min="30" max="95" step="1" value={value} onChange={(e) => setValue(e.target.value)}
              className="w-24 border border-brand-input-border rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary" />
            <span className="text-sm">%</span>
          </div>
        </div>
        <div className="w-32"><Button type="submit" loading={saving}>{t("catalog.save")}</Button></div>
      </form>
      {data.threshold_table.length > 0 && (
        <>
          <p className="text-sm font-semibold mb-2">{t("adminModel.tableTitle", { accuracy: Math.round(data.test_accuracy * 1000) / 10 })}</p>
          <div className="overflow-x-auto">
            <table className="text-sm w-full max-w-lg">
              <thead><tr className="text-start text-brand-muted">
                <th className="text-start py-1 pe-4">{t("adminModel.colThreshold")}</th>
                <th className="text-start py-1 pe-4">{t("adminModel.colKept")}</th>
                <th className="text-start py-1">{t("adminModel.colAccuracy")}</th>
              </tr></thead>
              <tbody>
                {data.threshold_table.map((row) => {
                  const pct = Math.round(row.threshold * 100);
                  return (
                    <tr key={row.threshold} className={`border-t border-brand-input-border ${pct === current ? "font-bold" : ""}`}>
                      <td className="py-1 pe-4"><bdi>{pct}%</bdi>{pct === current && ` · ${t("adminModel.current")}`}</td>
                      <td className="py-1 pe-4"><bdi>{(row.kept * 100).toFixed(1)}%</bdi></td>
                      <td className="py-1"><bdi>{row.accuracy_of_kept == null ? "–" : `${(row.accuracy_of_kept * 100).toFixed(1)}%`}</bdi></td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </>
      )}
      {!data.model_available && <p className="text-sm text-amber-900 mt-4">{t("adminModel.noModelFiles")}</p>}
    </section>
  );
}

// ET-02 (admin side): model versions, their status and notes, and the training data.
export default function AdminModelPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [data, setData] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [crops, setCrops] = useState([]);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);
  const [dialog, setDialog] = useState(null); // { type: "edit" | "confirm", release, status }

  const load = useCallback(() => {
    Promise.all([apiGet("/api/admin/models/"), apiGet("/api/diseases/"), apiGet("/api/crops/")])
      .then(([models, diseaseList, cropList]) => {
        setData(models);
        setDiseases(diseaseList);
        setCrops(cropList);
      })
      .catch(setError);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  function done(key) {
    setDialog(null);
    setNotice(t(key));
    load();
  }

  const setStatus = (release, status) =>
    apiRequest(`/api/admin/models/${release.id}/`, { method: "PATCH", body: { status } }).then(() =>
      done(status === "active" ? "adminModel.released" : "adminModel.retiredDone")
    );

  const current = data?.releases.find((r) => r.status === "active");
  const upcoming = data?.releases.find((r) => r.status === "upcoming");
  const userSees = current ? modelLabel(current) : upcoming ? `${modelLabel(upcoming)} · ${t("modelInfo.comingSoon")}` : "–";
  const byCrop = diseases.reduce((acc, d) => ({ ...acc, [d.crop]: [...(acc[d.crop] || []), d] }), {});

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold tracking-tight mb-2">{t("adminModel.title")}</h1>
            <p className="text-brand-muted max-w-2xl">{t("adminModel.subtitle")}</p>
          </div>
          <div className="sm:w-52 shrink-0">
            <Button onClick={() => setDialog({ type: "edit" })}>{t("adminModel.add")}</Button>
          </div>
        </div>
        {notice && <StatusMessage tone="success">{notice}</StatusMessage>}
        {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}

        {data && (
          <>
            <div className="grid gap-5 sm:grid-cols-3">
              <div className={card}>
                <p className="text-sm text-brand-muted mb-1">{t("adminModel.userSees")}</p>
                <p className="text-xl font-bold" dir="ltr" data-testid="user-sees">{userSees}</p>
              </div>
              <div className={card}>
                <p className="text-sm text-brand-muted mb-1">{t("adminModel.consentingUsers")}</p>
                <p className="text-3xl font-bold text-brand-primary">{data.training.consenting_users}</p>
              </div>
              <div className={card}>
                <p className="text-sm text-brand-muted mb-1">{t("adminModel.eligibleScans")}</p>
                <p className="text-3xl font-bold text-brand-primary">
                  {data.training.eligible_scans} <span className="text-base font-normal text-brand-muted">/ {data.training.all_scans}</span>
                </p>
              </div>
            </div>

            <ThresholdCard />

            <section className={card}>
              <h2 className="font-bold text-lg mb-4">{t("adminModel.versions")}</h2>
              <ul className="divide-y divide-brand-input-border" data-testid="model-list">
                {data.releases.map((release) => (
                  <li key={release.id} className="py-4 flex flex-col md:flex-row md:items-start md:justify-between gap-3">
                    <div className="min-w-0">
                      <div className="flex items-center gap-3 flex-wrap">
                        <span className="font-bold text-lg" dir="ltr">{modelLabel(release)}</span>
                        <span className={`text-xs font-bold px-2.5 py-1 rounded-full border ${pill[release.status]}`}>{t(`adminModel.status_${release.status}`)}</span>
                        {!release.files_ready && <span className="text-xs font-bold px-2.5 py-1 rounded-full border bg-amber-50 border-amber-300 text-amber-900">{t("adminModel.filesMissing")}</span>}
                      </div>
                      <p className="text-xs text-brand-muted mt-1">
                        {t("adminModel.added", { date: formatDate(release.created_at) })}
                        {release.released_at && ` · ${t("adminModel.releasedOn", { date: formatDate(release.released_at) })}`}
                        {release.retired_at && ` · ${t("adminModel.retiredOn", { date: formatDate(release.retired_at) })}`}
                      </p>
                      {release.notes && <p className="text-sm mt-2 whitespace-pre-line">{release.notes}</p>}
                    </div>
                    <div className="flex flex-wrap gap-2 shrink-0">
                      <button type="button" className={smallButton} onClick={() => setDialog({ type: "edit", release })}>{t("catalog.edit")}</button>
                      {release.status === "upcoming" && release.files_ready && (
                        <button type="button" className={smallButton} onClick={() => setDialog({ type: "confirm", release, status: "active" })}>{t("adminModel.release")}</button>
                      )}
                      {release.status === "retired" && release.files_ready && (
                        <button type="button" className={smallButton} onClick={() => setDialog({ type: "confirm", release, status: "active", again: true })}>{t("adminModel.useAgain")}</button>
                      )}
                      {release.status === "active" && (
                        <button type="button" className={`${smallButton} text-red-800`} onClick={() => setDialog({ type: "confirm", release, status: "retired" })}>{t("adminModel.retire")}</button>
                      )}
                    </div>
                  </li>
                ))}
              </ul>
            </section>

            <section className={card}>
              <h2 className="font-bold text-lg mb-1">{t("adminModel.trainingTitle")}</h2>
              <p className="text-sm text-brand-muted mb-4">{t("adminModel.trainingText")}</p>
              <ul className="text-sm space-y-1">
                {Object.values(byCrop).map((list) => (
                  <li key={list[0].crop}>
                    <span className="font-semibold">{(() => { const c = crops.find((x) => x.id === list[0].crop); return c ? (language === "ur" ? c.name_ur : c.name_en) : ""; })()}</span>: {list.map((d) => (language === "ur" ? d.name_ur : d.name_en)).join(language === "ur" ? "، " : ", ")}
                  </li>
                ))}
              </ul>
            </section>
          </>
        )}
      </main>

      {dialog?.type === "edit" && <ReleaseDialog release={dialog.release} onSaved={done} onClose={() => setDialog(null)} />}
      {dialog?.type === "confirm" && (
        <ConfirmDialog release={dialog.release} status={dialog.status} again={dialog.again} onConfirm={() => setStatus(dialog.release, dialog.status)} onClose={() => setDialog(null)} />
      )}
    </div>
  );
}
