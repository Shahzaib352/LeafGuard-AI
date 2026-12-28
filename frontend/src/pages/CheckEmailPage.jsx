import { useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Logo from "../components/Logo.jsx";
import ResendVerification from "../components/ResendVerification.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { MailIcon } from "../components/icons.jsx";
import { apiGet } from "../lib/api.js";
import { useLanguage } from "../lib/i18n.jsx";

const CHECK_EVERY_MS = 5000;
const STOP_AFTER_MS = 30 * 60 * 1000;

// Shown after registration (AS-01): tells the user to open the verification email (AS-02).
export default function CheckEmailPage() {
  const { t } = useLanguage();
  const location = useLocation();
  const navigate = useNavigate();
  const email = location.state?.email || "";
  const pendingToken = location.state?.pendingToken;
  const emailSent = location.state?.emailSent !== false;

  // If the link is opened on another device (for example a phone), this screen
  // notices it and moves to Sign In by itself.
  useEffect(() => {
    if (!pendingToken) return undefined;
    const started = Date.now();
    let stopped = false;
    async function check() {
      if (stopped) return;
      try {
        const result = await apiGet(`/api/auth/verification-status/?token=${encodeURIComponent(pendingToken)}`);
        if (result.verified && !stopped) {
          stopped = true;
          navigate("/login", { replace: true, state: { noticeKey: "checkEmail.verifiedElsewhere" } });
        }
      } catch {
        // Ignore: try again at the next check.
      }
      if (Date.now() - started > STOP_AFTER_MS) stopped = true;
    }
    const timer = setInterval(check, CHECK_EVERY_MS);
    // Also check straight away when the user comes back to this tab.
    const onVisible = () => { if (!document.hidden) check(); };
    window.addEventListener("focus", check);
    document.addEventListener("visibilitychange", onVisible);
    return () => {
      stopped = true;
      clearInterval(timer);
      window.removeEventListener("focus", check);
      document.removeEventListener("visibilitychange", onVisible);
    };
  }, [pendingToken, navigate]);

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <div className="w-16 h-16 rounded-full bg-brand-accent/15 text-brand-primary flex items-center justify-center mb-5">
          <MailIcon className="w-8 h-8" />
        </div>
        <h1 className="text-3xl font-bold tracking-tight mb-3">{t("checkEmail.title")}</h1>
        <p className="text-brand-muted text-[15px] leading-relaxed">
          {email ? t("checkEmail.sentTo", { email: "⁦" + email + "⁩" }) : t("checkEmail.sentGeneric")}{" "}
          {t("checkEmail.openLink")}
        </p>
      </header>

      {!emailSent && <div className="mb-4"><StatusMessage tone="error">{t("checkEmail.sendFailed")}</StatusMessage></div>}
      <p className="text-sm text-brand-muted text-center mb-4">{t("checkEmail.noEmail")}</p>
      <ResendVerification email={email} />

      <p className="mt-8 text-center text-sm font-medium">
        {t("checkEmail.alreadyVerified")}{" "}
        <Link to="/login" className="font-bold underline underline-offset-4 decoration-2 decoration-brand-primary hover:text-brand-accent ms-1">
          {t("common.signIn")}
        </Link>
      </p>
    </AuthLayout>
  );
}
