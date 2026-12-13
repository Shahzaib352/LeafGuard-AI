// Address of the Django backend. Empty while developing, because Vite
// forwards /api/... to the backend (see vite.config.js).
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

/**
 * Sends a request to the backend and returns the JSON reply.
 * Throws an error with the backend's message if the request fails.
 */
export async function apiRequest(path, { method = "GET", body, headers = {} } = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers: {
      Accept: "application/json",
      ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      ...headers,
    },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const error = new Error(data?.detail || `Request failed (${response.status})`);
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}

export const apiGet = (path) => apiRequest(path);
export const apiPost = (path, body) => apiRequest(path, { method: "POST", body });
