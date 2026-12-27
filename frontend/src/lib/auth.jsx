import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { SIGNED_OUT_EVENT, apiGet, apiPost, apiRequest } from "./api.js";
import { useLanguage } from "./i18n.jsx";
import { clearTokens, getRefreshToken, setTokens } from "./tokens.js";

// Who is signed in (AS-03). Any page can read it with useAuth().
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const { setLanguage } = useLanguage();
  const [user, setUser] = useState(null);
  // A message for the sign-in page after the account was deleted (AS-10).
  const [signOutNotice, setSignOutNotice] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(getRefreshToken()));

  // Keeps the user and uses their saved language (AS-05).
  const applyUser = useCallback(
    (nextUser) => {
      setUser(nextUser);
      if (nextUser?.preferred_language) setLanguage(nextUser.preferred_language);
    },
    [setLanguage]
  );

  // When the app opens, load the user if a saved session exists.
  useEffect(() => {
    if (!getRefreshToken()) return;
    apiGet("/api/auth/me/")
      .then(applyUser)
      .catch(() => {
        clearTokens();
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, [applyUser]);

  // If the session ends (for example the account was suspended), sign out here too.
  useEffect(() => {
    const onSignedOut = () => setUser(null);
    window.addEventListener(SIGNED_OUT_EVENT, onSignedOut);
    return () => window.removeEventListener(SIGNED_OUT_EVENT, onSignedOut);
  }, []);

  const login = useCallback(
    async (email, password) => {
      const data = await apiPost("/api/auth/login/", { email, password }, { auth: false });
      setTokens(data.access, data.refresh);
      setSignOutNotice(null);
      applyUser(data.user);
      return data.user;
    },
    [applyUser]
  );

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

  // AS-05: save name, phone or language. The new details show straight away.
  const saveProfile = useCallback(
    async (changes) => {
      const updated = await apiRequest("/api/auth/me/", { method: "PATCH", body: changes });
      applyUser(updated);
      return updated;
    },
    [applyUser]
  );

  // AS-05: change the password. This device keeps working with the new tokens.
  const changePassword = useCallback(async (currentPassword, newPassword) => {
    const data = await apiPost("/api/auth/change-password/", {
      current_password: currentPassword,
      new_password: newPassword,
    });
    setTokens(data.access, data.refresh);
    // An expert's temporary password has now been replaced.
    setUser((current) => (current ? { ...current, must_change_password: false } : current));
    return data;
  }, []);

  // AS-10: delete the account after the password is confirmed, then sign out here.
  const deleteAccount = useCallback(async (password) => {
    await apiPost("/api/auth/me/delete/", { password });
    clearTokens();
    setSignOutNotice("dataPrivacy.deleted");
    setUser(null); // the page guard then opens the sign-in page
  }, []);

  const value = useMemo(
    () => ({ user, loading, signOutNotice, login, logout, saveProfile, changePassword, deleteAccount }),
    [user, loading, signOutNotice, login, logout, saveProfile, changePassword, deleteAccount]
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
