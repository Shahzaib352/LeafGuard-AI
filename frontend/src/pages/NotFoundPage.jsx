import { Link } from "react-router";

import Logo from "../components/Logo.jsx";
import { useLanguage } from "../lib/i18n.jsx";

export default function NotFoundPage() {
  const { t } = useLanguage();
  return (
    <main className="min-h-screen flex flex-col items-center justify-center gap-4 p-6 text-center">
      <Logo />
      <h1 className="text-2xl font-bold">{t("notFound.title")}</h1>
      <p className="text-brand-muted text-sm">{t("notFound.text")}</p>
      <Link to="/" className="font-semibold text-brand-primary hover:text-brand-accent underline underline-offset-4">
        {t("notFound.home")}
      </Link>
    </main>
  );
}
