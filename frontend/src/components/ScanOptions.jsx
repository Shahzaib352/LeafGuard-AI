import { useLanguage } from "../lib/i18n.jsx";
import { cropName } from "../lib/farms.js";
import { selectClass } from "../pages/AdminUsersPage.jsx";

const labelClass = "block text-sm font-semibold mb-1.5";

// Group fields by farm for the drop-down list.
function byFarm(fields) {
  const groups = new Map();
  for (const field of fields) {
    if (!groups.has(field.farm_name)) groups.set(field.farm_name, []);
    groups.get(field.farm_name).push(field);
  }
  return [...groups.entries()];
}

// DD-03 crop and FM-03 field choices, used when sending a scan and when
// changing it later. Choosing a field picks that field's crop (if no crop
// was chosen yet); the user can still change it.
export default function ScanOptions({ crops, fields, value, onChange, errors = {}, idPrefix = "scan" }) {
  const { t, language } = useLanguage();

  function chooseField(fieldId) {
    const next = { ...value, field: fieldId };
    const field = fields.find((f) => String(f.id) === fieldId);
    if (field && !value.crop && crops.some((c) => c.id === field.crop)) {
      next.crop = String(field.crop);
      next.cropFromField = true;
    }
    onChange(next);
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2">
      <div>
        <label htmlFor={`${idPrefix}_field`} className={labelClass}>{t("scan.field")}</label>
        <select id={`${idPrefix}_field`} value={value.field} onChange={(e) => chooseField(e.target.value)} className={`${selectClass} w-full`}>
          <option value="">{t("scan.noField")}</option>
          {byFarm(fields).map(([farmName, list]) => (
            <optgroup key={farmName} label={farmName}>
              {list.map((field) => (
                <option key={field.id} value={field.id}>{field.name} · {cropName(field.crop_detail, language)}</option>
              ))}
            </optgroup>
          ))}
        </select>
        {errors.field && <p className="mt-1.5 text-sm text-red-600">{errors.field}</p>}
        {fields.length === 0 && <p className="mt-1.5 text-xs text-brand-muted">{t("scan.noFieldsYet")}</p>}
      </div>
      <div>
        <label htmlFor={`${idPrefix}_crop`} className={labelClass}>{t("scan.crop")}</label>
        <select id={`${idPrefix}_crop`} value={value.crop} onChange={(e) => onChange({ ...value, crop: e.target.value, cropFromField: false })}
          className={`${selectClass} w-full`}>
          <option value="">{t("scan.cropNotSure")}</option>
          {crops.map((crop) => (
            <option key={crop.id} value={crop.id}>{cropName(crop, language)}</option>
          ))}
        </select>
        {errors.crop && <p className="mt-1.5 text-sm text-red-600">{errors.crop}</p>}
        <p className="mt-1.5 text-xs text-brand-muted">{t(value.cropFromField ? "scan.cropFromField" : "scan.cropHint")}</p>
      </div>
    </div>
  );
}
