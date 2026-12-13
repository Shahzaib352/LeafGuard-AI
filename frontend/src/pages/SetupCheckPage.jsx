import { useEffect, useState } from "react";

import AuthLayout from "../components/AuthLayout.jsx";
import Button from "../components/Button.jsx";
import Logo from "../components/Logo.jsx";
import { apiGet } from "../lib/api.js";

// Temporary start page. It checks that the React app can reach the Django
// backend. It will be replaced by the real home page in a later story.
export default function SetupCheckPage() {
  const [state, setState] = useState({ status: "checking", data: null });

  async function checkBackend() {
    setState({ status: "checking", data: null });
    try {
      const data = await apiGet("/api/health/");
      setState({ status: "ok", data });
    } catch {
      setState({ status: "error", data: null });
    }
  }

  useEffect(() => {
    checkBackend();
  }, []);

  return (
    <AuthLayout>
      <header className="flex flex-col items-center text-center mb-8">
        <Logo size="lg" className="mb-6" />
        <h1 className="text-3xl font-bold tracking-tight mb-2">Project setup check</h1>
        <p className="text-brand-muted text-sm">
          This page checks that the frontend and the backend are connected.
        </p>
      </header>

      <div className="bg-white border border-brand-input-border rounded-2xl shadow-input p-5 mb-6">
        {state.status === "checking" && (
          <p className="text-brand-muted text-sm">Checking the backend…</p>
        )}

        {state.status === "ok" && (
          <div className="flex items-start gap-3">
            <span className="mt-0.5 w-6 h-6 rounded-full bg-brand-accent text-white flex items-center justify-center text-sm font-bold">
              ✓
            </span>
            <div>
              <p className="font-semibold">Backend connected</p>
              <p className="text-brand-muted text-sm">{state.data.service} is running.</p>
            </div>
          </div>
        )}

        {state.status === "error" && (
          <div className="flex items-start gap-3">
            <span className="mt-0.5 w-6 h-6 rounded-full bg-red-500 text-white flex items-center justify-center text-sm font-bold">
              !
            </span>
            <div>
              <p className="font-semibold">Backend not reachable</p>
              <p className="text-brand-muted text-sm">
                Start the backend in a second terminal, then press Check again.
              </p>
            </div>
          </div>
        )}
      </div>

      <Button onClick={checkBackend} loading={state.status === "checking"}>
        Check again
      </Button>
    </AuthLayout>
  );
}
