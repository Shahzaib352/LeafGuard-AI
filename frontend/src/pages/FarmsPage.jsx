import { useEffect, useState } from "react";
import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import Dialog from "../components/Dialog.jsx";
import { FarmIcon, PinIcon } from "../components/FarmIcons.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { apiGet, apiPost, apiRequest } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { tidyNumber } from "../lib/farms.js";
import { useLanguage } from "../lib/i18n.jsx";

const buttonClass =
  "inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition";

// Add or edit a farm: name and optional area or village (FM-01).
// farm = null for a new farm.
export function FarmDialog({ farm, onSaved, onClose }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const [form, setForm] = useState({ name: farm?.name ?? "", area_or_village: farm?.area_or_village ?? "" });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [saving, setSaving] = useState(false);

  const update = (field, value) => {
    setForm((f) => ({ ...f, [field]: value }));
    setErrors((e) => ({ ...e, [field]: undefined }));
  };

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError(null);
    if (!form.name.trim()) {
      setErrors({ name: t("errors.farm_name_required") });
      return;
    }
    setSaving(true);
    const body = { name: form.name.trim(), area_or_village: form.area_or_village.trim() };
    try {
      const saved = farm
        ? await apiRequest(`/api/farms/${farm.id}/`, { method: "PATCH", body })
        : await apiPost("/api/farms/", body);
      onSaved(saved);
    } catch (err) {
      if (err.status === 400) setErrors(fieldErrors(err.data, i18n));
      else setFormError(err);
      setSaving(false);
    }
  }

  return (
    <Dialog title={t(farm ? "farms.editFarm" : "farms.addFarm")} onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && <StatusMessage tone="error">{friendlyError(formError, i18n)}</StatusMessage>}
        <div>
          <label htmlFor="farm_name" className="block text-sm font-semibold mb-1.5">{t("farms.farmName")}</label>
          <TextInput id="farm_name" label={t("farms.farmName")} placeholder={t("farms.farmNameExample")} icon={<FarmIcon className="h-5 w-5" />}
            maxLength={100} value={form.name} onChange={(e) => update("name", e.target.value)} error={errors.name} />
        </div>
        <div>
          <label htmlFor="farm_village" className="block text-sm font-semibold mb-1.5">{t("farms.areaOrVillage")}</label>
          <TextInput id="farm_village" label={t("farms.areaOrVillage")} placeholder={t("farms.areaOrVillageExample")} icon={<PinIcon />}
            maxLength={150} value={form.area_or_village} onChange={(e) => update("area_or_village", e.target.value)} error={errors.area_or_village} />
        </div>
        <div className="flex flex-col sm:flex-row gap-3 pt-2">
          <Button variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
          <Button type="submit" loading={saving}>{t(farm ? "farms.save" : "farms.addFarm")}</Button>
        </div>
      </form>
    </Dialog>
  );
}

// FM-01: the user's list of farms.
export default function FarmsPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const [farms, setFarms] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [adding, setAdding] = useState(false);

  useEffect(() => {
    apiGet("/api/farms/").then(setFarms).catch(setLoadError);
  }, []);

  function handleSaved(farm) {
    setFarms((list) => [...(list || []), farm].sort((a, b) => a.name.localeCompare(b.name)));
    setAdding(false);
  }

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{t("farms.title")}</h1>
            <p className="text-brand-muted">{t("farms.subtitle")}</p>
          </div>
          <button type="button" onClick={() => setAdding(true)} className={buttonClass}>
            + {t("farms.addFarm")}
          </button>
        </div>

        {loadError && <StatusMessage tone="error">{friendlyError(loadError, i18n)}</StatusMessage>}
        {!farms && !loadError && <p className="text-brand-muted">{t("farms.loading")}</p>}

        {farms && farms.length === 0 && (
          <div className="bg-white border border-dashed border-brand-input-border rounded-2xl p-10 text-center">
            <FarmIcon className="h-10 w-10 mx-auto text-brand-accent mb-3" />
            <h2 className="font-bold text-lg mb-1">{t("farms.emptyTitle")}</h2>
            <p className="text-brand-muted mb-5">{t("farms.emptyText")}</p>
            <button type="button" onClick={() => setAdding(true)} className={buttonClass}>
              + {t("farms.addFarm")}
            </button>
          </div>
        )}

        {farms && farms.length > 0 && (
          <ul className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {farms.map((farm) => (
              <li key={farm.id}>
                <Link
                  to={`/farms/${farm.id}`}
                  className="block h-full bg-white border border-brand-input-border rounded-2xl shadow-input p-6 hover:border-brand-accent transition-colors"
                >
                  <div className="flex items-start gap-3 mb-4">
                    <span className="shrink-0 rounded-xl bg-brand-accent/10 text-brand-primary p-2">
                      <FarmIcon />
                    </span>
                    <div className="min-w-0">
                      <h2 className="font-bold text-lg break-words">{farm.name}</h2>
                      {farm.area_or_village && <p className="text-sm text-brand-muted break-words">{farm.area_or_village}</p>}
                    </div>
                  </div>
                  <p className="text-sm text-brand-dark">
                    {t(farm.field_count === 1 ? "farms.fieldOne" : "farms.fieldCount", { count: farm.field_count })} · {t("farms.totalAcres", { acres: tidyNumber(farm.total_acres) })}
                  </p>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </main>
      {adding && <FarmDialog farm={null} onSaved={handleSaved} onClose={() => setAdding(false)} />}
    </div>
  );
}
