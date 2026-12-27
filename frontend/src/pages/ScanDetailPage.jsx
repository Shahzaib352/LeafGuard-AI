import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router";

import AdvisoryNotice from "../components/AdvisoryNotice.jsx";
import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import Dialog from "../components/Dialog.jsx";
import { BackIcon } from "../components/FarmIcons.jsx";
import ScanOptions from "../components/ScanOptions.jsx";
import ScanStatus from "../components/ScanStatus.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet, apiRequest, mediaUrl } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { cropName } from "../lib/farms.js";
import { useLanguage } from "../lib/i18n.jsx";
import { pick } from "../lib/knowledge.js";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-5 sm:p-6";
const smallButton =
  "text-sm font-semibold px-3 py-2 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface transition-colors";

function formatDateTime(value) {
  return new Date(value).toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
}

// One scan: the photo, its status, and its crop and field. FM-03: the field
// (and crop) can be chosen or changed here after sending.
export default function ScanDetailPage() {
  const { scanId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [scan, setScan] = useState(null);
  const [crops, setCrops] = useState([]);
  const [fields, setFields] = useState([]);
  const [loadError, setLoadError] = useState(null);
  const [editing, setEditing] = useState(false);
  const [options, setOptions] = useState({ crop: "", field: "", cropFromField: false });
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState(null);
  const [notice, setNotice] = useState(location.state?.noticeKey ?? null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState(null);
  const [disease, setDisease] = useState(null);

  // DD-09: description and symptoms of the detected disease, from the knowledge base.
  const diseaseId = scan?.status === "analysed" ? scan?.disease : null;
  useEffect(() => {
    if (!diseaseId) return;
    apiGet(`/api/diseases/${diseaseId}/`).then(setDisease).catch(() => setDisease(null));
  }, [diseaseId]);

  useEffect(() => {
    apiGet(`/api/scans/${scanId}/`).then(setScan).catch(setLoadError);
    apiGet("/api/crops/").then(setCrops).catch(() => setCrops([]));
    apiGet("/api/fields/").then(setFields).catch(() => setFields([]));
  }, [scanId]);

  function startEditing() {
    setOptions({ crop: scan.crop ? String(scan.crop) : "", field: scan.field ? String(scan.field) : "", cropFromField: false });
    setErrors({});
    setSaveError(null);
    setNotice(null);
    setEditing(true);
  }

  async function save(event) {
    event.preventDefault();
    setSaving(true);
    setSaveError(null);
    try {
      const updated = await apiRequest(`/api/scans/${scan.id}/`, {
        method: "PATCH",
        body: { crop: options.crop ? Number(options.crop) : null, field: options.field ? Number(options.field) : null },
      });
      setScan(updated);
      setEditing(false);
      setNotice("scanDetail.savedNotice");
    } catch (err) {
      if (err.status === 400) setErrors(fieldErrors(err.data, i18n));
      else setSaveError(err);
    } finally {
      setSaving(false);
    }
  }

  async function remove() {
    setDeleteError(null);
    try {
      await apiRequest(`/api/scans/${scan.id}/`, { method: "DELETE" });
      navigate("/scans", { replace: true });
    } catch (err) {
      setDeleteError(err);
    }
  }

  const back = (
    <Link to="/scans" className="inline-flex items-center gap-1 text-sm font-semibold text-brand-muted hover:text-brand-dark mb-4">
      <BackIcon />{t("scanDetail.back")}
    </Link>
  );

  if (loadError) {
    return (
      <div className="min-h-screen bg-brand-cream">
        <AppHeader />
        <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
          {back}
          <StatusMessage tone="error">{loadError.status === 404 ? t("scanDetail.notFound") : friendlyError(loadError, i18n)}</StatusMessage>
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        {back}
        {!scan && <p className="text-brand-muted">{t("farms.loading")}</p>}
        {scan && (
          <>
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-6">{t("scanDetail.title")}</h1>
            {notice && <div className="mb-6"><StatusMessage tone="success">{t(notice)}</StatusMessage></div>}

            <div className="grid gap-6 md:grid-cols-2">
              <img src={mediaUrl(scan.image_url)} alt={t("scans.photoAlt")}
                className="w-full rounded-2xl border border-brand-input-border bg-white object-contain max-h-[32rem]" data-testid="scan-photo" />

              <div className="space-y-5">
                <section className={card}>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <h2 className="font-bold text-lg">{t("scanDetail.result")}</h2>
                    <ScanStatus status={scan.status} />
                  </div>
                  {scan.status === "analysed" && scan.disease_detail ? (
                    <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm" data-testid="scan-result">
                      <dt className="text-brand-muted">{t("scanDetail.disease")}</dt>
                      <dd className="font-bold">{language === "ur" ? scan.disease_detail.name_ur : scan.disease_detail.name_en}</dd>
                      {scan.confidence && (<>
                        <dt className="text-brand-muted">{t("scanDetail.confidence")}</dt>
                        <dd>{Math.round(Number(scan.confidence) * 100)}%</dd>
                      </>)}
                      {scan.severity && (<>
                        <dt className="text-brand-muted">{t("scanDetail.severity")}</dt>
                        <dd>{t(`severity.${scan.severity}`)}</dd>
                      </>)}
                    </dl>
                  ) : (
                    <p className="text-sm text-brand-muted">{t("scanDetail.waitingText")}</p>
                  )}
                  {disease && (
                    <div className="mt-4 border-t border-brand-input-border pt-4 space-y-3" data-testid="disease-info">
                      <p className="text-sm">{pick(disease, "description", language)}</p>
                      <div>
                        <p className="text-sm font-bold mb-1">{t("knowledge.symptoms")}</p>
                        <ul className="list-disc ps-5 text-sm space-y-1">
                          {disease[`symptoms_${language === "ur" ? "ur" : "en"}`].map((line) => <li key={line}>{line}</li>)}
                        </ul>
                      </div>
                      <Link to={`/diseases/${disease.id}#advice`} className="inline-block text-sm font-bold text-brand-primary hover:underline">
                        {t("knowledge.seeAdvice")}
                      </Link>
                    </div>
                  )}
                  <AdvisoryNotice className="mt-4" />
                </section>

                <section className={card}>
                  <div className="flex items-center justify-between gap-2 mb-4">
                    <h2 className="font-bold text-lg">{t("scanDetail.details")}</h2>
                    {!editing && <button type="button" className={smallButton} onClick={startEditing}>{t("scanDetail.change")}</button>}
                  </div>

                  {editing ? (
                    <form onSubmit={save} className="space-y-4">
                      {saveError && <StatusMessage tone="error">{friendlyError(saveError, i18n)}</StatusMessage>}
                      <ScanOptions crops={crops} fields={fields} value={options} onChange={setOptions} errors={errors} idPrefix="edit" />
                      <div className="flex flex-col sm:flex-row gap-3">
                        <Button variant="secondary" onClick={() => setEditing(false)}>{t("adminUsers.cancel")}</Button>
                        <Button type="submit" loading={saving}>{t("farms.save")}</Button>
                      </div>
                    </form>
                  ) : (
                    <dl className="space-y-3 text-sm">
                      {[
                        [t("scan.crop"), scan.crop_detail ? cropName(scan.crop_detail, language) : t("scans.cropUnknown")],
                        [t("scan.field"), scan.field_detail ? `${scan.field_detail.farm_name} · ${scan.field_detail.name}` : t("scans.noField")],
                        [t("scanDetail.sent"), formatDateTime(scan.created_at), true],
                        [t("scanDetail.source"), t(`scanSource.${scan.source}`)],
                      ].map(([label, value, ltr]) => (
                        <div key={label} className="flex justify-between gap-4">
                          <dt className="text-brand-muted">{label}</dt>
                          <dd className="font-medium text-end break-words" dir={ltr ? "ltr" : undefined}>{value}</dd>
                        </div>
                      ))}
                    </dl>
                  )}
                  {!editing && !scan.field && fields.length > 0 && (
                    <p className="mt-4 text-xs text-brand-muted">{t("scanDetail.linkHint")}</p>
                  )}
                </section>

                <button type="button" className={`${smallButton} text-red-700`} onClick={() => setDeleting(true)}>{t("scanDetail.delete")}</button>
              </div>
            </div>
          </>
        )}
      </main>

      {deleting && (
        <Dialog title={t("scanDetail.delete")} onClose={() => setDeleting(false)}>
          <p className="text-sm mb-5">{t("scanDetail.deleteText")}</p>
          {deleteError && <div className="mb-4"><StatusMessage tone="error">{friendlyError(deleteError, i18n)}</StatusMessage></div>}
          <div className="flex flex-col sm:flex-row gap-3">
            <Button variant="secondary" onClick={() => setDeleting(false)}>{t("adminUsers.cancel")}</Button>
            <Button variant="danger" onClick={remove}>{t("farms.delete")}</Button>
          </div>
        </Dialog>
      )}
    </div>
  );
}
