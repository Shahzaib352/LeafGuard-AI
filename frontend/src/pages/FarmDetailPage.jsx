import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import Dialog from "../components/Dialog.jsx";
import { BackIcon, PinIcon, SproutIcon } from "../components/FarmIcons.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { apiGet, apiPost, apiRequest } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { AREA_UNITS, cropName, roundLocation, tidyNumber } from "../lib/farms.js";
import { formatDate } from "../lib/format.js";
import { useLanguage } from "../lib/i18n.jsx";
import { selectClass } from "./AdminUsersPage.jsx";
import { FarmDialog } from "./FarmsPage.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6";
const smallButton =
  "text-sm font-semibold px-3 py-2 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface transition-colors";
const labelClass = "block text-sm font-semibold mb-1.5";

const today = () => new Date().toISOString().slice(0, 10);

// FM-02: add or edit a field. field = null for a new field.
function FieldDialog({ farmId, field, crops, onSaved, onClose }) {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [form, setForm] = useState({
    name: field?.name ?? "",
    crop: field?.crop ? String(field.crop) : "",
    area_value: field ? tidyNumber(field.area_value).replace(/,/g, "") : "",
    area_unit: field?.area_unit ?? "acre",
    planting_date: field?.planting_date ?? "",
    village: field?.village ?? "",
  });
  const [location, setLocation] = useState(
    field?.latitude != null ? { latitude: Number(field.latitude), longitude: Number(field.longitude) } : null,
  );
  const [locating, setLocating] = useState(false);
  const [locationError, setLocationError] = useState(null);
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [saving, setSaving] = useState(false);

  const update = (name, value) => {
    setForm((f) => ({ ...f, [name]: value }));
    setErrors((e) => ({ ...e, [name]: undefined }));
  };

  // "Use my location": asks the browser, then keeps only about 1 km precision.
  function askForLocation() {
    setLocationError(null);
    if (!navigator.geolocation) {
      setLocationError(t("fields.locationUnsupported"));
      return;
    }
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocation({
          latitude: roundLocation(position.coords.latitude),
          longitude: roundLocation(position.coords.longitude),
        });
        setLocating(false);
      },
      (error) => {
        setLocationError(t(error.code === 1 ? "fields.locationDenied" : "fields.locationFailed"));
        setLocating(false);
      },
      { enableHighAccuracy: false, timeout: 15000, maximumAge: 600000 },
    );
  }

  function checkForm() {
    const found = {};
    if (!form.name.trim()) found.name = t("errors.field_name_required");
    if (!form.crop) found.crop = t("fields.cropRequired");
    const area = Number(form.area_value);
    if (!form.area_value || !Number.isFinite(area) || area <= 0) found.area_value = t("errors.area_not_positive");
    if (!form.planting_date) found.planting_date = t("fields.dateRequired");
    return found;
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError(null);
    const found = checkForm();
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSaving(true);
    const body = {
      name: form.name.trim(),
      crop: Number(form.crop),
      area_value: form.area_value,
      area_unit: form.area_unit,
      planting_date: form.planting_date,
      village: form.village.trim(),
      latitude: location?.latitude ?? null,
      longitude: location?.longitude ?? null,
    };
    try {
      const saved = field
        ? await apiRequest(`/api/fields/${field.id}/`, { method: "PATCH", body })
        : await apiPost(`/api/farms/${farmId}/fields/`, body);
      onSaved(saved);
    } catch (err) {
      if (err.status === 400) {
        const messages = fieldErrors(err.data, i18n);
        if (messages.longitude && !messages.latitude) messages.latitude = messages.longitude;
        setErrors(messages);
      } else setFormError(err);
      setSaving(false);
    }
  }

  return (
    <Dialog title={t(field ? "fields.editField" : "fields.addField")} onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && <StatusMessage tone="error">{friendlyError(formError, i18n)}</StatusMessage>}

        <div>
          <label htmlFor="field_name" className={labelClass}>{t("fields.fieldName")}</label>
          <TextInput id="field_name" label={t("fields.fieldName")} placeholder={t("fields.fieldNameExample")}
            maxLength={100} value={form.name} onChange={(e) => update("name", e.target.value)} error={errors.name} />
        </div>

        <div>
          <label htmlFor="field_crop" className={labelClass}>{t("fields.crop")}</label>
          <select id="field_crop" value={form.crop} onChange={(e) => update("crop", e.target.value)}
            aria-invalid={errors.crop ? "true" : undefined}
            className={`${selectClass} w-full ${errors.crop ? "border-red-400" : ""}`}>
            <option value="">{t("fields.chooseCrop")}</option>
            {crops.map((crop) => (
              <option key={crop.id} value={crop.id}>{cropName(crop, language)}</option>
            ))}
          </select>
          {errors.crop && <p className="mt-1.5 text-sm text-red-600">{errors.crop}</p>}
        </div>

        <div>
          <label htmlFor="field_area" className={labelClass}>{t("fields.area")}</label>
          <div className="flex gap-2">
            <TextInput id="field_area" type="number" inputMode="decimal" min="0" step="any" ltr className="flex-1"
              label={t("fields.area")} placeholder="2.5" value={form.area_value}
              onChange={(e) => update("area_value", e.target.value)} />
            <label htmlFor="field_unit" className="sr-only">{t("fields.unit")}</label>
            <select id="field_unit" value={form.area_unit} onChange={(e) => update("area_unit", e.target.value)}
              className={`${selectClass} shrink-0 h-[52px]`}>
              {AREA_UNITS.map((unit) => (
                <option key={unit} value={unit}>{t(`units.${unit}`)}</option>
              ))}
            </select>
          </div>
          {errors.area_value && <p className="mt-1.5 text-sm text-red-600">{errors.area_value}</p>}
          {errors.area_unit && <p className="mt-1.5 text-sm text-red-600">{errors.area_unit}</p>}
          <p className="mt-1.5 text-xs text-brand-muted">{t("fields.unitHint")}</p>
        </div>

        <div>
          <label htmlFor="field_date" className={labelClass}>{t("fields.plantingDate")}</label>
          <TextInput id="field_date" type="date" ltr label={t("fields.plantingDate")} max={undefined}
            value={form.planting_date} onChange={(e) => update("planting_date", e.target.value)} error={errors.planting_date} />
        </div>

        <div>
          <label htmlFor="field_village" className={labelClass}>{t("fields.village")}</label>
          <TextInput id="field_village" label={t("fields.village")} placeholder={t("farms.areaOrVillageExample")} icon={<PinIcon />}
            maxLength={150} value={form.village} onChange={(e) => update("village", e.target.value)} error={errors.village} />
        </div>

        <div className="rounded-2xl border border-brand-input-border bg-brand-cream/60 p-4">
          <p className="text-sm font-semibold mb-1">{t("fields.location")}</p>
          <p className="text-xs text-brand-muted mb-3">{t("fields.locationHint")}</p>
          {location ? (
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm" data-testid="saved-location">
                {t("fields.locationSaved")} <span dir="ltr">({location.latitude.toFixed(2)}, {location.longitude.toFixed(2)})</span>
              </span>
              <button type="button" className={smallButton} onClick={() => setLocation(null)}>{t("fields.removeLocation")}</button>
            </div>
          ) : (
            <button type="button" className={`${smallButton} inline-flex items-center gap-2`} onClick={askForLocation} disabled={locating}>
              <PinIcon className="h-4 w-4" />
              {t(locating ? "fields.locating" : "fields.useLocation")}
            </button>
          )}
          {(locationError || errors.latitude) && (
            <p className="mt-2 text-sm text-red-600">{locationError || errors.latitude}</p>
          )}
        </div>

        <div className="flex flex-col sm:flex-row gap-3 pt-2">
          <Button variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
          <Button type="submit" loading={saving}>{t(field ? "farms.save" : "fields.addField")}</Button>
        </div>
      </form>
    </Dialog>
  );
}

// Asks before deleting a farm or a field.
function ConfirmDelete({ title, text, onConfirm, onClose }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  async function handleDelete() {
    setBusy(true);
    setError(null);
    try {
      await onConfirm();
    } catch (err) {
      setError(err);
      setBusy(false);
    }
  }

  return (
    <Dialog title={title} onClose={onClose}>
      <p className="text-sm text-brand-dark mb-5">{text}</p>
      {error && <div className="mb-4"><StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage></div>}
      <div className="flex flex-col sm:flex-row gap-3">
        <Button variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
        <Button variant="danger" loading={busy} onClick={handleDelete}>{t("farms.delete")}</Button>
      </div>
    </Dialog>
  );
}

// FM-01 and FM-02: one farm with its fields.
export default function FarmDetailPage() {
  const { farmId } = useParams();
  const navigate = useNavigate();
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [farm, setFarm] = useState(null);
  const [crops, setCrops] = useState([]);
  const [loadError, setLoadError] = useState(null);
  const [dialog, setDialog] = useState(null); // { type, field }
  const [notice, setNotice] = useState(null);

  function load() {
    return apiGet(`/api/farms/${farmId}/`).then(setFarm).catch(setLoadError);
  }

  useEffect(() => {
    load();
    apiGet("/api/crops/").then(setCrops).catch(() => setCrops([]));
  }, [farmId]);

  const close = () => setDialog(null);

  async function afterChange(noticeKey) {
    close();
    await load();
    setNotice(noticeKey);
  }

  if (loadError) {
    const missing = loadError.status === 404;
    return (
      <div className="min-h-screen bg-brand-cream">
        <AppHeader />
        <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-4">
          <StatusMessage tone="error">{missing ? t("farms.notFound") : friendlyError(loadError, i18n)}</StatusMessage>
          <Link to="/farms" className={`${smallButton} inline-flex items-center gap-2`}><BackIcon />{t("farms.backToFarms")}</Link>
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <Link to="/farms" className="inline-flex items-center gap-1 text-sm font-semibold text-brand-muted hover:text-brand-dark mb-4">
          <BackIcon />{t("farms.backToFarms")}
        </Link>

        {!farm && <p className="text-brand-muted">{t("farms.loading")}</p>}

        {farm && (
          <>
            <div className="flex flex-col md:flex-row md:items-start justify-between gap-4 mb-6">
              <div className="min-w-0">
                <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-1 break-words">{farm.name}</h1>
                {farm.area_or_village && <p className="text-brand-muted break-words">{farm.area_or_village}</p>}
                <p className="text-sm mt-2">
                  {t(farm.field_count === 1 ? "farms.fieldOne" : "farms.fieldCount", { count: farm.field_count })} ·{" "}
                  {t("farms.totalAcres", { acres: tidyNumber(farm.total_acres) })}
                </p>
              </div>
              <div className="flex flex-wrap gap-2 shrink-0">
                <button type="button" className={smallButton} onClick={() => setDialog({ type: "editFarm" })}>{t("farms.editFarm")}</button>
                <button type="button" className={`${smallButton} text-red-700`} onClick={() => setDialog({ type: "deleteFarm" })}>{t("farms.deleteFarm")}</button>
              </div>
            </div>

            {notice && <div className="mb-6"><StatusMessage tone="success">{t(notice)}</StatusMessage></div>}

            <section className={card}>
              <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
                <h2 className="font-bold text-lg">{t("fields.title")}</h2>
                <button type="button" onClick={() => { setNotice(null); setDialog({ type: "field", field: null }); }}
                  className="inline-flex items-center justify-center py-2.5 px-4 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition">
                  + {t("fields.addField")}
                </button>
              </div>

              {farm.field_list.length === 0 ? (
                <p className="text-brand-muted text-sm">{t("fields.empty")}</p>
              ) : (
                <ul className="divide-y divide-brand-border">
                  {farm.field_list.map((field) => (
                    <li key={field.id} className="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                      <div className="flex items-start gap-3 min-w-0">
                        <span className="shrink-0 rounded-xl bg-brand-accent/10 text-brand-primary p-2"><SproutIcon /></span>
                        <div className="min-w-0">
                          <p className="font-bold break-words">{field.name}</p>
                          <p className="text-sm text-brand-dark">
                            {cropName(field.crop_detail, language)} · {tidyNumber(field.area_value)} {t(`units.${field.area_unit}`)}
                            {field.area_unit !== "acre" && (
                              <span className="text-brand-muted"> ({t("farms.totalAcres", { acres: tidyNumber(field.area_acres) })})</span>
                            )}
                          </p>
                          <p className="text-xs text-brand-muted">
                            {t("fields.plantedOn", { date: formatDate(field.planting_date) })}
                            {field.village && ` · ${field.village}`}
                            {field.latitude != null && ` · ${t("fields.hasLocation")}`}
                          </p>
                        </div>
                      </div>
                      <div className="flex flex-wrap gap-2 shrink-0">
                        <Link to={`/scan/new?field=${field.id}`} className={smallButton}>{t("fields.newScan")}</Link>
                        <Link to={`/scans?field=${field.id}`} className={smallButton}>{t("fields.scans")}</Link>
                        <Link to={`/fields/${field.id}/timeline`} className={smallButton}>{t("fields.timeline")}</Link>
                        <button type="button" className={smallButton} onClick={() => { setNotice(null); setDialog({ type: "field", field }); }}>
                          {t("fields.edit")}
                        </button>
                        <button type="button" className={`${smallButton} text-red-700`} onClick={() => setDialog({ type: "deleteField", field })}>
                          {t("farms.delete")}
                        </button>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </>
        )}
      </main>

      {dialog?.type === "editFarm" && (
        <FarmDialog farm={farm} onClose={close} onSaved={() => afterChange("farms.savedNotice")} />
      )}
      {dialog?.type === "deleteFarm" && (
        <ConfirmDelete
          title={t("farms.deleteFarm")}
          text={t("farms.deleteFarmText", { name: farm.name, count: farm.field_count })}
          onClose={close}
          onConfirm={async () => {
            await apiRequest(`/api/farms/${farm.id}/`, { method: "DELETE" });
            navigate("/farms", { replace: true });
          }}
        />
      )}
      {dialog?.type === "field" && (
        <FieldDialog farmId={farm.id} field={dialog.field} crops={crops} onClose={close}
          onSaved={() => afterChange(dialog.field ? "fields.savedNotice" : "fields.addedNotice")} />
      )}
      {dialog?.type === "deleteField" && (
        <ConfirmDelete
          title={t("fields.deleteField")}
          text={t("fields.deleteFieldText", { name: dialog.field.name })}
          onClose={close}
          onConfirm={async () => {
            await apiRequest(`/api/fields/${dialog.field.id}/`, { method: "DELETE" });
            await afterChange("fields.deletedNotice");
          }}
        />
      )}
    </div>
  );
}
