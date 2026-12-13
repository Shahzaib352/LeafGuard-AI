import { useState } from "react";

import AccountStatusDialog from "../components/AccountStatusDialog.jsx";
import AccountTable, { TableButton } from "../components/AccountTable.jsx";
import AppHeader from "../components/AppHeader.jsx";
import Pager from "../components/Pager.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { useAccountList } from "../lib/useAccountList.js";

export const selectClass =
  "border border-brand-input-border bg-white rounded-2xl px-4 py-3 text-sm shadow-input focus:outline-none focus:ring-2 focus:ring-brand-primary";

// AP-02: the admin searches users and experts, and suspends or reactivates accounts.
export default function AdminUsersPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const [filters, setFilters] = useState({ search: "", role: "", status: "" });
  const list = useAccountList(filters);
  const [selected, setSelected] = useState(null);
  const [notice, setNotice] = useState("");

  const setFilter = (field) => (event) => setFilters((f) => ({ ...f, [field]: event.target.value }));

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <h1 className="text-3xl font-bold tracking-tight mb-2">{t("adminUsers.title")}</h1>
        <p className="text-brand-muted mb-8">{t("adminUsers.subtitle")}</p>

        <div className="flex flex-col md:flex-row gap-3 mb-6">
          <input
            type="search"
            aria-label={t("adminUsers.search")}
            placeholder={t("adminUsers.search")}
            value={filters.search}
            onChange={setFilter("search")}
            className={`${selectClass} flex-1`}
          />
          <select aria-label={t("adminUsers.colType")} value={filters.role} onChange={setFilter("role")} className={selectClass}>
            <option value="">{t("adminUsers.allTypes")}</option>
            <option value="user">{t("roles.user")}</option>
            <option value="expert">{t("roles.expert")}</option>
          </select>
          <select aria-label={t("adminUsers.colStatus")} value={filters.status} onChange={setFilter("status")} className={selectClass}>
            <option value="">{t("adminUsers.allStatuses")}</option>
            <option value="active">{t("adminUsers.active")}</option>
            <option value="suspended">{t("adminUsers.suspended")}</option>
          </select>
        </div>

        {notice && (
          <div className="mb-5">
            <StatusMessage tone="success">{notice}</StatusMessage>
          </div>
        )}
        {list.error && <StatusMessage tone="error">{friendlyError(list.error, i18n)}</StatusMessage>}

        {list.loading && list.results.length === 0 ? (
          <p className="text-brand-muted">{t("adminUsers.loading")}</p>
        ) : list.results.length === 0 ? (
          <p className="text-brand-muted bg-white border border-brand-input-border rounded-2xl p-6">{t("adminUsers.none")}</p>
        ) : (
          <>
            <AccountTable
              accounts={list.results}
              actions={(account) => (
                <TableButton tone={account.is_active ? "danger" : "default"} onClick={() => { setNotice(""); setSelected(account); }}>
                  {t(account.is_active ? "adminUsers.suspend" : "adminUsers.reactivate")}
                </TableButton>
              )}
            />
            <Pager page={list.page} pages={list.pages} count={list.count} setPage={list.setPage} />
          </>
        )}
      </main>

      {selected && (
        <AccountStatusDialog
          account={selected}
          onClose={() => setSelected(null)}
          onDone={(updated, message) => {
            list.replace(updated);
            setSelected(null);
            setNotice(message);
          }}
        />
      )}
    </div>
  );
}
