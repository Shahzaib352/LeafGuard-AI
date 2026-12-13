import { useState } from "react";
import { Link, useNavigate } from "react-router";

import AuthLayout from "../components/AuthLayout.jsx";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import PasswordInput from "../components/PasswordInput.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { CheckIcon, MailIcon, UserIcon } from "../components/icons.jsx";
import { apiPost } from "../lib/api.js";
import { PASSWORD_RULES, passwordMeetsRules } from "../lib/passwordRules.js";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Turns the backend's error reply into one message per field.
function errorsFromBackend(data) {
  const errors = {};
  if (data && typeof data === "object") {
    for (const [field, value] of Object.entries(data)) {
      errors[field] = Array.isArray(value) ? value.join(" ") : String(value);
    }
  }
  return errors;
}

// AS-01: Create an account with name, email, password and the privacy notice.
export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
    confirm_password: "",
    accept_privacy: false,
  });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function update(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
    setErrors((current) => ({ ...current, [field]: undefined }));
  }

  function checkForm() {
    const found = {};
    if (form.full_name.trim().length < 2) found.full_name = "Please enter your full name.";
    if (!EMAIL_PATTERN.test(form.email.trim())) found.email = "Please enter a valid email address.";
    if (!passwordMeetsRules(form.password)) found.password = "The password does not meet all the rules below.";
    if (form.confirm_password !== form.password) found.confirm_password = "The passwords do not match.";
    if (!form.accept_privacy) found.accept_privacy = "You must accept the privacy notice to register.";
    return found;
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");

    const found = checkForm();
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSubmitting(true);
    try {
      const result = await apiPost("/api/auth/register/", {
        full_name: form.full_name.trim(),
        email: form.email.trim(),
        password: form.password,
        accept_privacy: form.accept_privacy,
      });
      navigate("/check-email", { state: { email: result.email } });
    } catch (error) {
      if (error.status === 400) {
        setErrors(errorsFromBackend(error.data));
      } else if (error.status === 429) {
        setFormError("Too many attempts. Please wait a while and try again.");
      } else {
        setFormError("We could not create your account right now. Please check your connection and try again.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AuthLayout showBack>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <h1 className="text-3xl sm:text-[34px] font-bold tracking-tight mb-2">Create your account</h1>
        <p className="text-brand-muted text-sm">Join LeafGuard AI to check your crops for disease.</p>
      </header>

      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && <StatusMessage tone="error">{formError}</StatusMessage>}

        <TextInput
          id="full_name"
          label="Full name"
          placeholder="Full Name"
          autoComplete="name"
          icon={<UserIcon />}
          value={form.full_name}
          onChange={(e) => update("full_name", e.target.value)}
          error={errors.full_name}
        />

        <TextInput
          id="email"
          type="email"
          label="Email address"
          placeholder="Email Address"
          autoComplete="email"
          icon={<MailIcon />}
          value={form.email}
          onChange={(e) => update("email", e.target.value)}
          error={errors.email}
        />

        <div>
          <PasswordInput
            id="password"
            label="Password"
            placeholder="Password"
            autoComplete="new-password"
            value={form.password}
            onChange={(e) => update("password", e.target.value)}
            error={errors.password}
          />
          <ul className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-1.5" aria-label="Password rules">
            {PASSWORD_RULES.map((rule) => {
              const met = rule.test(form.password);
              return (
                <li key={rule.id} className={`flex items-center gap-2 text-xs ${met ? "text-brand-primary" : "text-brand-muted"}`}>
                  <span
                    className={`w-4 h-4 rounded-full flex items-center justify-center shrink-0 ${
                      met ? "bg-brand-accent text-white" : "border border-brand-border bg-white"
                    }`}
                  >
                    {met && <CheckIcon className="w-3 h-3" />}
                  </span>
                  {rule.label}
                  <span className="sr-only">{met ? "(done)" : "(not yet)"}</span>
                </li>
              );
            })}
          </ul>
        </div>

        <PasswordInput
          id="confirm_password"
          label="Confirm password"
          placeholder="Confirm Password"
          autoComplete="new-password"
          value={form.confirm_password}
          onChange={(e) => update("confirm_password", e.target.value)}
          error={errors.confirm_password}
        />

        <div>
          <label className="flex items-start gap-3 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={form.accept_privacy}
              onChange={(e) => update("accept_privacy", e.target.checked)}
              aria-invalid={errors.accept_privacy ? "true" : undefined}
              className="mt-0.5 h-5 w-5 rounded-md border-brand-border accent-brand-primary shrink-0"
            />
            <span className="text-sm text-brand-dark">
              I have read and accept the{" "}
              <Link
                to="/privacy"
                target="_blank"
                rel="noopener"
                className="font-semibold underline underline-offset-4 decoration-brand-accent hover:text-brand-accent"
              >
                Privacy Notice
              </Link>
              .
            </span>
          </label>
          {errors.accept_privacy && <p className="mt-1.5 text-sm text-red-600">{errors.accept_privacy}</p>}
        </div>

        <div className="pt-2">
          <Button type="submit" loading={submitting}>
            Create Account
          </Button>
        </div>
      </form>

      <p className="mt-8 text-center text-sm font-medium">
        Already have an account?{" "}
        <Link
          to="/login"
          className="font-bold underline underline-offset-4 decoration-2 decoration-brand-primary hover:text-brand-accent ml-1"
        >
          Sign In
        </Link>
      </p>
    </AuthLayout>
  );
}
