// Picks the English or Urdu text of a knowledge-base item.
export const pick = (item, field, language) => item?.[`${field}_${language === "ur" ? "ur" : "en"}`] ?? "";
