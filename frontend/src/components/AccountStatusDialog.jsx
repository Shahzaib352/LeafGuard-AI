import { useState } from "react";

import Button from "./Button.jsx";
import Dialog from "./Dialog.jsx";
import StatusMessage from "./StatusMessage.jsx";
import { apiPost } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

// AP-02: asks the admin to confirm suspending or reactivating an account,
// with an optional reason that is saved in the audit log.
export default function AccountStatusDialog({ account, onClose, onDone }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const suspending = account.is_active;
  const [reason, setReason] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  async function confirm() {
    setSaving(true);
    setError(null);
    try {
      const action = suspending ? "suspend" : "reactivate";
      const updated = await apiPost(`/api/admin/users/${account.id}/${action}/`, { reason: reason.trim() });
      onDone(updated, t(suspending ? "adminUsers.suspendedDone" : "adminUsers.reactivatedDone", { name: account.full_name }));
    } catch (err) {
      setError(err);
      setSaving(false);
    }
  }

  return (
    <Dialog
      title={t(suspending ? "adminUsers.suspendTitle" : "adminUsers.reactivateTitle", { name: account.full_name })}
      onClose={onClose}
    >
      <p className="text-sm text-brand-muted mb-4">
        {t(suspending ? "adminUsers.suspendText" : "adminUsers.reactivateText")}
      </p>
      <label htmlFor="reason" className="text-sm font-semibold block mb-1.5">
        {t("adminUsers.reason")}
      </label>
      <textarea
        id="reason"
        rows={3}
        maxLength={500}
        value={reason}
        onChange={(e) => setReason(e.target.value)}
        className="w-full border border-brand-input-border rounded-2xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary"
      />
      <p className="text-xs text-brand-muted mt-1 mb-4">{t("adminUsers.reasonHint")}</p>
      {error && (
        <div className="mb-4">
          <StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage>
        </div>
      )}
      <div className="flex gap-3">
        <Button variant="secondary" onClick={onClose}>
          {t("adminUsers.cancel")}
        </Button>
        <Button onClick={confirm} loading={saving} variant={suspending ? "danger" : "primary"}>
          {t(suspending ? "adminUsers.confirmSuspend" : "adminUsers.confirmReactivate")}
        </Button>
      </div>
    </Dialog>
  );
}
