// Turns failed requests into messages in the user's language (AS-05).
// i18n is the object from useLanguage(): { t, has, language }.

// One message for the whole request (connection, server, limits, sign-in problems).
export function friendlyError(error, i18n) {
  const { t, has } = i18n;
  if (!error?.status) return t("errors.network");
  const code = error.data?.code;
  if (code && has(`errors.${code}`)) return t(`errors.${code}`);
  if (error.status === 429) return t("errors.throttled");
  if (error.status >= 500) return t("errors.server");
  return t("errors.unknown");
}

// One message per form field, using the codes the backend sends in "error_codes".
export function fieldErrors(data, i18n) {
  const { t, has, language } = i18n;
  const result = {};
  if (!data || typeof data !== "object") return result;

  for (const [field, messages] of Object.entries(data)) {
    if (["error_codes", "code", "detail"].includes(field)) continue;
    const list = Array.isArray(messages) ? messages : [String(messages)];
    const codes = data.error_codes?.[field] || [];
    result[field] = list
      .map((message, index) => {
        const code = codes[index];
        if (code && has(`errors.${code}`)) return t(`errors.${code}`);
        return language === "en" ? message : t("errors.fieldGeneric");
      })
      .join(" ");
  }
  return result;
}
