// Helpers for leaf photos (DD-01, DD-02).

export const MAX_PHOTO_BYTES = 10 * 1024 * 1024;
const ALLOWED_TYPES = ["image/jpeg", "image/png"];

// Returns a translation key for a problem with the chosen file, or null if it is fine.
export function checkPhoto(file) {
  if (!file) return "scan.photoRequired";
  const name = file.name?.toLowerCase() ?? "";
  const typeOk = ALLOWED_TYPES.includes(file.type) || /\.(jpe?g|png)$/.test(name);
  if (!typeOk) return "errors.image_wrong_type";
  if (file.size > MAX_PHOTO_BYTES) return "errors.image_too_large";
  return null;
}

// "2.4 MB" or "640 KB".
export function fileSize(bytes) {
  return bytes >= 1024 * 1024 ? `${(bytes / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

// The live camera only works on https:// addresses or on localhost.
export function liveCameraAvailable() {
  return Boolean(window.isSecureContext && navigator.mediaDevices?.getUserMedia);
}
