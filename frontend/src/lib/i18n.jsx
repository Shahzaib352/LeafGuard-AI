import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { translations } from "./translations.js";

// English / Urdu switching (AS-05).
// - The chosen language is remembered in the browser.
// - When a user signs in, their saved preferred language is used (see auth.jsx).
// - Urdu pages are shown right to left.

const STORAGE_KEY = "leafguard.language";
export const LANGUAGES = ["en", "ur"];

function readSavedLanguage() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    return LANGUAGES.includes(saved) ? saved : "en";
  } catch {
    return "en";
  }
}

function lookup(language, key) {
  return key.split(".").reduce((node, part) => (node == null ? undefined : node[part]), translations[language]);
}

// Text for a key in a language. Falls back to English, then to the key itself.
export function translate(language, key, values) {
  let text = lookup(language, key);
  if (text === undefined) text = lookup("en", key);
  if (text === undefined) return key;
  if (typeof text === "string" && values) {
    text = text.replace(/\{(\w+)\}/g, (match, name) => (values[name] ?? match));
  }
  return text;
}

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [language, setLanguageState] = useState(readSavedLanguage);

  useEffect(() => {
    document.documentElement.lang = language;
    document.documentElement.dir = language === "ur" ? "rtl" : "ltr";
  }, [language]);

  const setLanguage = useCallback((next) => {
    if (!LANGUAGES.includes(next)) return;
    setLanguageState(next);
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // storage blocked: the language still changes for this visit
    }
  }, []);

  const value = useMemo(
    () => ({
      language,
      setLanguage,
      isRtl: language === "ur",
      t: (key, values) => translate(language, key, values),
      has: (key) => lookup(language, key) !== undefined,
    }),
    [language, setLanguage]
  );

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useLanguage() {
  return useContext(LanguageContext);
}
