import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import { LANGUAGE_LABELS, ROLE_LABELS, useAuth } from "../lib/auth.jsx";

// First page after signing in (AS-03). The full dashboard comes in a later story.
export default function HomePage() {
  const { user } = useAuth();

  const details = [
    ["Name", user.full_name],
    ["Email", user.email],
    ["Account type", ROLE_LABELS[user.role] ?? user.role],
    ["Language", LANGUAGE_LABELS[user.preferred_language] ?? user.preferred_language],
  ];

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />

      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">Welcome to LeafGuard AI</h1>
        <p className="text-brand-muted mb-10">
          Signed in as <span className="font-semibold text-brand-dark">{user.full_name}</span>
        </p>

        <div className="grid gap-5 md:grid-cols-2">
          <section className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6">
            <h2 className="font-bold text-lg mb-4">Your account</h2>
            <dl className="space-y-3">
              {details.map(([label, value]) => (
                <div key={label} className="flex justify-between gap-4 text-sm">
                  <dt className="text-brand-muted">{label}</dt>
                  <dd className="font-medium text-right break-all">{value}</dd>
                </div>
              ))}
            </dl>
          </section>

          {user.role === "admin" && (
            <section className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6">
              <h2 className="font-bold text-lg mb-2">Administration</h2>
              <p className="text-sm text-brand-muted mb-5">Manage LeafGuard AI users and their access.</p>
              <Link
                to="/admin/users"
                className="inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition"
              >
                Open user administration
              </Link>
            </section>
          )}
        </div>
      </main>
    </div>
  );
}
