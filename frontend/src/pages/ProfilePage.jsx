import { useState } from "react";

import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import PasswordChecklist from "../components/PasswordChecklist.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { PhoneIcon, UserIcon } from "../components/icons.jsx";
import { useAuth } from "../lib/auth.jsx";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { LANGUAGES, useLanguage } from "../lib/i18n.jsx";
import { passwordMeetsRules } from "../lib/passwordRules.js";
import { formatPhone } from "../lib/phone.js";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6 sm:p-7";

// AS-05 (part 1): name, mobile number and language.
function DetailsForm() {
  const i18n = useLanguage();
  const { t } = i18n;
  const { user, saveProfile } = useAuth();
  const [form, setForm] = useState({
    full_name: user.full_name,
    phone: formatPhone(user.phone),
    preferred_language: user.preferred_language,
  });
  const [errors, setErrors] = useState({});
  const [result, setResult] = useState(null); // "saved" or a request error
  const [saving, setSaving] = useState(false);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
    setErrors((e) => ({ ...e, [field]: undefined }));
    setResult(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setResult(null);
    if (form.full_name.trim().length < 2) {
      setErrors({ full_name: { key: "form.nameRequired" } });
      return;
    }
    setSaving(true);
    try {
      const updated = await saveProfile({
        full_name: form.full_name.trim(),
        phone: form.phone.trim(),
        preferred_language: form.preferred_language,
      });
      // Show the saved values, for example the phone number in its standard form.
      setForm({
        full_name: updated.full_name,
        phone: formatPhone(updated.phone),
        preferred_language: updated.preferred_language,
      });
      setResult("saved");
    } catch (err) {
      if (err.status === 400) {
        const texts = fieldErrors(err.data, i18n);
        setErrors(Object.fromEntries(Object.entries(texts).map(([f, text]) => [f, { text }])));
      } else {
        setResult(err);
      }
    } finally {
      setSaving(false);
    }
  }

  const errorText = (field) => (errors[field] ? errors[field].text ?? t(errors[field].key) : undefined);

  return (
    <form onSubmit={handleSubmit} noValidate className={`${card} space-y-5`}>
      <div>
        <h2 className="font-bold text-lg">{t("profile.detailsTitle")}</h2>
      </div>

      {result === "saved" && <StatusMessage tone="success">{t("profile.saved")}</StatusMessage>}
      {result && result !== "saved" && <StatusMessage tone="error">{friendlyError(result, i18n)}</StatusMessage>}

      <div>
        <p className="text-sm text-brand-muted mb-1.5">{t("home.email")}</p>
        <p className="font-medium" dir="ltr">{user.email}</p>
        <p className="text-xs text-brand-muted mt-1">{t("profile.emailFixed")}</p>
      </div>

      <div>
        <p className="text-sm text-brand-muted mb-1.5">{t("form.fullName")}</p>
        <TextInput
          id="full_name"
          label={t("form.fullName")}
          placeholder={t("form.fullName")}
          autoComplete="name"
          icon={<UserIcon />}
          value={form.full_name}
          onChange={(e) => update("full_name", e.target.value)}
          error={errorText("full_name")}
        />
      </div>

      <div>
        <p className="text-sm text-brand-muted mb-1.5">{t("profile.phone")}</p>
        <TextInput
          id="phone"
          type="tel"
          ltr
          inputMode="tel"
          label={t("profile.phone")}
          placeholder="0300 1234567"
          autoComplete="tel"
          icon={<PhoneIcon />}
          value={form.phone}
          onChange={(e) => update("phone", e.target.value)}
          error={errorText("phone")}
        />
        {!errors.phone && <p className="text-xs text-brand-muted mt-1.5">{t("profile.phoneHint")}</p>}
      </div>

      <fieldset>
        <legend className="text-sm text-brand-muted mb-1">{t("profile.languageTitle")}</legend>
        <p className="text-xs text-brand-muted mb-3">{t("profile.languageText")}</p>
        <div className="grid grid-cols-2 gap-3">
          {LANGUAGES.map((code) => {
            const selected = form.preferred_language === code;
            return (
              <label
                key={code}
                className={`flex items-center gap-3 border rounded-2xl px-4 py-3 cursor-pointer transition-colors ${
                  selected ? "border-brand-primary bg-brand-accent/10" : "border-brand-input-border bg-white hover:bg-brand-surface"
                }`}
              >
                <input
                  type="radio"
                  name="preferred_language"
                  value={code}
                  checked={selected}
                  onChange={() => update("preferred_language", code)}
                  className="accent-brand-primary h-4 w-4"
                />
                <span lang={code} className="font-semibold">
                  {code === "ur" ? "اردو" : "English"}
                </span>
              </label>
            );
          })}
        </div>
      </fieldset>

      <Button type="submit" loading={saving}>
        {t("profile.save")}
      </Button>
    </form>
  );
}

// AS-05 (part 2): change the password while signed in.
function PasswordForm() {
  const i18n = useLanguage();
  const { t } = i18n;
  const { changePassword } = useAuth();
  const empty = { current: "", next: "", confirm: "" };
  const [form, setForm] = useState(empty);
  const [errors, setErrors] = useState({});
  const [result, setResult] = useState(null);
  const [saving, setSaving] = useState(false);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
    setErrors((e) => ({ ...e, [field]: undefined }));
    setResult(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setResult(null);
    const found = {};
    if (!form.current) found.current = { key: "profile.currentRequired" };
    if (!passwordMeetsRules(form.next)) found.next = { key: "form.passwordRules" };
    if (form.confirm !== form.next) found.confirm = { key: "form.mismatch" };
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSaving(true);
    try {
      await changePassword(form.current, form.next);
      setForm(empty);
      setResult("changed");
    } catch (err) {
      if (err.status === 400) {
        const texts = fieldErrors(err.data, i18n);
        setErrors({
          current: texts.current_password ? { text: texts.current_password } : undefined,
          next: texts.new_password ? { text: texts.new_password } : undefined,
        });
      } else {
        setResult(err);
      }
    } finally {
      setSaving(false);
    }
  }

  const errorText = (field) => (errors[field] ? errors[field].text ?? t(errors[field].key) : undefined);

  return (
    <form onSubmit={handleSubmit} noValidate className={`${card} space-y-4`}>
      <div>
        <h2 className="font-bold text-lg">{t("profile.passwordTitle")}</h2>
        <p className="text-sm text-brand-muted">{t("profile.passwordText")}</p>
      </div>

      {result === "changed" && <StatusMessage tone="success">{t("profile.passwordChanged")}</StatusMessage>}
      {result && result !== "changed" && <StatusMessage tone="error">{friendlyError(result, i18n)}</StatusMessage>}

      <PasswordInput
        id="current_password"
        label={t("profile.currentPassword")}
        placeholder={t("profile.currentPassword")}
        autoComplete="current-password"
        value={form.current}
        onChange={(e) => update("current", e.target.value)}
        error={errorText("current")}
      />
      <div>
        <PasswordInput
          id="new_password"
          label={t("profile.newPassword")}
          placeholder={t("profile.newPassword")}
          autoComplete="new-password"
          value={form.next}
          onChange={(e) => update("next", e.target.value)}
          error={errorText("next")}
        />
        <PasswordChecklist password={form.next} />
      </div>
      <PasswordInput
        id="confirm_new_password"
        label={t("profile.confirmPassword")}
        placeholder={t("profile.confirmPassword")}
        autoComplete="new-password"
        value={form.confirm}
        onChange={(e) => update("confirm", e.target.value)}
        error={errorText("confirm")}
      />
      <div className="pt-1">
        <Button type="submit" variant="secondary" loading={saving}>
          {t("profile.changePassword")}
        </Button>
      </div>
    </form>
  );
}

// AS-05: Profile page.
export default function ProfilePage() {
  const { t } = useLanguage();

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl font-bold tracking-tight mb-2">{t("profile.title")}</h1>
        <p className="text-brand-muted mb-8">{t("profile.subtitle")}</p>
        <div className="grid gap-6 lg:grid-cols-2 items-start">
          <DetailsForm />
          <PasswordForm />
        </div>
      </main>
    </div>
  );
}
