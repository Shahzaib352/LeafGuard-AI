import { useLanguage } from "../lib/i18n.jsx";
import { formatDate } from "../lib/format.js";

// Coloured label for an account's status.
export function StatusBadge({ account }) {
  const { t } = useLanguage();
  const badges = [];
  if (!account.is_active) badges.push(["bg-red-50 text-red-700 border-red-200", t("adminUsers.suspended")]);
  else badges.push(["bg-brand-accent/10 text-brand-primary border-brand-accent/30", t("adminUsers.active")]);
  if (account.must_change_password) badges.push(["bg-amber-50 text-amber-800 border-amber-200", t("adminUsers.firstSignIn")]);
  else if (!account.is_email_verified) badges.push(["bg-gray-50 text-gray-600 border-gray-200", t("adminUsers.unverified")]);

  return (
    <div className="flex flex-wrap gap-1.5">
      {badges.map(([style, text]) => (
        <span key={text} className={`inline-block text-xs font-semibold border rounded-full px-2.5 py-0.5 ${style}`}>
          {text}
        </span>
      ))}
    </div>
  );
}

// Table of accounts on laptops, cards on phones. actions(account) draws the buttons.
export default function AccountTable({ accounts, actions }) {
  const { t } = useLanguage();

  return (
    <>
      {/* Laptop: table */}
      <div className="hidden md:block bg-white border border-brand-input-border rounded-2xl shadow-input overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-brand-surface text-brand-muted">
            <tr>
              <th className="text-start font-semibold px-5 py-3">{t("adminUsers.colName")}</th>
              <th className="text-start font-semibold px-5 py-3">{t("adminUsers.colType")}</th>
              <th className="text-start font-semibold px-5 py-3">{t("adminUsers.colStatus")}</th>
              <th className="text-start font-semibold px-5 py-3">{t("adminUsers.colJoined")}</th>
              <th className="text-end font-semibold px-5 py-3">{t("adminUsers.colActions")}</th>
            </tr>
          </thead>
          <tbody>
            {accounts.map((account) => (
              <tr key={account.id} className="border-t border-brand-border align-top">
                <td className="px-5 py-3">
                  <p className="font-semibold">{account.full_name}</p>
                  <p className="text-brand-muted" dir="ltr">{account.email}</p>
                </td>
                <td className="px-5 py-3">{t(`roles.${account.role}`)}</td>
                <td className="px-5 py-3"><StatusBadge account={account} /></td>
                <td className="px-5 py-3 whitespace-nowrap" dir="ltr">{formatDate(account.date_joined)}</td>
                <td className="px-5 py-3">
                  <div className="flex justify-end gap-2">{actions(account)}</div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Phone: cards */}
      <div className="md:hidden space-y-3">
        {accounts.map((account) => (
          <div key={account.id} className="bg-white border border-brand-input-border rounded-2xl shadow-input p-4">
            <p className="font-semibold">{account.full_name}</p>
            <p className="text-sm text-brand-muted mb-2 break-all" dir="ltr">{account.email}</p>
            <p className="text-sm mb-2">
              {t(`roles.${account.role}`)} · <span dir="ltr">{formatDate(account.date_joined)}</span>
            </p>
            <StatusBadge account={account} />
            <div className="flex flex-wrap gap-2 mt-3">{actions(account)}</div>
          </div>
        ))}
      </div>
    </>
  );
}

// Small button used inside the table.
export function TableButton({ children, onClick, tone = "default" }) {
  const styles = {
    default: "border-brand-input-border bg-white hover:bg-brand-surface text-brand-dark",
    danger: "border-red-200 bg-white hover:bg-red-50 text-red-700",
  };
  return (
    <button
      type="button"
      onClick={onClick}
      className={`text-xs font-semibold border rounded-xl px-3 py-1.5 transition-colors whitespace-nowrap ${styles[tone]}`}
    >
      {children}
    </button>
  );
}
