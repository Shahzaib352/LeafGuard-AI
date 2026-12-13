import { Link, useLocation } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Logo from "../components/Logo.jsx";
import ResendVerification from "../components/ResendVerification.jsx";
import { MailIcon } from "../components/icons.jsx";

// Shown after registration (AS-01): tells the user to open the verification email (AS-02).
export default function CheckEmailPage() {
  const location = useLocation();
  const email = location.state?.email || "";

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <div className="w-16 h-16 rounded-full bg-brand-accent/15 text-brand-primary flex items-center justify-center mb-5">
          <MailIcon className="w-8 h-8" />
        </div>
        <h1 className="text-3xl font-bold tracking-tight mb-3">Check your email</h1>
        <p className="text-brand-muted text-[15px] leading-relaxed">
          {email ? (
            <>
              We sent a verification link to <span className="font-semibold text-brand-dark">{email}</span>.
            </>
          ) : (
            "We sent a verification link to your email address."
          )}{" "}
          Open the link to confirm your account. It works for 24 hours.
        </p>
      </header>

      <p className="text-sm text-brand-muted text-center mb-4">
        Didn't get the email? Check your spam folder, or ask for a new link.
      </p>
      <ResendVerification email={email} />

      <p className="mt-8 text-center text-sm font-medium">
        Already verified?{" "}
        <Link to="/login" className="font-bold underline underline-offset-4 decoration-2 decoration-brand-primary hover:text-brand-accent ml-1">
          Sign In
        </Link>
      </p>
    </AuthLayout>
  );
}
