import { useEffect, useState } from "react";

import Button from "./Button.jsx";
import StatusMessage from "./StatusMessage.jsx";
import TextInput from "./TextInput.jsx";
import { MailIcon } from "./icons.jsx";
import { apiPost } from "../lib/api.js";

const WAIT_SECONDS = 60;

// AS-02: asks the backend to send a new verification link.
// If no email is given, the user types it in.
export default function ResendVerification({ email: knownEmail = "" }) {
  const [email, setEmail] = useState(knownEmail);
  const [sending, setSending] = useState(false);
  const [message, setMessage] = useState(null);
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
      setMessage({ tone: "error", text: "Please enter your email address." });
      return;
    }
    setSending(true);
    setMessage(null);
    try {
      const result = await apiPost("/api/auth/resend-verification/", { email: email.trim() });
      setMessage({ tone: "success", text: result.detail });
      setSecondsLeft(WAIT_SECONDS);
    } catch (error) {
      const text =
        error.status === 429
          ? "You have asked for too many links. Please wait a while and try again."
          : error.status === 400
            ? "Please enter a valid email address."
            : "We could not send a new link right now. Please try again.";
      setMessage({ tone: "error", text });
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
          label="Email address"
          placeholder="Email Address"
          autoComplete="email"
          icon={<MailIcon />}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      )}
      {message && <StatusMessage tone={message.tone}>{message.text}</StatusMessage>}
      <Button type="submit" variant="secondary" loading={sending} disabled={secondsLeft > 0}>
        {secondsLeft > 0 ? `Send a new link (${secondsLeft}s)` : "Send a new link"}
      </Button>
    </form>
  );
}
