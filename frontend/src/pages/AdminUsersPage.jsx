import AppHeader from "../components/AppHeader.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// Admin-only page (shown only to the admin role, AS-03).
// User search, role changes and suspending accounts are added here in AP-02.
export default function AdminUsersPage() {
  const { t } = useLanguage();
  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl font-bold tracking-tight mb-2">{t("admin.title")}</h1>
        <p className="text-brand-muted mb-8">{t("admin.onlyAdmins")}</p>
        <div className="bg-white border border-brand-input-border rounded-2xl shadow-input p-6 text-sm text-brand-muted">
          {t("admin.comingText")}
        </div>
      </main>
    </div>
  );
}
