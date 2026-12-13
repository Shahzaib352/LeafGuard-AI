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

// AS-03: sign in with email and password (Figma "Welcome Back" screen).
export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [problem, setProblem] = useState(null); // { code, text, email }

  async function handleSubmit(event) {
    event.preventDefault();
    setProblem(null);

    if (!email.trim() || !password) {
      setProblem({ code: "missing", text: "Please enter your email and password." });
      return;
    }

    setSubmitting(true);
    try {
      await login(email.trim(), password);
      navigate(location.state?.from || "/", { replace: true });
    } catch (error) {
      const code = error.data?.code;
      if (code === "email_not_verified") {
        setProblem({ code, text: error.data.detail, email: error.data.email });
      } else if (code === "account_suspended") {
        setProblem({ code, text: error.data.detail });
      } else if (error.status === 401) {
        setProblem({ code: "invalid", text: "Email or password is incorrect." });
      } else {
        setProblem({ code: "failed", text: friendlyError(error) });
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <h1 className="text-3xl sm:text-[34px] font-bold tracking-tight mb-2">Welcome Back</h1>
        <p className="text-brand-muted text-sm">Sign in to LeafGuard AI</p>
      </header>

      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {/* Message passed from another page, for example after a password reset (AS-04). */}
        {!problem && location.state?.notice && <StatusMessage tone="success">{location.state.notice}</StatusMessage>}
        {problem && <StatusMessage tone="error">{problem.text}</StatusMessage>}

        <TextInput
          id="email"
          type="email"
          label="Email address"
          placeholder="Email Address"
          autoComplete="email"
          icon={<MailIcon />}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <PasswordInput
          id="password"
          label="Password"
          placeholder="Password"
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <div className="flex justify-end pt-1">
          <Link to="/forgot-password" className="text-sm font-semibold text-brand-dark hover:text-brand-accent transition-colors">
            Forgot Password?
          </Link>
        </div>

        <div className="pt-2">
          <Button type="submit" loading={submitting}>
            Sign In
          </Button>
        </div>
      </form>

      {problem?.code === "email_not_verified" && (
        <div className="mt-6">
          <p className="text-sm text-brand-muted text-center mb-3">Didn't get the verification email?</p>
          <ResendVerification email={problem.email} />
        </div>
      )}

      <p className="mt-8 text-center text-sm font-medium">
        Don't have an account?{" "}
        <Link
          to="/register"
          className="font-bold underline underline-offset-4 decoration-2 decoration-brand-primary hover:text-brand-accent ml-1"
        >
          Sign Up
        </Link>
      </p>
    </AuthLayout>
  );
}
