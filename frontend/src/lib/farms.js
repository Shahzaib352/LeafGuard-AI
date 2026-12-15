// Helpers shared by the farm pages (FM-01, FM-02).

export const AREA_UNITS = ["acre", "kanal", "marla", "sq_ft"];

// The crop name in the page language.
export function cropName(crop, language) {
  if (!crop) return "";
  return language === "ur" ? crop.name_ur : crop.name_en;
}

// "2.5" instead of "2.50" or "2.5000".
export function tidyNumber(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "";
  return number.toLocaleString("en-US", { maximumFractionDigits: 2 });
}

// A position rounded to 2 decimal places (about 1 km), as the story asks.
export function roundLocation(value) {
  return Math.round(value * 100) / 100;
}
