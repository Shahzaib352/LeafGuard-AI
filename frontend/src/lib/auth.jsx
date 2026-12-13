import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { SIGNED_OUT_EVENT, apiGet, apiPost } from "./api.js";
import { clearTokens, getRefreshToken, setTokens } from "./tokens.js";

// Who is signed in (AS-03). Any page can read it with useAuth().
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(getRefreshToken()));

  // When the app opens, load the user if a saved session exists.
  useEffect(() => {
    if (!getRefreshToken()) return;
    apiGet("/api/auth/me/")
      .then(setUser)
      .catch(() => {
        clearTokens();
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  // If the session ends (for example the account was suspended), sign out here too.
  useEffect(() => {
    const onSignedOut = () => setUser(null);
    window.addEventListener(SIGNED_OUT_EVENT, onSignedOut);
    return () => window.removeEventListener(SIGNED_OUT_EVENT, onSignedOut);
  }, []);

  const login = useCallback(async (email, password) => {
    const data = await apiPost("/api/auth/login/", { email, password }, { auth: false });
    setTokens(data.access, data.refresh);
    setUser(data.user);
    return data.user;
  }, []);

  const logout = useCallback(async () => {
    const refresh = getRefreshToken();
    clearTokens();
    setUser(null);
    if (refresh) {
      try {
        await apiPost("/api/auth/logout/", { refresh }, { auth: false });
      } catch {
        // the tokens are already removed from this browser
      }
    }
  }, []);

  const value = useMemo(() => ({ user, loading, login, logout }), [user, loading, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}

export const ROLE_LABELS = {
  farmer: "Farmer",
  organisation: "Organisation",
  expert: "Expert",
  admin: "Administrator",
};

export const LANGUAGE_LABELS = { en: "English", ur: "Urdu" };
