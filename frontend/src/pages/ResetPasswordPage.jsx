import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import PasswordChecklist from "../components/PasswordChecklist.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { KeyIcon } from "../components/icons.jsx";
import { apiPost } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { passwordMeetsRules } from "../lib/passwordRules.js";

// AS-04: the page opened from the reset link in the email.
export default function ResetPasswordPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const [searchParams] = useSearchParams();
  const uid = searchParams.get("uid") || "";
  const token = searchParams.get("token") || "";
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const [linkState, setLinkState] = useState(uid && token ? "checking" : "invalid");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [errors, setErrors] = useState({}); // field -> { key } or { text }
  const [formError, setFormError] = useState(null);
  const [saving, setSaving] = useState(false);
  const checked = useRef(false);

  // First check that the link can still be used.
  useEffect(() => {
    if (!uid || !token || checked.current) return;
    checked.current = true;
    apiPost("/api/auth/password-reset/check/", { uid, token })
      .then(() => setLinkState("valid"))
      .catch((err) => setLinkState(err.status === 400 ? "invalid" : "failed"));
  }, [uid, token]);

  const errorText = (field) => (errors[field] ? errors[field].text ?? t(errors[field].key) : undefined);

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError(null);
    const found = {};
    if (!passwordMeetsRules(password)) found.password = { key: "form.passwordRules" };
    if (confirm !== password) found.confirm = { key: "form.mismatch" };
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSaving(true);
    try {
      await apiPost("/api/auth/password-reset/confirm/", { uid, token, new_password: password });
      // The reset signs the account out everywhere, including this browser.
      if (user) await logout();
      navigate("/login", { replace: true, state: { noticeKey: "reset.done" } });
    } catch (err) {
      if (err.data?.code === "invalid_link") {
        setLinkState("invalid");
      } else if (err.data?.new_password) {
        setErrors({ password: { text: fieldErrors(err.data, i18n).new_password } });
      } else {
        setFormError(err);
      }
    } finally {
      setSaving(false);
    }
  }

  const headings = {
    checking: ["reset.checking", null],
    valid: ["reset.title", "reset.subtitle"],
    invalid: ["reset.invalidTitle", "reset.invalidText"],
    failed: ["reset.failedTitle", "reset.failedText"],
  };
  const [title, text] = headings[linkState];

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <div className="w-16 h-16 rounded-full bg-brand-accent/15 text-brand-primary flex items-center justify-center mb-5">
          <KeyIcon />
        </div>
        <h1 className="text-3xl font-bold tracking-tight mb-3">{t(title)}</h1>
        {text && <p className="text-brand-muted text-[15px] leading-relaxed">{t(text)}</p>}
      </header>

      {linkState === "valid" && (
        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          {formError && <StatusMessage tone="error">{friendlyError(formError, i18n)}</StatusMessage>}
          <div>
            <PasswordInput
              id="new_password"
              label={t("reset.newPassword")}
              placeholder={t("reset.newPassword")}
              autoComplete="new-password"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                setErrors((x) => ({ ...x, password: undefined }));
              }}
              error={errorText("password")}
            />
            <PasswordChecklist password={password} />
          </div>
          <PasswordInput
            id="confirm_password"
            label={t("reset.confirmPassword")}
            placeholder={t("reset.confirmPassword")}
            autoComplete="new-password"
            value={confirm}
            onChange={(e) => {
              setConfirm(e.target.value);
              setErrors((x) => ({ ...x, confirm: undefined }));
            }}
            error={errorText("confirm")}
          />
          <div className="pt-2">
            <Button type="submit" loading={saving}>
              {t("reset.submit")}
            </Button>
          </div>
        </form>
      )}

      {linkState === "invalid" && (
        <Link
          to="/forgot-password"
          className="w-full py-3.5 px-6 rounded-2xl font-bold text-base tracking-wide flex items-center justify-center bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition"
        >
          {t("reset.newLink")}
        </Link>
      )}

      <p className="mt-8 text-center text-sm text-brand-muted">
        {t("forgot.remember")}{" "}
        <Link to="/login" className="font-bold text-brand-primary hover:underline ms-1">
          {t("common.signIn")}
        </Link>
      </p>
    </AuthLayout>
  );
}
