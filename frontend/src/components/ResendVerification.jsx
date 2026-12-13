import { useEffect, useState } from "react";

import Button from "./Button.jsx";
import StatusMessage from "./StatusMessage.jsx";
import TextInput from "./TextInput.jsx";
import { MailIcon } from "./icons.jsx";
import { apiPost } from "../lib/api.js";
import { useLanguage } from "../lib/i18n.jsx";

const WAIT_SECONDS = 60;

// AS-02: asks the backend to send a new verification link.
// If no email is given, the user types it in.
export default function ResendVerification({ email: knownEmail = "" }) {
  const { t } = useLanguage();
  const [email, setEmail] = useState(knownEmail);
  const [sending, setSending] = useState(false);
  const [message, setMessage] = useState(null); // { tone, key }
  const [secondsLeft, setSecondsLeft] = useState(0);

  // Count down so the button cannot be pressed again straight away.
  useEffect(() => {
    if (secondsLeft <= 0) return undefined;
    const timer = setTimeout(() => setSecondsLeft((s) => s - 1), 1000);
    return () => clearTimeout(timer);
  }, [secondsLeft]);

  async function resend(event) {
    event.preventDefault();
    if (!email.trim()) {
      setMessage({ tone: "error", key: "resend.invalidEmail" });
      return;
    }
    setSending(true);
    setMessage(null);
    try {
      await apiPost("/api/auth/resend-verification/", { email: email.trim() });
      setMessage({ tone: "success", key: "resend.sent" });
      setSecondsLeft(WAIT_SECONDS);
    } catch (error) {
      const key =
        error.status === 429 ? "resend.tooMany" : error.status === 400 ? "resend.invalidEmail" : "resend.failed";
      setMessage({ tone: "error", key });
    } finally {
      setSending(false);
    }
  }

  return (
    <form onSubmit={resend} noValidate className="space-y-4">
      {!knownEmail && (
        <TextInput
          id="resend_email"
          type="email"
          ltr
          label={t("form.email")}
          placeholder={t("form.email")}
          autoComplete="email"
          icon={<MailIcon />}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      )}
      {message && <StatusMessage tone={message.tone}>{t(message.key)}</StatusMessage>}
      <Button type="submit" variant="secondary" loading={sending} disabled={secondsLeft > 0}>
        {secondsLeft > 0 ? t("resend.wait", { seconds: secondsLeft }) : t("resend.button")}
      </Button>
    </form>
  );
}
