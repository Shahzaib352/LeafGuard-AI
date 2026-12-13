import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Logo from "../components/Logo.jsx";
import ResendVerification from "../components/ResendVerification.jsx";
import { CheckIcon } from "../components/icons.jsx";
import { apiPost } from "../lib/api.js";

// AS-02: the page opened from the link in the verification email.
// It sends the token to the backend and shows the result.
export default function VerifyEmailPage() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") || "";
  const [result, setResult] = useState(token ? "checking" : "invalid");
  const alreadySent = useRef(false);

  useEffect(() => {
    if (!token || alreadySent.current) return;
    alreadySent.current = true; // send the token only once

    apiPost("/api/auth/verify-email/", { token })
      .then((data) => setResult(data.code)) // "verified" or "already_verified"
      .catch((error) => setResult(error.data?.code === "expired" ? "expired" : error.status === 400 ? "invalid" : "failed"));
  }, [token]);

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />

        {result === "checking" && (
          <>
            <span className="w-10 h-10 border-4 border-brand-accent border-t-transparent rounded-full animate-spin mb-5" aria-hidden="true" />
            <h1 className="text-3xl font-bold tracking-tight mb-3">Verifying your email…</h1>
            <p className="text-brand-muted text-[15px]">This only takes a moment.</p>
          </>
        )}

        {(result === "verified" || result === "already_verified") && (
          <>
            <div className="w-16 h-16 rounded-full bg-brand-accent text-white flex items-center justify-center mb-5">
              <CheckIcon className="w-8 h-8" />
            </div>
            <h1 className="text-3xl font-bold tracking-tight mb-3">
              {result === "verified" ? "Email verified" : "Already verified"}
            </h1>
            <p className="text-brand-muted text-[15px] leading-relaxed">
              {result === "verified"
                ? "Thank you. Your LeafGuard AI account is now confirmed."
                : "Your email address was already confirmed. You can sign in."}
            </p>
          </>
        )}

        {result === "expired" && (
          <>
            <h1 className="text-3xl font-bold tracking-tight mb-3">This link has expired</h1>
            <p className="text-brand-muted text-[15px] leading-relaxed">
              Verification links work for 24 hours. Enter your email address and we will send you a new one.
            </p>
          </>
        )}

        {(result === "invalid" || result === "failed") && (
          <>
            <h1 className="text-3xl font-bold tracking-tight mb-3">
              {result === "invalid" ? "This link is not valid" : "Something went wrong"}
            </h1>
            <p className="text-brand-muted text-[15px] leading-relaxed">
              {result === "invalid"
                ? "The link may be incomplete. Make sure you opened the full link from the email, or ask for a new one."
                : "We could not check your link right now. Please try again in a moment."}
            </p>
          </>
        )}
      </header>

      {(result === "verified" || result === "already_verified") && (
        <Link
          to="/login"
          className="w-full py-3.5 px-6 rounded-2xl font-bold text-base tracking-wide flex items-center justify-center bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition"
        >
          Continue to Sign In
        </Link>
      )}

      {(result === "expired" || result === "invalid") && <ResendVerification />}
    </AuthLayout>
  );
}
