import { useState } from "react";
import { Link } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { ArrowRightIcon, MailIcon } from "../components/icons.jsx";
import { apiPost } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// AS-04: ask for a password reset link (Figma "Forgot Password" screen).
export default function ForgotPasswordPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const [email, setEmail] = useState("");
  const [problem, setProblem] = useState(null); // "invalidEmail" or a request error
  const [sent, setSent] = useState(false);
  const [sending, setSending] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setProblem(null);
    if (!EMAIL_PATTERN.test(email.trim())) {
      setProblem("invalidEmail");
      return;
    }
    setSending(true);
    try {
      await apiPost("/api/auth/password-reset/", { email: email.trim() });
      setSent(true);
    } catch (err) {
      setProblem(err);
    } finally {
      setSending(false);
    }
  }

  const problemText = problem === "invalidEmail" ? t("form.emailInvalid") : problem ? friendlyError(problem, i18n) : undefined;

  return (
    <AuthLayout showBack>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <h1 className="text-3xl font-extrabold tracking-tight mb-3">{t("forgot.title")}</h1>
        <p className="text-[15px] leading-relaxed text-brand-muted max-w-[340px]">{t("forgot.subtitle")}</p>
      </header>

      {sent ? (
        <div className="space-y-4">
          <StatusMessage tone="success">{t("forgot.sent")}</StatusMessage>
          <p className="text-sm text-brand-muted text-center">
            {t("forgot.notReceived")}
            <button
              type="button"
              onClick={() => setSent(false)}
              className="font-semibold text-brand-primary underline underline-offset-4 hover:text-brand-accent"
            >
              {t("forgot.tryAgain")}
            </button>
            .
          </p>
        </div>
      ) : (
        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          <TextInput
            id="email"
            type="email"
            ltr
            label={t("form.email")}
            placeholder={t("form.email")}
            autoComplete="email"
            icon={<MailIcon />}
            value={email}
            onChange={(e) => {
              setEmail(e.target.value);
              setProblem(null);
            }}
            error={problemText}
          />
          <Button type="submit" loading={sending}>
            {t("forgot.submit")}
            {!sending && <ArrowRightIcon className="h-4 w-4 rtl:rotate-180" />}
          </Button>
        </form>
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
