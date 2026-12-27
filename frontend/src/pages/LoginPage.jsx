import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import ResendVerification from "../components/ResendVerification.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { MailIcon } from "../components/icons.jsx";
import { useAuth } from "../lib/auth.jsx";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

// AS-03: sign in with email and password (Figma "Welcome Back" screen).
export default function LoginPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const { login, signOutNotice } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  // { missing: true } or { error, email } - turned into text when shown,
  // so it follows the chosen language.
  const [problem, setProblem] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    setProblem(null);

    if (!email.trim() || !password) {
      setProblem({ missing: true });
      return;
    }

    setSubmitting(true);
    try {
      await login(email.trim(), password);
      navigate(location.state?.from || "/", { replace: true });
    } catch (error) {
      setProblem({ error, email: error.data?.email });
    } finally {
      setSubmitting(false);
    }
  }

  const problemText = problem?.missing ? t("form.missingLogin") : problem ? friendlyError(problem.error, i18n) : "";
  const notVerified = problem?.error?.data?.code === "email_not_verified";
  const noticeKey = location.state?.noticeKey || signOutNotice;

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <h1 className="text-3xl sm:text-[34px] font-bold tracking-tight mb-2">{t("login.title")}</h1>
        <p className="text-brand-muted text-sm">{t("login.subtitle")}</p>
      </header>

      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {/* Message passed from another page, for example after a password reset (AS-04). */}
        {!problem && noticeKey && <StatusMessage tone="success">{t(noticeKey)}</StatusMessage>}
        {problem && <StatusMessage tone="error">{problemText}</StatusMessage>}

        <TextInput
          id="email"
          type="email"
          ltr
          label={t("form.email")}
          placeholder={t("form.email")}
          autoComplete="email"
          icon={<MailIcon />}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <PasswordInput
          id="password"
          label={t("form.password")}
          placeholder={t("form.password")}
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <div className="flex justify-end pt-1">
          <Link to="/forgot-password" className="text-sm font-semibold text-brand-dark hover:text-brand-accent transition-colors">
            {t("login.forgot")}
          </Link>
        </div>

        <div className="pt-2">
          <Button type="submit" loading={submitting}>
            {t("common.signIn")}
          </Button>
        </div>
      </form>

      {notVerified && (
        <div className="mt-6">
          <p className="text-sm text-brand-muted text-center mb-3">{t("login.noVerifyEmail")}</p>
          <ResendVerification email={problem.email} />
        </div>
      )}

      <p className="mt-8 text-center text-sm font-medium">
        {t("login.noAccount")}{" "}
        <Link
          to="/register"
          className="font-bold underline underline-offset-4 decoration-2 decoration-brand-primary hover:text-brand-accent ms-1"
        >
          {t("common.signUp")}
        </Link>
      </p>
    </AuthLayout>
  );
}
