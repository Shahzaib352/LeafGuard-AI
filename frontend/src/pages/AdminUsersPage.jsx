import AppHeader from "../components/AppHeader.jsx";

// Admin-only page (shown only to the admin role, AS-03).
// User search, role changes and suspending accounts are added here in AP-02.
export default function AdminUsersPage() {
  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl font-bold tracking-tight mb-2">User administration</h1>
        <p className="text-brand-muted mb-8">Only administrators can see this page.</p>
        <div className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6 text-sm text-brand-muted">
          Searching users, changing roles and suspending accounts will be added here in story AP-02.
        </div>
      </main>
    </div>
  );
}
