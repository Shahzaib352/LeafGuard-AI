import { useEffect, useRef, useState } from "react";

import { useLanguage } from "../lib/i18n.jsx";
import { liveCameraAvailable } from "../lib/scans.js";

const smallButton =
  "inline-flex items-center justify-center gap-2 text-sm font-semibold px-4 py-2.5 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface transition-colors";
const mainButton =
  "inline-flex items-center justify-center gap-2 py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition";

// DD-02: take a leaf photo with the camera.
// - Shows the live camera (the back camera on phones) and a "Take Photo" button.
// - If the browser cannot show a live camera (for example a phone on a
//   non-https address), it opens the phone's own camera app instead.
// - If camera permission is denied, it says so and offers upload instead.
// onCapture(file) is called with the photo; onUseUpload() switches to upload.
export default function CameraCapture({ onCapture, onUseUpload }) {
  const { t } = useLanguage();
  const video = useRef(null);
  const stream = useRef(null);
  const nativeInput = useRef(null);
  const [state, setState] = useState(liveCameraAvailable() ? "starting" : "native"); // starting | live | denied | failed | native

  useEffect(() => {
    if (state !== "starting") return undefined;
    let cancelled = false;
    navigator.mediaDevices
      .getUserMedia({ video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1080 } }, audio: false })
      .then((media) => {
        if (cancelled) {
          media.getTracks().forEach((track) => track.stop());
          return;
        }
        stream.current = media;
        if (video.current) video.current.srcObject = media;
        setState("live");
      })
      .catch((error) => {
        if (cancelled) return;
        setState(error?.name === "NotAllowedError" || error?.name === "SecurityError" ? "denied" : "failed");
      });
    return () => {
      cancelled = true;
    };
  }, [state]);

  // Turn the camera off when leaving the page or switching to upload.
  useEffect(() => () => stream.current?.getTracks().forEach((track) => track.stop()), []);

  function takePhoto() {
    const v = video.current;
    if (!v || !v.videoWidth) return;
    const canvas = document.createElement("canvas");
    canvas.width = v.videoWidth;
    canvas.height = v.videoHeight;
    canvas.getContext("2d").drawImage(v, 0, 0);
    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        stream.current?.getTracks().forEach((track) => track.stop());
        stream.current = null;
        onCapture(new File([blob], `camera-${Date.now()}.jpg`, { type: "image/jpeg" }));
      },
      "image/jpeg",
      0.92,
    );
  }

  if (state === "denied" || state === "failed") {
    return (
      <div className="rounded-2xl border border-red-200 bg-red-50 p-5 text-sm text-red-700 space-y-3" role="alert">
        <p>{t(state === "denied" ? "scan.cameraDenied" : "scan.cameraFailed")}</p>
        <div className="flex flex-wrap gap-2">
          <button type="button" className={smallButton} onClick={onUseUpload}>{t("scan.useUploadInstead")}</button>
          <button type="button" className={smallButton} onClick={() => setState("starting")}>{t("scan.tryCameraAgain")}</button>
        </div>
      </div>
    );
  }

  if (state === "native") {
    return (
      <div className="rounded-2xl border border-dashed border-brand-input-border bg-white p-8 text-center space-y-3">
        <p className="text-sm text-brand-muted">{t("scan.nativeCameraHint")}</p>
        <input ref={nativeInput} type="file" accept="image/jpeg,image/png" capture="environment" className="hidden"
          onChange={(e) => e.target.files?.[0] && onCapture(e.target.files[0])} data-testid="native-camera" />
        <button type="button" className={mainButton} onClick={() => nativeInput.current?.click()}>{t("scan.openCamera")}</button>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <div className="relative overflow-hidden rounded-2xl bg-black aspect-[4/3]">
        <video ref={video} autoPlay playsInline muted className="absolute inset-0 w-full h-full object-cover" data-testid="camera-video" />
        {state === "starting" && (
          <p className="absolute inset-0 flex items-center justify-center text-white/80 text-sm">{t("scan.cameraStarting")}</p>
        )}
        {/* Guide frame: helps the user put one leaf in the middle */}
        <div className="pointer-events-none absolute inset-[12%] rounded-3xl border-2 border-white/70" aria-hidden="true" />
      </div>
      <p className="text-xs text-brand-muted">{t("scan.cameraTip")}</p>
      <button type="button" className={`${mainButton} w-full`} onClick={takePhoto} disabled={state !== "live"}>
        {t("scan.takePhoto")}
      </button>
    </div>
  );
}
