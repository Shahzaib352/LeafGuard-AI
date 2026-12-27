import { useCallback, useEffect, useState } from "react";

import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import Dialog from "../components/Dialog.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { apiGet, apiPost, apiRequest } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-5 sm:p-6";
const smallButton =
  "text-sm font-semibold px-3 py-1.5 rounded-xl border border-brand-input-border bg-white hover:bg-brand-cream transition focus:outline-none focus:ring-2 focus:ring-brand-primary";

const pillStyles = {
  active: "bg-green-100 text-green-900 border-green-300",
  hidden: "bg-amber-50 text-amber-900 border-amber-300",
  retired: "bg-gray-100 text-gray-700 border-gray-300",
};

function StatusPill({ status }) {
  const { t } = useLanguage();
  return (
    <span className={`inline-block text-xs font-bold px-2.5 py-1 rounded-full border ${pillStyles[status]}`}>
      {t(`catalog.status_${status}`)}
    </span>
  );
}

// Add or edit a crop or a disease: English and Urdu names.
function ItemDialog({ kind, item, crop, onSaved, onClose }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const [form, setForm] = useState({ name_en: item?.name_en ?? "", name_ur: item?.name_ur ?? "" });
  const [errors, setErrors] = useState({});
  const [problem, setProblem] = useState(null);
  const [saving, setSaving] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setErrors({});
    setProblem(null);
    const base = kind === "crop" ? "/api/admin/crops/" : "/api/admin/diseases/";
    try {
      if (item) {
        await apiRequest(`${base}${item.id}/`, { method: "PATCH", body: form });
      } else {
        await apiPost(base, kind === "crop" ? form : { ...form, crop: crop.id });
      }
      onSaved(item ? "catalog.saved" : "catalog.added");
    } catch (err) {
      if (err.status === 400) setErrors(fieldErrors(err.data, i18n));
      if (err.status !== 400 || err.data?.crop) setProblem(err);
      setSaving(false);
    }
  }

  const title = t(`catalog.${item ? "edit" : "add"}_${kind}`) + (crop && kind === "disease" ? ` · ${i18n.language === "ur" ? crop.name_ur : crop.name_en}` : "");
  return (
    <Dialog title={title} onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {problem && <StatusMessage tone="error">{errors.crop || friendlyError(problem, i18n)}</StatusMessage>}
        <TextInput
          id="name_en"
          label={t("catalog.nameEn")}
          ltr
          placeholder={t(kind === "crop" ? "catalog.cropExample" : "catalog.diseaseExample")}
          value={form.name_en}
          onChange={(e) => setForm({ ...form, name_en: e.target.value })}
          error={errors.name_en}
        />
        <TextInput
          id="name_ur"
          label={t("catalog.nameUr")}
          placeholder={t("catalog.nameUr")}
          dir="rtl"
          value={form.name_ur}
          onChange={(e) => setForm({ ...form, name_ur: e.target.value })}
          error={errors.name_ur}
        />
        <div className="flex flex-col sm:flex-row gap-3 pt-1">
          <Button type="button" variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
          <Button type="submit" loading={saving}>{t("catalog.save")}</Button>
        </div>
      </form>
    </Dialog>
  );
}

// Retiring is final, so it is confirmed first.
function RetireDialog({ kind, item, onConfirm, onClose }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const name = i18n.language === "ur" ? item.name_ur : item.name_en;

  async function handleRetire() {
    setBusy(true);
    try {
      await onConfirm();
    } catch (err) {
      setError(err);
      setBusy(false);
    }
  }

  return (
    <Dialog title={t("catalog.retireTitle", { name })} onClose={onClose}>
      <p className="text-sm text-brand-dark mb-5">{t(`catalog.retireText_${kind}`)}</p>
      {error && <div className="mb-4"><StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage></div>}
      <div className="flex flex-col sm:flex-row gap-3">
        <Button variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
        <Button variant="danger" loading={busy} onClick={handleRetire}>{t("catalog.retire")}</Button>
      </div>
    </Dialog>
  );
}

function ItemActions({ item, onEdit, onStatus, onRetire }) {
  const { t } = useLanguage();
  if (item.status === "retired") return null;
  return (
    <div className="flex flex-wrap gap-2">
      <button type="button" className={smallButton} onClick={onEdit}>{t("catalog.edit")}</button>
      <button type="button" className={smallButton} onClick={() => onStatus(item.status === "active" ? "hidden" : "active")}>
        {t(item.status === "active" ? "catalog.hide" : "catalog.show")}
      </button>
      <button type="button" className={`${smallButton} text-red-800`} onClick={onRetire}>{t("catalog.retire")}</button>
    </div>
  );
}

// AP-05: the admin manages the crops and diseases that users can see.
export default function AdminCatalogPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [crops, setCrops] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [loadError, setLoadError] = useState(null);
  const [notice, setNotice] = useState(null); // { tone, text }
  const [dialog, setDialog] = useState(null); // { type: "item" | "retire", kind, item, crop }

  const load = useCallback(async () => {
    try {
      const [cropList, diseaseList] = await Promise.all([apiGet("/api/admin/crops/"), apiGet("/api/admin/diseases/")]);
      setCrops(cropList);
      setDiseases(diseaseList);
    } catch (err) {
      setLoadError(err);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const nameOf = (item) => (language === "ur" ? item.name_ur : item.name_en);

  async function afterChange(noticeKey) {
    setDialog(null);
    setNotice({ tone: "success", text: t(noticeKey) });
    await load();
  }

  async function setStatus(kind, item, status) {
    const base = kind === "crop" ? "/api/admin/crops/" : "/api/admin/diseases/";
    try {
      await apiRequest(`${base}${item.id}/`, { method: "PATCH", body: { status } });
      await afterChange(`catalog.became_${status}`);
    } catch (err) {
      if (status === "retired") throw err;
      setNotice({ tone: "error", text: friendlyError(err, i18n) });
    }
  }

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4 mb-6">
          <div>
            <h1 className="text-3xl font-bold tracking-tight mb-2">{t("catalog.title")}</h1>
            <p className="text-brand-muted max-w-2xl">{t("catalog.subtitle")}</p>
          </div>
          <div className="sm:w-48 shrink-0">
            <Button onClick={() => setDialog({ type: "item", kind: "crop" })}>{t("catalog.add_crop")}</Button>
          </div>
        </div>

        <p className="text-sm text-brand-muted mb-6">{t("catalog.statusHelp")}</p>
        {notice && <div className="mb-6"><StatusMessage tone={notice.tone}>{notice.text}</StatusMessage></div>}
        {loadError && <StatusMessage tone="error">{friendlyError(loadError, i18n)}</StatusMessage>}
        {!crops && !loadError && <p className="text-brand-muted">{t("catalog.loading")}</p>}

        <div className="space-y-5">
          {crops?.map((crop) => {
            const cropDiseases = diseases.filter((d) => d.crop === crop.id);
            return (
              <section key={crop.id} className={card} data-testid={`crop-${crop.code}`}>
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-3 flex-wrap">
                      <h2 className="text-xl font-bold">{nameOf(crop)}</h2>
                      <StatusPill status={crop.status} />
                    </div>
                    <p className="text-sm text-brand-muted mt-1">
                      <bdi>{language === "ur" ? crop.name_en : crop.name_ur}</bdi> ·{" "}
                      {t("catalog.counts", { diseases: crop.disease_count, fields: crop.field_count })}
                    </p>
                  </div>
                  <ItemActions
                    item={crop}
                    onEdit={() => setDialog({ type: "item", kind: "crop", item: crop })}
                    onStatus={(status) => setStatus("crop", crop, status)}
                    onRetire={() => setDialog({ type: "retire", kind: "crop", item: crop })}
                  />
                </div>

                <div className="mt-4 border-t border-brand-input-border pt-3">
                  {cropDiseases.length === 0 && <p className="text-sm text-brand-muted py-2">{t("catalog.noDiseases")}</p>}
                  <ul className="divide-y divide-brand-input-border">
                    {cropDiseases.map((disease) => (
                      <li key={disease.id} className="py-3 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                        <div className="flex items-center gap-3 flex-wrap">
                          <span className={`font-semibold ${disease.status === "retired" ? "text-brand-muted line-through" : ""}`}>
                            {nameOf(disease)}
                          </span>
                          <bdi className="text-sm text-brand-muted">{language === "ur" ? disease.name_en : disease.name_ur}</bdi>
                          <StatusPill status={disease.status} />
                        </div>
                        <ItemActions
                          item={disease}
                          onEdit={() => setDialog({ type: "item", kind: "disease", item: disease, crop })}
                          onStatus={(status) => setStatus("disease", disease, status)}
                          onRetire={() => setDialog({ type: "retire", kind: "disease", item: disease })}
                        />
                      </li>
                    ))}
                  </ul>
                  {crop.status !== "retired" && (
                    <button
                      type="button"
                      className="mt-2 text-sm font-bold text-brand-primary hover:underline"
                      onClick={() => setDialog({ type: "item", kind: "disease", crop })}
                    >
                      {t("catalog.add_disease")}
                    </button>
                  )}
                </div>
              </section>
            );
          })}
        </div>
      </main>

      {dialog?.type === "item" && (
        <ItemDialog kind={dialog.kind} item={dialog.item} crop={dialog.crop} onSaved={afterChange} onClose={() => setDialog(null)} />
      )}
      {dialog?.type === "retire" && (
        <RetireDialog
          kind={dialog.kind}
          item={dialog.item}
          onConfirm={() => setStatus(dialog.kind, dialog.item, "retired")}
          onClose={() => setDialog(null)}
        />
      )}
    </div>
  );
}
