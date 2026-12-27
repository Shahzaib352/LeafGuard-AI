import { useEffect, useState } from "react";
import { Link } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import { apiGet } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6";
const buttonClass =
  "inline-flex items-center justify-center py-3 px-5 rounded-2xl font-bold text-sm bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn transition";

// The admin's home page: numbers and links to user and expert management.
export default function AdminDashboardPage() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [stats, setStats] = useState(null);

  useEffect(() => {
    apiGet("/api/admin/stats/").then(setStats).catch(() => setStats(null));
  }, []);

  const numbers = [
    ["adminDash.users", stats?.users],
    ["adminDash.experts", stats?.experts],
    ["adminDash.suspended", stats?.suspended],
  ];

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">{t("home.title")}</h1>
        <p className="text-brand-muted mb-10">
          {t("adminDash.subtitle")} · {t("home.signedInAs")}{" "}
          <span className="font-semibold text-brand-dark">{user.full_name}</span>
        </p>

        <div className="grid gap-5 sm:grid-cols-3 mb-8">
          {numbers.map(([key, value]) => (
            <div key={key} className={card}>
              <p className="text-sm text-brand-muted mb-1">{t(key)}</p>
              <p className="text-4xl font-bold text-brand-primary">{value ?? "–"}</p>
            </div>
          ))}
        </div>

        <div className="grid gap-5 md:grid-cols-2">
          <section className={card}>
            <h2 className="font-bold text-lg mb-2">{t("adminDash.manageUsers")}</h2>
            <p className="text-sm text-brand-muted mb-5">{t("adminDash.manageUsersText")}</p>
            <Link to="/admin/users" className={buttonClass}>
              {t("adminDash.open")}
            </Link>
          </section>
          <section className={card}>
            <h2 className="font-bold text-lg mb-2">{t("adminDash.manageExperts")}</h2>
            <p className="text-sm text-brand-muted mb-5">{t("adminDash.manageExpertsText")}</p>
            <Link to="/admin/experts" className={buttonClass}>
              {t("adminDash.open")}
            </Link>
          </section>
          <section className={card}>
            <h2 className="font-bold text-lg mb-2">{t("adminDash.manageCatalog")}</h2>
            <p className="text-sm text-brand-muted mb-5">{t("adminDash.manageCatalogText")}</p>
            <Link to="/admin/crops" className={buttonClass}>
              {t("adminDash.open")}
            </Link>
          </section>
          <section className={card}>
            <h2 className="font-bold text-lg mb-2">{t("adminDash.auditTitle")}</h2>
            <p className="text-sm text-brand-muted mb-5">{t("adminDash.auditText")}</p>
            <Link to="/admin/audit" className={buttonClass}>
              {t("adminDash.open")}
            </Link>
          </section>
          <section className={card}>
            <h2 className="font-bold text-lg mb-2">{t("adminDash.modelTitle")}</h2>
            <p className="text-sm text-brand-muted mb-5">{t("adminDash.modelText")}</p>
            <Link to="/admin/model" className={buttonClass}>
              {t("adminDash.open")}
            </Link>
          </section>
        </div>
      </main>
    </div>
  );
}
