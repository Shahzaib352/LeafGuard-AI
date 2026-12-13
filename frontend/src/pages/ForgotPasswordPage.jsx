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

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// AS-04: ask for a password reset link (Figma "Forgot Password" screen).
export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [sentMessage, setSentMessage] = useState("");
  const [sending, setSending] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    if (!EMAIL_PATTERN.test(email.trim())) {
      setError("Please enter a valid email address.");
      return;
    }
    setSending(true);
    try {
      const result = await apiPost("/api/auth/password-reset/", { email: email.trim() });
      setSentMessage(result.detail);
    } catch (err) {
      setError(friendlyError(err));
    } finally {
      setSending(false);
    }
  }

  return (
    <AuthLayout showBack>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <h1 className="text-3xl font-extrabold tracking-tight mb-3">Forgot Password?</h1>
        <p className="text-[15px] leading-relaxed text-brand-muted max-w-[340px]">
          Enter your registered email address and we will send you a link to reset your password.
        </p>
      </header>

      {sentMessage ? (
        <div className="space-y-4">
          <StatusMessage tone="success">{sentMessage}</StatusMessage>
          <p className="text-sm text-brand-muted text-center">
            Didn't get it? Check your spam folder, or{" "}
            <button
              type="button"
              onClick={() => setSentMessage("")}
              className="font-semibold text-brand-primary underline underline-offset-4 hover:text-brand-accent"
            >
              try again
            </button>
            .
          </p>
        </div>
      ) : (
        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          <TextInput
            id="email"
            type="email"
            label="Email address"
            placeholder="Email Address"
            autoComplete="email"
            icon={<MailIcon />}
            value={email}
            onChange={(e) => {
              setEmail(e.target.value);
              setError("");
            }}
            error={error}
          />
          <Button type="submit" loading={sending}>
            Send Reset Link
            {!sending && <ArrowRightIcon />}
          </Button>
        </form>
      )}

      <p className="mt-8 text-center text-sm text-brand-muted">
        Remember your password?{" "}
        <Link to="/login" className="font-bold text-brand-primary hover:underline ml-1">
          Sign In
        </Link>
      </p>
    </AuthLayout>
  );
}
