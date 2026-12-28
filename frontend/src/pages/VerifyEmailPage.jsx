import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Logo from "../components/Logo.jsx";
import ResendVerification from "../components/ResendVerification.jsx";
import { CheckIcon } from "../components/icons.jsx";
import { apiPost } from "../lib/api.js";
import { useLanguage } from "../lib/i18n.jsx";

// Heading and text for each result.
const RESULT_TEXT = {
  checking: ["verify.checking", "verify.checkingText"],
  verified: ["verify.verified", "verify.verifiedText"],
  already_verified: ["verify.already", "verify.alreadyText"],
  expired: ["verify.expired", "verify.expiredText"],
  invalid: ["verify.invalid", "verify.invalidText"],
  replaced: ["verify.replaced", "verify.replacedText"],
  failed: ["verify.failed", "verify.failedText"],
};

// AS-02: the page opened from the link in the verification email.
// It sends the token to the backend and shows the result.
export default function VerifyEmailPage() {
  const { t } = useLanguage();
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") || "";
  const [result, setResult] = useState(token ? "checking" : "invalid");
  const alreadySent = useRef(false);

  useEffect(() => {
    if (!token || alreadySent.current) return;
    alreadySent.current = true; // send the token only once

    apiPost("/api/auth/verify-email/", { token })
      .then((data) => setResult(data.code)) // "verified" or "already_verified"
      .catch((error) =>
        setResult(["expired", "replaced"].includes(error.data?.code) ? error.data.code : error.status === 400 ? "invalid" : "failed")
      );
  }, [token]);

  const [title, text] = RESULT_TEXT[result] || RESULT_TEXT.failed;
  const success = result === "verified" || result === "already_verified";

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        {result === "checking" && (
          <span className="w-10 h-10 border-4 border-brand-accent border-t-transparent rounded-full animate-spin mb-5" aria-hidden="true" />
        )}
        {success && (
          <div className="w-16 h-16 rounded-full bg-brand-accent text-white flex items-center justify-center mb-5">
            <CheckIcon className="w-8 h-8" />
          </div>
        )}
        <h1 className="text-3xl font-bold tracking-tight mb-3">{t(title)}</h1>
        <p className="text-brand-muted text-[15px] leading-relaxed">{t(text)}</p>
      </header>

      {success && (
        <Link
          to="/login"
          className="w-full py-3.5 px-6 rounded-2xl font-bold text-base tracking-wide flex items-center justify-center bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition"
        >
          {t("verify.continue")}
        </Link>
      )}

      {["expired", "invalid", "replaced"].includes(result) && <ResendVerification />}
    </AuthLayout>
  );
}
