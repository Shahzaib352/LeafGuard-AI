import { Link } from "react-router";

import LanguageSwitch from "../components/LanguageSwitch.jsx";
import Logo from "../components/Logo.jsx";
import { useLanguage } from "../lib/i18n.jsx";

// Privacy notice shown before registration (AS-01), in English and Urdu (AS-05).
// The text is in translations.js under "privacy".
// When the text changes, also change PRIVACY_NOTICE_VERSION in
// backend/config/settings.py so we know which version each user accepted.
const VERSION = "1.0";
const CONTACT_EMAIL = "shahzaibjawaid10@gmail.com";

function List({ items }) {
  return (
    <ul className="list-disc ps-6 space-y-1.5 marker:text-brand-accent">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

function Block({ block }) {
  if (block.p) return <p>{block.p}</p>;
  if (block.h) return <p className="font-bold">{block.h}</p>;
  if (block.list) return <List items={block.list} />;
  if (block.contact) {
    return (
      <p>
        {block.contact}{" "}
        <a
          href={`mailto:${CONTACT_EMAIL}`}
          dir="ltr"
          className="font-semibold text-brand-primary underline underline-offset-4 hover:text-brand-accent"
        >
          {CONTACT_EMAIL}
        </a>
      </p>
    );
  }
  return null;
}

export default function PrivacyNoticePage() {
  const { t } = useLanguage();
  const sections = t("privacy.sections");
  const translationNote = t("privacy.translationNote");

  return (
    <div className="min-h-screen bg-brand-cream">
      <header className="border-b border-brand-border bg-white/60">
        <div className="max-w-3xl mx-auto px-5 sm:px-8 py-4 flex items-center justify-between gap-3">
          <Link to="/" aria-label={t("common.homeLink")}>
            <Logo />
          </Link>
          <div className="flex items-center gap-3">
            <Link to="/register" className="text-sm font-semibold text-brand-primary hover:text-brand-accent">
              {t("privacy.back")}
            </Link>
            <LanguageSwitch />
          </div>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-5 sm:px-8 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-3">{t("privacy.title")}</h1>
        <p className="text-sm text-brand-muted mb-8">
          {t("privacy.version", { version: VERSION, date: t("privacy.date") })}
        </p>

        {translationNote && (
          <p className="text-sm bg-white border border-brand-input-border rounded-2xl px-4 py-3 mb-6">{translationNote}</p>
        )}

        <div className="bg-white border border-brand-input-border rounded-2xl shadow-input p-5 sm:p-6 mb-10">
          <h2 className="font-bold mb-2">{t("privacy.shortTitle")}</h2>
          <List items={t("privacy.short")} />
        </div>

        {sections.map((section, index) => (
          <section key={section.title} className="mb-9">
            <h2 className="text-xl font-bold tracking-tight mb-3">
              {index + 1}. {section.title}
            </h2>
            <div className="space-y-3 text-[15px] leading-relaxed text-brand-dark/90">
              {section.blocks.map((block, i) => (
                <Block key={i} block={block} />
              ))}
            </div>
          </section>
        ))}
      </main>

      <footer className="border-t border-brand-border py-6 text-center text-xs text-brand-muted">
        {t("common.footer")}
      </footer>
    </div>
  );
}
