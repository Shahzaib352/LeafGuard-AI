import { useState } from "react";
import { useNavigate } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import PasswordChecklist from "../components/PasswordChecklist.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { KeyIcon } from "../components/icons.jsx";
import { useAuth } from "../lib/auth.jsx";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { passwordMeetsRules } from "../lib/passwordRules.js";

// First sign-in of an expert: replace the admin's temporary password with their own.
export default function SetPasswordPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const { changePassword, logout } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ current: "", next: "", confirm: "" });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState(null);
  const [saving, setSaving] = useState(false);

  const update = (field, value) => {
    setForm((f) => ({ ...f, [field]: value }));
    setErrors((e) => ({ ...e, [field]: undefined }));
  };
  const errorText = (field) => (errors[field] ? errors[field].text ?? t(errors[field].key) : undefined);

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError(null);
    const found = {};
    if (!form.current) found.current = { key: "profile.currentRequired" };
    if (!passwordMeetsRules(form.next)) found.next = { key: "form.passwordRules" };
    if (form.confirm !== form.next) found.confirm = { key: "form.mismatch" };
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSaving(true);
    try {
      await changePassword(form.current, form.next);
      navigate("/", { replace: true });
    } catch (err) {
      if (err.status === 400) {
        const texts = fieldErrors(err.data, i18n);
        setErrors({
          current: texts.current_password ? { text: texts.current_password } : undefined,
          next: texts.new_password ? { text: texts.new_password } : undefined,
        });
      } else {
        setFormError(err);
      }
      setSaving(false);
    }
  }

  async function signOut() {
    await logout();
    navigate("/login", { replace: true });
  }

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <div className="w-16 h-16 rounded-full bg-brand-accent/15 text-brand-primary flex items-center justify-center mb-5">
          <KeyIcon />
        </div>
        <h1 className="text-3xl font-bold tracking-tight mb-3">{t("setPassword.title")}</h1>
        <p className="text-brand-muted text-[15px] leading-relaxed">{t("setPassword.subtitle")}</p>
      </header>

      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && <StatusMessage tone="error">{friendlyError(formError, i18n)}</StatusMessage>}
        <PasswordInput
          id="current_password"
          label={t("setPassword.temporary")}
          placeholder={t("setPassword.temporary")}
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
        <div className="pt-2">
          <Button type="submit" loading={saving}>
            {t("setPassword.submit")}
          </Button>
        </div>
      </form>

      <p className="mt-8 text-center text-sm">
        <button type="button" onClick={signOut} className="font-semibold text-brand-primary hover:underline">
          {t("common.signOut")}
        </button>
      </p>
    </AuthLayout>
  );
}
