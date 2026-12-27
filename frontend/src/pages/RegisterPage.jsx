import { useState } from "react";
import { Link, useNavigate } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import PasswordChecklist from "../components/PasswordChecklist.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { MailIcon, UserIcon } from "../components/icons.jsx";
import { apiPost } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { passwordMeetsRules } from "../lib/passwordRules.js";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// AS-01: Create an account with name, email, password and the privacy notice.
export default function RegisterPage() {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
    confirm_password: "",
    accept_privacy: false,
  });
  const [errors, setErrors] = useState({}); // field -> translation key or ready text
  const [formError, setFormError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function update(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
    setErrors((current) => ({ ...current, [field]: undefined }));
  }

  // Errors found on the page are stored as translation keys, so they change
  // language if the user switches.
  function checkForm() {
    const found = {};
    if (form.full_name.trim().length < 2) found.full_name = { key: "form.nameRequired" };
    if (!EMAIL_PATTERN.test(form.email.trim())) found.email = { key: "form.emailInvalid" };
    if (!passwordMeetsRules(form.password)) found.password = { key: "form.passwordRules" };
    if (form.confirm_password !== form.password) found.confirm_password = { key: "form.mismatch" };
    if (!form.accept_privacy) found.accept_privacy = { key: "errors.privacy_required" };
    return found;
  }

  const errorText = (field) => {
    const error = errors[field];
    if (!error) return undefined;
    return error.key ? t(error.key) : error.text;
  };

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");

    const found = checkForm();
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSubmitting(true);
    try {
      const result = await apiPost("/api/auth/register/", {
        full_name: form.full_name.trim(),
        email: form.email.trim(),
        password: form.password,
        accept_privacy: form.accept_privacy,
        preferred_language: language,
      });
      navigate("/check-email", { state: { email: result.email, pendingToken: result.pending_token, emailSent: result.email_sent } });
    } catch (error) {
      if (error.status === 400) {
        const texts = fieldErrors(error.data, i18n);
        setErrors(Object.fromEntries(Object.entries(texts).map(([field, text]) => [field, { text }])));
      } else {
        setFormError(friendlyError(error, i18n));
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AuthLayout showBack>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <h1 className="text-3xl sm:text-[34px] font-bold tracking-tight mb-2">{t("register.title")}</h1>
        <p className="text-brand-muted text-sm">{t("register.subtitle")}</p>
      </header>

      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && <StatusMessage tone="error">{formError}</StatusMessage>}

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

        <TextInput
          id="email"
          type="email"
          ltr
          label={t("form.email")}
          placeholder={t("form.email")}
          autoComplete="email"
          icon={<MailIcon />}
          value={form.email}
          onChange={(e) => update("email", e.target.value)}
          error={errorText("email")}
        />

        <div>
          <PasswordInput
            id="password"
            label={t("form.password")}
            placeholder={t("form.password")}
            autoComplete="new-password"
            value={form.password}
            onChange={(e) => update("password", e.target.value)}
            error={errorText("password")}
          />
          <PasswordChecklist password={form.password} />
        </div>

        <PasswordInput
          id="confirm_password"
          label={t("form.confirmPassword")}
          placeholder={t("form.confirmPassword")}
          autoComplete="new-password"
          value={form.confirm_password}
          onChange={(e) => update("confirm_password", e.target.value)}
          error={errorText("confirm_password")}
        />

        <div>
          <label className="flex items-start gap-3 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={form.accept_privacy}
              onChange={(e) => update("accept_privacy", e.target.checked)}
              aria-invalid={errors.accept_privacy ? "true" : undefined}
              className="mt-1 h-5 w-5 rounded-md border-brand-border accent-brand-primary shrink-0"
            />
            <span className="text-sm text-brand-dark">
              {t("register.privacyBefore")}
              <Link
                to="/privacy"
                target="_blank"
                rel="noopener"
                className="font-semibold underline underline-offset-4 decoration-brand-accent hover:text-brand-accent"
              >
                {t("register.privacyLink")}
              </Link>
              {t("register.privacyAfter")}
            </span>
          </label>
          {errors.accept_privacy && <p className="mt-1.5 text-sm text-red-600">{errorText("accept_privacy")}</p>}
        </div>

        <div className="pt-2">
          <Button type="submit" loading={submitting}>
            {t("register.submit")}
          </Button>
        </div>
      </form>

      <p className="mt-8 text-center text-sm font-medium">
        {t("register.haveAccount")}{" "}
        <Link
          to="/login"
          className="font-bold underline underline-offset-4 decoration-2 decoration-brand-primary hover:text-brand-accent ms-1"
        >
          {t("common.signIn")}
        </Link>
      </p>
    </AuthLayout>
  );
}
