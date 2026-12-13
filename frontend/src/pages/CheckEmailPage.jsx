import { Link, useLocation } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Logo from "../components/Logo.jsx";
import ResendVerification from "../components/ResendVerification.jsx";
import { MailIcon } from "../components/icons.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// Shown after registration (AS-01): tells the user to open the verification email (AS-02).
export default function CheckEmailPage() {
  const { t } = useLanguage();
  const location = useLocation();
  const email = location.state?.email || "";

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
