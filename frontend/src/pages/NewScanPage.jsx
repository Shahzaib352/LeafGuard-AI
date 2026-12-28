import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import CameraCapture from "../components/CameraCapture.jsx";
import ScanOptions from "../components/ScanOptions.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet, apiRequest } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { checkPhoto, fileSize } from "../lib/scans.js";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-5 sm:p-6";
const smallButton =
  "inline-flex items-center justify-center gap-2 text-sm font-semibold px-4 py-2.5 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface transition-colors";

// DD-01 upload, DD-02 camera, DD-03 crop, FM-03 field: send a leaf photo.
export default function NewScanPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [mode, setMode] = useState(params.get("mode") === "camera" ? "camera" : "upload"); // upload | camera
  const [photo, setPhoto] = useState(null); // { file, url, source }
  const [photoError, setPhotoError] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [crops, setCrops] = useState([]);
  const [fields, setFields] = useState([]);
  const [options, setOptions] = useState({ crop: "", field: params.get("field") ?? "", cropFromField: false });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [sending, setSending] = useState(false);
  const fileInput = useRef(null);

  useEffect(() => {
    Promise.all([apiGet("/api/crops/"), apiGet("/api/fields/")])
      .then(([cropList, fieldList]) => {
        setCrops(cropList);
        setFields(fieldList);
        // Opened from a field's "New scan" link: use that field's crop.
        setOptions((current) => {
          const field = fieldList.find((f) => String(f.id) === current.field);
          if (!field) return { ...current, field: "" };
          return current.crop ? current : { ...current, crop: String(field.crop), cropFromField: true };
        });
      })
      .catch(setFormError);
  }, []);

  // Free the preview from memory when the photo changes.
  useEffect(() => () => photo && URL.revokeObjectURL(photo.url), [photo]);

  function acceptPhoto(file, source) {
    setFormError(null);
    setErrors({});
    const problem = checkPhoto(file);
    if (problem) {
      setPhotoError(t(problem));
      return;
    }
    setPhotoError(null);
    setPhoto({ file, url: URL.createObjectURL(file), source });
  }

  function switchMode(next) {
    setMode(next);
    setPhoto(null);
    setPhotoError(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (!photo) {
      setPhotoError(t("scan.photoRequired"));
      return;
    }
    setSending(true);
    setFormError(null);
    const form = new FormData();
    form.append("image", photo.file, photo.file.name || "leaf.jpg");
    form.append("source", photo.source);
    if (options.crop) form.append("crop", options.crop);
    if (options.field) form.append("field", options.field);
    try {
      const scan = await apiRequest("/api/scans/", { method: "POST", body: form });
      navigate(`/scans/${scan.id}`, { state: { noticeKey: "scanDetail.sentNotice" } });
    } catch (err) {
      if (err.status === 400) {
        const messages = fieldErrors(err.data, i18n);
        if (messages.image) setPhotoError(messages.image);
        setErrors(messages);
        if (!messages.image && !messages.crop && !messages.field) setFormError(err);
      } else setFormError(err);
      setSending(false);
    }
  }

  const tab = (name) =>
    `flex-1 py-2.5 rounded-xl text-sm font-bold transition-colors ${
      mode === name ? "bg-brand-primary text-white shadow-btn" : "text-brand-dark hover:bg-brand-surface"
    }`;

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-3xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{t("scan.title")}</h1>
        <p className="text-brand-muted mb-8">
          {t("scan.subtitle")}{" "}
          <Link to="/model-info" className="font-semibold text-brand-primary hover:underline">{t("scan.whatCanItDetect")}</Link>
        </p>

        <form onSubmit={handleSubmit} noValidate className="space-y-6">
          {formError && <StatusMessage tone="error">{friendlyError(formError, i18n)}</StatusMessage>}

          <section className={card}>
            <h2 className="font-bold text-lg mb-4">{t("scan.step1")}</h2>
            <div className="flex gap-1 p-1 rounded-2xl bg-brand-cream border border-brand-input-border mb-5" role="tablist">
              <button type="button" role="tab" aria-selected={mode === "upload"} className={tab("upload")} onClick={() => switchMode("upload")}>
                {t("scan.uploadTab")}
              </button>
              <button type="button" role="tab" aria-selected={mode === "camera"} className={tab("camera")} onClick={() => switchMode("camera")}>
                {t("scan.cameraTab")}
              </button>
            </div>

            {photo ? (
              <div className="space-y-3">
                <img src={photo.url} alt={t("scan.previewAlt")} className="w-full max-h-[28rem] object-contain rounded-2xl bg-brand-cream border border-brand-input-border" data-testid="photo-preview" />
                <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
                  <span className="text-brand-muted" dir="ltr">{fileSize(photo.file.size)}</span>
                  <button type="button" className={smallButton} onClick={() => setPhoto(null)}>
                    {t(photo.source === "camera" ? "scan.retake" : "scan.chooseAnother")}
                  </button>
                </div>
              </div>
            ) : mode === "camera" ? (
              <CameraCapture onCapture={(file) => acceptPhoto(file, "camera")} onUseUpload={() => switchMode("upload")} />
            ) : (
              <div
                onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
                onDragLeave={() => setDragging(false)}
                onDrop={(e) => { e.preventDefault(); setDragging(false); acceptPhoto(e.dataTransfer.files?.[0], "upload"); }}
                className={`rounded-2xl border-2 border-dashed p-8 sm:p-10 text-center transition-colors ${
                  dragging ? "border-brand-accent bg-brand-accent/5" : "border-brand-input-border bg-brand-cream/50"
                }`}
              >
                <p className="font-semibold mb-1">{t("scan.dropHere")}</p>
                <p className="text-sm text-brand-muted mb-4">{t("scan.fileRules")}</p>
                <input ref={fileInput} id="scan_file" type="file" accept="image/jpeg,image/png" className="hidden"
                  onChange={(e) => { acceptPhoto(e.target.files?.[0], "upload"); e.target.value = ""; }} />
                <button type="button" className={smallButton} onClick={() => fileInput.current?.click()}>{t("scan.choosePhoto")}</button>
              </div>
            )}
            {photoError && <p className="mt-3 text-sm text-red-600" role="alert">{photoError}</p>}
            <p className="mt-4 text-xs text-brand-muted">{t("scan.photoTips")}</p>
          </section>

          <section className={card}>
            <h2 className="font-bold text-lg mb-1">{t("scan.step2")}</h2>
            <p className="text-sm text-brand-muted mb-4">{t("scan.step2Hint")}</p>
            <ScanOptions crops={crops} fields={fields} value={options} onChange={setOptions} errors={errors} />
          </section>

          <Button type="submit" loading={sending} disabled={!photo}>{t(sending ? "scan.sending" : "scan.send")}</Button>
        </form>
      </main>
    </div>
  );
}
