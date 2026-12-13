// Dates shown like "13 Dec 2026" in both languages (numbers stay in English digits).
export function formatDate(value) {
  if (!value) return "";
  return new Date(value).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
}
