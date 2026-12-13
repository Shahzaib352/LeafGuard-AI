// Keeps the login tokens (AS-03) in the browser so the user stays signed in
// after refreshing the page. Signing out removes them.

const ACCESS_KEY = "leafguard.access";
const REFRESH_KEY = "leafguard.refresh";

function read(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null; // storage blocked, for example in some private windows
  }
}

function write(key, value) {
  try {
    if (value) localStorage.setItem(key, value);
    else localStorage.removeItem(key);
  } catch {
    // storage blocked: the user will need to sign in again after a refresh
  }
}

export const getAccessToken = () => read(ACCESS_KEY);
export const getRefreshToken = () => read(REFRESH_KEY);

export function setTokens(access, refresh) {
  write(ACCESS_KEY, access);
  write(REFRESH_KEY, refresh);
}

export function clearTokens() {
  write(ACCESS_KEY, null);
  write(REFRESH_KEY, null);
}
