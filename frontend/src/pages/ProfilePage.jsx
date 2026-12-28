import { useState } from "react";

import AppHeader from "../components/AppHeader.jsx";
import Dialog from "../components/Dialog.jsx";
import Button from "../components/Button.jsx";
import PasswordChecklist from "../components/PasswordChecklist.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { PhoneIcon, UserIcon } from "../components/icons.jsx";
import { apiDownload } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { LANGUAGES, useLanguage } from "../lib/i18n.jsx";
import { passwordMeetsRules } from "../lib/passwordRules.js";
import { formatDate } from "../lib/format.js";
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

// ET-10: optional consent to use leaf photos for model training. Saved as soon as it changes.
function ConsentCard() {
  const i18n = useLanguage();
  const { t } = i18n;
  const { user, saveProfile } = useAuth();
  const [saving, setSaving] = useState(false);
  const [result, setResult] = useState(null); // "saved" or a request error
  const on = Boolean(user.training_consent);

  async function toggle() {
    setSaving(true);
    setResult(null);
    try {
      await saveProfile({ training_consent: !on });
      setResult("saved");
    } catch (err) {
      setResult(err);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className={`${card} space-y-4`}>
      <div>
        <h2 className="font-bold text-lg">{t("dataPrivacy.consentTitle")}</h2>
        <p className="text-sm text-brand-muted">{t("dataPrivacy.consentText")}</p>
      </div>
      {result === "saved" && <StatusMessage tone="success">{t("dataPrivacy.consentSaved")}</StatusMessage>}
      {result && result !== "saved" && <StatusMessage tone="error">{friendlyError(result, i18n)}</StatusMessage>}
      <div className="flex items-center justify-between gap-4">
        <span id="consent-label" className="font-semibold text-sm">{t("dataPrivacy.consentLabel")}</span>
        <button
          type="button"
          role="switch"
          aria-checked={on}
          aria-labelledby="consent-label"
          disabled={saving}
          onClick={toggle}
          className={`shrink-0 inline-flex items-center gap-2 rounded-full px-1 py-1 w-24 transition focus:outline-none focus:ring-2 focus:ring-brand-accent focus:ring-offset-2 disabled:opacity-60 ${on ? "bg-brand-primary justify-end" : "bg-brand-input-border justify-start"}`}
        >
          {on && <span className="text-white text-xs font-bold px-2">{t("dataPrivacy.consentOn")}</span>}
          <span className="h-7 w-7 rounded-full bg-white shadow" aria-hidden="true" />
          {!on && <span className="text-brand-dark text-xs font-bold px-2">{t("dataPrivacy.consentOff")}</span>}
        </button>
      </div>
      <p className="text-xs text-brand-muted">
        {user.training_consent_updated_at
          ? t("dataPrivacy.consentChanged", { date: formatDate(user.training_consent_updated_at) })
          : t("dataPrivacy.consentNever")}
      </p>
    </section>
  );
}

// ER-05: play a sound when a new notification arrives. Saved as soon as it changes.
function SoundCard() {
  const i18n = useLanguage();
  const { t } = i18n;
  const { user, saveProfile } = useAuth();
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const on = user.notification_sound !== false;

  async function toggle() {
    setSaving(true);
    setError(null);
    try {
      await saveProfile({ notification_sound: !on });
    } catch (err) {
      setError(err);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className={`${card} space-y-3`}>
      {error && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}
      <div className="flex items-center justify-between gap-4">
        <div>
          <h2 id="sound-label" className="font-bold text-lg">{t("notify.soundTitle")}</h2>
          <p className="text-sm text-brand-muted">{t("notify.soundText")}</p>
        </div>
        <button type="button" role="switch" aria-checked={on} aria-labelledby="sound-label" disabled={saving} onClick={toggle} data-testid="sound-switch"
          className={`shrink-0 inline-flex items-center gap-2 rounded-full px-1 py-1 w-24 transition focus:outline-none focus:ring-2 focus:ring-brand-accent focus:ring-offset-2 disabled:opacity-60 ${on ? "bg-brand-primary justify-end" : "bg-brand-input-border justify-start"}`}>
          {on && <span className="text-white text-xs font-bold px-2">{t("dataPrivacy.consentOn")}</span>}
          <span className="h-7 w-7 rounded-full bg-white shadow" aria-hidden="true" />
          {!on && <span className="text-brand-dark text-xs font-bold px-2">{t("dataPrivacy.consentOff")}</span>}
        </button>
      </div>
    </section>
  );
}

// AS-10: confirm deletion with the password, after listing what will be deleted.
function DeleteAccountDialog({ onClose }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const { deleteAccount } = useAuth();
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await deleteAccount(password);
    } catch (err) {
      setError(err);
      setBusy(false);
    }
  }

  const passwordError = error?.status === 400 ? fieldErrors(error.data, i18n).password : undefined;

  return (
    <Dialog title={t("dataPrivacy.deleteTitle")} onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        <p className="text-sm text-brand-dark">{t("dataPrivacy.deleteIntro")}</p>
        <ul className="list-disc ps-5 text-sm text-brand-dark space-y-1">
          {t("dataPrivacy.deleteItems").split("|").map((item) => <li key={item}>{item}</li>)}
        </ul>
        <p className="text-sm text-brand-muted">{t("dataPrivacy.deleteExportTip")}</p>
        {error && !passwordError && <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>}
        <PasswordInput
          id="delete_password"
          label={t("dataPrivacy.deletePassword")}
          placeholder={t("dataPrivacy.deletePassword")}
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={passwordError}
        />
        <div className="flex flex-col sm:flex-row gap-3">
          <Button type="button" variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
          <Button type="submit" variant="danger" loading={busy} disabled={!password}>
            {t("dataPrivacy.deleteConfirm")}
          </Button>
        </div>
      </form>
    </Dialog>
  );
}

// AS-10: export my data, delete my account.
function DataCard() {
  const i18n = useLanguage();
  const { t } = i18n;
  const { user } = useAuth();
  const [exporting, setExporting] = useState(false);
  const [result, setResult] = useState(null); // "exported" or a request error
  const [deleting, setDeleting] = useState(false);
  const canDelete = user.role === "user";

  async function handleExport() {
    setExporting(true);
    setResult(null);
    try {
      await apiDownload("/api/auth/me/export/", "leafguard-data.zip");
      setResult("exported");
    } catch (err) {
      setResult(err);
    } finally {
      setExporting(false);
    }
  }

  return (
    <section className={`${card} space-y-4`}>
      <div>
        <h2 className="font-bold text-lg">{t("dataPrivacy.dataTitle")}</h2>
        <p className="text-sm text-brand-muted">{t("dataPrivacy.dataText")}</p>
      </div>
      {result === "exported" && <StatusMessage tone="success">{t("dataPrivacy.exportDone")}</StatusMessage>}
      {result && result !== "exported" && <StatusMessage tone="error">{friendlyError(result, i18n)}</StatusMessage>}
      <div>
        <Button variant="secondary" loading={exporting} onClick={handleExport}>{t("dataPrivacy.export")}</Button>
        <p className="text-xs text-brand-muted mt-2">{t("dataPrivacy.exportHint")}</p>
      </div>
      <div className="border-t border-brand-input-border pt-4">
        {canDelete ? (
          <Button variant="danger" onClick={() => setDeleting(true)}>{t("dataPrivacy.delete")}</Button>
        ) : (
          <p className="text-sm text-brand-muted">{t("dataPrivacy.deleteNotAllowed")}</p>
        )}
      </div>
      {deleting && <DeleteAccountDialog onClose={() => setDeleting(false)} />}
    </section>
  );
}

// AS-05: Profile page.
export default function ProfilePage() {
  const { t } = useLanguage();
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl font-bold tracking-tight mb-2">{t("profile.title")}</h1>
        <p className="text-brand-muted mb-8">{t("profile.subtitle")}</p>
        <div className="grid gap-6 lg:grid-cols-2 items-start">
          <DetailsForm />
          <PasswordForm />
          {user.role === "user" && <SoundCard />}
          {user.role === "user" && <ConsentCard />}
          <DataCard />
        </div>
      </main>
    </div>
  );
}
