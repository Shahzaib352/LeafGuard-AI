import { useState } from "react";

import AccountStatusDialog from "../components/AccountStatusDialog.jsx";
import AccountTable, { TableButton } from "../components/AccountTable.jsx";
import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import Dialog from "../components/Dialog.jsx";
import Pager from "../components/Pager.jsx";
import PasswordChecklist from "../components/PasswordChecklist.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import TextInput from "../components/TextInput.jsx";
import { MailIcon, PhoneIcon, UserIcon } from "../components/icons.jsx";
import { apiPost, apiRequest } from "../lib/api.js";
import { fieldErrors, friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";
import { passwordMeetsRules } from "../lib/passwordRules.js";
import { formatPhone } from "../lib/phone.js";
import { useAccountList } from "../lib/useAccountList.js";
import { selectClass } from "./AdminUsersPage.jsx";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6";

// A random 12-character password that meets all five rules.
function generatePassword() {
  const sets = ["ABCDEFGHJKLMNPQRSTUVWXYZ", "abcdefghijkmnpqrstuvwxyz", "23456789", "@#$%&*!?"];
  const all = sets.join("");
  const pick = (chars) => chars[crypto.getRandomValues(new Uint32Array(1))[0] % chars.length];
  const letters = sets.map(pick);
  while (letters.length < 12) letters.push(pick(all));
  for (let i = letters.length - 1; i > 0; i--) {
    const j = crypto.getRandomValues(new Uint32Array(1))[0] % (i + 1);
    [letters[i], letters[j]] = [letters[j], letters[i]];
  }
  return letters.join("");
}

// Turns server field errors into { field: { text } }.
function serverErrors(err, i18n) {
  return Object.fromEntries(Object.entries(fieldErrors(err.data, i18n)).map(([f, text]) => [f, { text }]));
}

// Name, email and phone fields, used for both "add" and "edit".
function ExpertFields({ form, update, errorText }) {
  const { t } = useLanguage();
  return (
    <>
      <TextInput id="expert_name" label={t("form.fullName")} placeholder={t("form.fullName")} icon={<UserIcon />}
        value={form.full_name} onChange={(e) => update("full_name", e.target.value)} error={errorText("full_name")} />
      <TextInput id="expert_email" type="email" ltr label={t("form.email")} placeholder={t("form.email")} icon={<MailIcon />}
        value={form.email} onChange={(e) => update("email", e.target.value)} error={errorText("email")} />
      <TextInput id="expert_phone" type="tel" ltr label={t("profile.phone")} placeholder="0300 1234567" icon={<PhoneIcon />}
        value={form.phone} onChange={(e) => update("phone", e.target.value)} error={errorText("phone")} />
    </>
  );
}

function useForm(initial) {
  const [form, setForm] = useState(initial);
  const [errors, setErrors] = useState({});
  const { t } = useLanguage();
  const update = (field, value) => {
    setForm((f) => ({ ...f, [field]: value }));
    setErrors((e) => ({ ...e, [field]: undefined }));
  };
  const errorText = (field) => (errors[field] ? errors[field].text ?? t(errors[field].key) : undefined);
  const checkBasics = () => {
    const found = {};
    if (form.full_name.trim().length < 2) found.full_name = { key: "form.nameRequired" };
    if (!EMAIL_PATTERN.test(form.email.trim())) found.email = { key: "form.emailInvalid" };
    return found;
  };
  return { form, setForm, errors, setErrors, update, errorText, checkBasics };
}

// Create a new expert with a temporary password.
function AddExpertForm({ onCreated, onCancel }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const f = useForm({ full_name: "", email: "", phone: "", temporary_password: generatePassword() });
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError(null);
    const found = f.checkBasics();
    if (!passwordMeetsRules(f.form.temporary_password)) found.temporary_password = { key: "form.passwordRules" };
    f.setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSaving(true);
    try {
      const expert = await apiPost("/api/admin/experts/", {
        full_name: f.form.full_name.trim(),
        email: f.form.email.trim(),
        phone: f.form.phone.trim(),
        temporary_password: f.form.temporary_password,
      });
      onCreated(expert, f.form.temporary_password);
    } catch (err) {
      if (err.status === 400) f.setErrors(serverErrors(err, i18n));
      else setFormError(err);
      setSaving(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className={`${card} space-y-4 mb-8`}>
      <h2 className="font-bold text-lg">{t("adminExperts.formTitle")}</h2>
      {formError && <StatusMessage tone="error">{friendlyError(formError, i18n)}</StatusMessage>}
      <div className="grid gap-4 md:grid-cols-2">
        <ExpertFields form={f.form} update={f.update} errorText={f.errorText} />
        <div>
          <div className="flex gap-2" dir="ltr">
            <TextInput id="temporary_password" ltr className="flex-1" label={t("adminExperts.tempPassword")}
              placeholder={t("adminExperts.tempPassword")} autoComplete="off" value={f.form.temporary_password}
              onChange={(e) => f.update("temporary_password", e.target.value)} error={f.errorText("temporary_password")} />
            <button type="button" onClick={() => f.update("temporary_password", generatePassword())}
              className="shrink-0 h-[52px] text-sm font-semibold border border-brand-input-border bg-white rounded-2xl px-4 hover:bg-brand-surface">
              {t("adminExperts.generate")}
            </button>
          </div>
          <PasswordChecklist password={f.form.temporary_password} />
        </div>
      </div>
      <p className="text-sm text-brand-muted">{t("adminExperts.tempHint")}</p>
      <div className="flex flex-col sm:flex-row gap-3">
        <Button variant="secondary" onClick={onCancel}>{t("adminUsers.cancel")}</Button>
        <Button type="submit" loading={saving}>{t("adminExperts.create")}</Button>
      </div>
    </form>
  );
}

// Shown once after creating an expert: the sign-in details to hand over.
function CreatedDetails({ expert, password, onClose }) {
  const { t } = useLanguage();
  const [copied, setCopied] = useState(false);
  const address = window.location.origin + "/login";
  const text = `LeafGuard AI\n${t("adminExperts.signInAt")}: ${address}\n${t("form.email")}: ${expert.email}\n${t("adminExperts.detailsPassword")}: ${password}`;

  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  }

  return (
    <Dialog title={t("adminExperts.createdTitle")} onClose={onClose}>
      <p className="text-sm text-brand-muted mb-4">{t("adminExperts.createdText")}</p>
      <dl className="bg-brand-surface border border-brand-input-border rounded-2xl p-4 text-sm space-y-2 mb-5">
        <div><dt className="text-brand-muted">{t("adminExperts.signInAt")}</dt><dd className="font-semibold" dir="ltr">{address}</dd></div>
        <div><dt className="text-brand-muted">{t("form.email")}</dt><dd className="font-semibold" dir="ltr">{expert.email}</dd></div>
        <div><dt className="text-brand-muted">{t("adminExperts.detailsPassword")}</dt><dd className="font-semibold font-mono" dir="ltr" data-testid="temp-password">{password}</dd></div>
      </dl>
      <div className="flex gap-3">
        <Button variant="secondary" onClick={copy}>{copied ? t("adminExperts.copied") : t("adminExperts.copy")}</Button>
        <Button onClick={onClose}>{t("adminExperts.done")}</Button>
      </div>
    </Dialog>
  );
}

// Change an expert's name, email or phone (never the password).
function EditExpertDialog({ expert, onClose, onSaved }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const f = useForm({ full_name: expert.full_name, email: expert.email, phone: formatPhone(expert.phone) });
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState(null);

  async function save(event) {
    event.preventDefault();
    const found = f.checkBasics();
    f.setErrors(found);
    if (Object.keys(found).length > 0) return;
    setSaving(true);
    try {
      const updated = await apiRequest(`/api/admin/experts/${expert.id}/`, {
        method: "PATCH",
        body: { full_name: f.form.full_name.trim(), email: f.form.email.trim(), phone: f.form.phone.trim() },
      });
      onSaved(updated);
    } catch (err) {
      if (err.status === 400) f.setErrors(serverErrors(err, i18n));
      else setFormError(err);
      setSaving(false);
    }
  }

  return (
    <Dialog title={t("adminExperts.editTitle")} onClose={onClose}>
      <form onSubmit={save} noValidate className="space-y-4">
        <p className="text-sm text-brand-muted">{t("adminExperts.editText")}</p>
        {formError && <StatusMessage tone="error">{friendlyError(formError, i18n)}</StatusMessage>}
        <ExpertFields form={f.form} update={f.update} errorText={f.errorText} />
        <div className="flex gap-3 pt-1">
          <Button variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
          <Button type="submit" loading={saving}>{t("adminExperts.save")}</Button>
        </div>
      </form>
    </Dialog>
  );
}

// Permanently delete an expert account (with an optional reason for the audit log).
function DeleteExpertDialog({ expert, onClose, onDeleted }) {
  const i18n = useLanguage();
  const { t } = i18n;
  const [reason, setReason] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  async function remove() {
    setSaving(true);
    try {
      await apiRequest(`/api/admin/experts/${expert.id}/`, { method: "DELETE", body: { reason: reason.trim() } });
      onDeleted();
    } catch (err) {
      setError(err);
      setSaving(false);
    }
  }

  return (
    <Dialog title={t("adminExperts.deleteTitle", { name: expert.full_name })} onClose={onClose}>
      <p className="text-sm text-brand-muted mb-4">{t("adminExperts.deleteText")}</p>
      <label htmlFor="delete_reason" className="text-sm font-semibold block mb-1.5">{t("adminUsers.reason")}</label>
      <textarea id="delete_reason" rows={2} maxLength={500} value={reason} onChange={(e) => setReason(e.target.value)}
        className="w-full border border-brand-input-border rounded-2xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary" />
      <p className="text-xs text-brand-muted mt-1 mb-4">{t("adminUsers.reasonHint")}</p>
      {error && <div className="mb-4"><StatusMessage tone="error">{friendlyError(error, i18n)}</StatusMessage></div>}
      <div className="flex gap-3">
        <Button variant="secondary" onClick={onClose}>{t("adminUsers.cancel")}</Button>
        <Button variant="danger" onClick={remove} loading={saving}>{t("adminExperts.confirmDelete")}</Button>
      </div>
    </Dialog>
  );
}

// Expert accounts page: add, edit, suspend/reactivate and delete experts.
export default function AdminExpertsPage() {
  const i18n = useLanguage();
  const { t } = i18n;
  const [search, setSearch] = useState("");
  const list = useAccountList({ search, role: "expert", status: "" });
  const [adding, setAdding] = useState(false);
  const [created, setCreated] = useState(null); // { expert, password }
  const [dialog, setDialog] = useState(null); // { type: "edit" | "status" | "delete", expert }
  const [notice, setNotice] = useState("");

  const open = (type, expert) => {
    setNotice("");
    setDialog({ type, expert });
  };

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <div className="flex flex-wrap items-start justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-bold tracking-tight mb-2">{t("adminExperts.title")}</h1>
            <p className="text-brand-muted max-w-2xl">{t("adminExperts.subtitle")}</p>
          </div>
          {!adding && (
            <Button className="w-auto!" onClick={() => { setNotice(""); setAdding(true); }}>
              + {t("adminExperts.add")}
            </Button>
          )}
        </div>

        {adding && (
          <AddExpertForm
            onCancel={() => setAdding(false)}
            onCreated={(expert, password) => {
              setAdding(false);
              setCreated({ expert, password });
              list.reload();
            }}
          />
        )}

        <input type="search" aria-label={t("adminUsers.search")} placeholder={t("adminUsers.search")}
          value={search} onChange={(e) => setSearch(e.target.value)} className={`${selectClass} w-full mb-6`} />

        {notice && <div className="mb-5"><StatusMessage tone="success">{notice}</StatusMessage></div>}
        {list.error && <StatusMessage tone="error">{friendlyError(list.error, i18n)}</StatusMessage>}

        {list.loading && list.results.length === 0 ? (
          <p className="text-brand-muted">{t("adminUsers.loading")}</p>
        ) : list.results.length === 0 ? (
          <p className="text-brand-muted bg-white border border-brand-input-border rounded-2xl p-6">
            {search ? t("adminUsers.none") : t("adminExperts.none")}
          </p>
        ) : (
          <>
            <AccountTable
              accounts={list.results}
              actions={(expert) => (
                <>
                  <TableButton onClick={() => open("edit", expert)}>{t("adminExperts.edit")}</TableButton>
                  <TableButton tone={expert.is_active ? "danger" : "default"} onClick={() => open("status", expert)}>
                    {t(expert.is_active ? "adminUsers.suspend" : "adminUsers.reactivate")}
                  </TableButton>
                  <TableButton tone="danger" onClick={() => open("delete", expert)}>{t("adminExperts.delete")}</TableButton>
                </>
              )}
            />
            <Pager page={list.page} pages={list.pages} count={list.count} setPage={list.setPage} />
          </>
        )}
      </main>

      {created && <CreatedDetails expert={created.expert} password={created.password} onClose={() => setCreated(null)} />}

      {dialog?.type === "edit" && (
        <EditExpertDialog expert={dialog.expert} onClose={() => setDialog(null)}
          onSaved={(updated) => { list.replace(updated); setDialog(null); setNotice(t("adminExperts.editedDone")); }} />
      )}
      {dialog?.type === "status" && (
        <AccountStatusDialog account={dialog.expert} onClose={() => setDialog(null)}
          onDone={(updated, message) => { list.replace(updated); setDialog(null); setNotice(message); }} />
      )}
      {dialog?.type === "delete" && (
        <DeleteExpertDialog expert={dialog.expert} onClose={() => setDialog(null)}
          onDeleted={() => { setNotice(t("adminExperts.deletedDone", { name: dialog.expert.full_name })); list.remove(dialog.expert.id); setDialog(null); list.reload(); }} />
      )}
    </div>
  );
}
