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
import { friendlyError } from "../lib/errors.js";
import { passwordMeetsRules } from "../lib/passwordRules.js";

// AS-04: the page opened from the reset link in the email.
export default function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const uid = searchParams.get("uid") || "";
  const token = searchParams.get("token") || "";
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const [linkState, setLinkState] = useState(uid && token ? "checking" : "invalid");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");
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

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");
    const found = {};
    if (!passwordMeetsRules(password)) found.password = "The password does not meet all the rules below.";
    if (confirm !== password) found.confirm = "The passwords do not match.";
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSaving(true);
    try {
      const result = await apiPost("/api/auth/password-reset/confirm/", { uid, token, new_password: password });
      // The reset signs the account out everywhere, including this browser.
      if (user) await logout();
      navigate("/login", { replace: true, state: { notice: result.detail } });
    } catch (err) {
      if (err.data?.code === "invalid_link") {
        setLinkState("invalid");
      } else if (err.data?.new_password) {
        setErrors({ password: err.data.new_password.join(" ") });
      } else {
        setFormError(friendlyError(err));
      }
    } finally {
      setSaving(false);
    }
  }

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <div className="w-16 h-16 rounded-full bg-brand-accent/15 text-brand-primary flex items-center justify-center mb-5">
          <KeyIcon />
        </div>

        {linkState === "checking" && <h1 className="text-3xl font-bold tracking-tight">Checking your link…</h1>}

        {linkState === "valid" && (
          <>
            <h1 className="text-3xl font-bold tracking-tight mb-3">Choose a new password</h1>
            <p className="text-brand-muted text-[15px]">After saving, sign in again with your new password.</p>
          </>
        )}

        {linkState === "invalid" && (
          <>
            <h1 className="text-3xl font-bold tracking-tight mb-3">This link can't be used</h1>
            <p className="text-brand-muted text-[15px] leading-relaxed">
              Reset links work for 1 hour and only once. Please ask for a new link.
            </p>
          </>
        )}

        {linkState === "failed" && (
          <>
            <h1 className="text-3xl font-bold tracking-tight mb-3">Something went wrong</h1>
            <p className="text-brand-muted text-[15px]">We could not check your link. Please try again in a moment.</p>
          </>
        )}
      </header>

      {linkState === "valid" && (
        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          {formError && <StatusMessage tone="error">{formError}</StatusMessage>}
          <div>
            <PasswordInput
              id="new_password"
              label="New password"
              placeholder="New Password"
              autoComplete="new-password"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                setErrors((x) => ({ ...x, password: undefined }));
              }}
              error={errors.password}
            />
            <PasswordChecklist password={password} />
          </div>
          <PasswordInput
            id="confirm_password"
            label="Confirm new password"
            placeholder="Confirm New Password"
            autoComplete="new-password"
            value={confirm}
            onChange={(e) => {
              setConfirm(e.target.value);
              setErrors((x) => ({ ...x, confirm: undefined }));
            }}
            error={errors.confirm}
          />
          <div className="pt-2">
            <Button type="submit" loading={saving}>
              Save New Password
            </Button>
          </div>
        </form>
      )}

      {linkState === "invalid" && (
        <Link
          to="/forgot-password"
          className="w-full py-3.5 px-6 rounded-2xl font-bold text-base tracking-wide flex items-center justify-center bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition"
        >
          Ask for a new link
        </Link>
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
