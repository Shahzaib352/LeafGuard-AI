import { useLanguage } from "../lib/i18n.jsx";

// "Previous / Page 1 of 3 / Next" under a list.
export default function Pager({ page, pages, count, setPage, totalKey = "adminUsers.total" }) {
  const { t } = useLanguage();
  const button =
    "text-sm font-semibold border border-brand-input-border bg-white rounded-xl px-4 py-2 hover:bg-brand-surface disabled:opacity-40 disabled:cursor-not-allowed";
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 mt-5 text-sm">
      <span className="text-brand-muted">{t(totalKey, { count })}</span>
      <div className="flex items-center gap-3">
        <button type="button" className={button} disabled={page <= 1} onClick={() => setPage(page - 1)}>
          {t("adminUsers.previous")}
        </button>
        <span>{t("adminUsers.page", { page, pages })}</span>
        <button type="button" className={button} disabled={page >= pages} onClick={() => setPage(page + 1)}>
          {t("adminUsers.next")}
        </button>
      </div>
    </div>
  );
}
