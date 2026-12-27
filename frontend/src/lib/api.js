import { clearTokens, getAccessToken, getRefreshToken, setTokens } from "./tokens.js";

// Address of the Django backend. Empty while developing, because Vite
// forwards /api/... to the backend (see vite.config.js).
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

// Fired when the session can no longer be renewed, so the app can show the
// sign-in page.
export const SIGNED_OUT_EVENT = "leafguard:signed-out";

function send(path, { method, body, headers }, accessToken) {
  // Photos are sent as a form (FormData); everything else as JSON.
  const isForm = body instanceof FormData;
  return fetch(`${API_BASE_URL}${path}`, {
    method,
    headers: {
      Accept: "application/json",
      ...(body !== undefined && !isForm ? { "Content-Type": "application/json" } : {}),
      ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
      ...headers,
    },
    body: body === undefined ? undefined : isForm ? body : JSON.stringify(body),
  });
}

// Full address of an uploaded photo. On the laptop photos come from the
// backend's /media/ folder; on AWS they will come from S3 (a full https address).
export function mediaUrl(url) {
  if (!url) return "";
  return /^https?:\/\//.test(url) ? url : `${API_BASE_URL}${url}`;
}

// Gets a new access token with the refresh token. If several requests need a
// new token at the same time, they all wait for the same renewal.
let refreshing = null;
function renewAccessToken() {
  const refresh = getRefreshToken();
  if (!refresh) return Promise.resolve(null);
  if (!refreshing) {
    refreshing = send("/api/auth/token/refresh/", { method: "POST", body: { refresh }, headers: {} })
      .then(async (response) => {
        if (!response.ok) return null;
        const data = await response.json();
        setTokens(data.access, data.refresh ?? refresh);
        return data.access;
      })
      .catch(() => null)
      .finally(() => {
        refreshing = null;
      });
  }
  return refreshing;
}

/**
 * Sends a request to the backend and returns the JSON reply.
 * - Adds the login token when the user is signed in.
 * - If the token has expired, renews it once and tries again.
 * - Throws an error with .status and .data if the request fails.
 * Use { auth: false } for sign-in and sign-out requests.
 */
export async function apiRequest(path, { method = "GET", body, headers = {}, auth = true } = {}) {
  const options = { method, body, headers };
  let response = await send(path, options, auth ? getAccessToken() : null);

  if (response.status === 401 && auth && getRefreshToken()) {
    const newAccess = await renewAccessToken();
    if (newAccess) {
      response = await send(path, options, newAccess);
    } else {
      clearTokens();
      window.dispatchEvent(new Event(SIGNED_OUT_EVENT));
    }
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const error = new Error(data?.detail || `Request failed (${response.status})`);
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}

export const apiGet = (path, options) => apiRequest(path, options);
export const apiPost = (path, body, options) => apiRequest(path, { method: "POST", body, ...options });

/**
 * Downloads a file (for example the data export) and saves it on the device.
 * Uses the same sign-in and token renewal as apiRequest.
 */
export async function apiDownload(path, fallbackName) {
  let response = await send(path, { method: "GET", headers: { Accept: "*/*" } }, getAccessToken());
  if (response.status === 401 && getRefreshToken()) {
    const newAccess = await renewAccessToken();
    if (newAccess) {
      response = await send(path, { method: "GET", headers: { Accept: "*/*" } }, newAccess);
    } else {
      clearTokens();
      window.dispatchEvent(new Event(SIGNED_OUT_EVENT));
    }
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    const error = new Error(data?.detail || `Request failed (${response.status})`);
    error.status = response.status;
    error.data = data;
    throw error;
  }
  const match = /filename="?([^";]+)"?/.exec(response.headers.get("Content-Disposition") || "");
  const blob = await response.blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = match ? match[1] : fallbackName;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
}
