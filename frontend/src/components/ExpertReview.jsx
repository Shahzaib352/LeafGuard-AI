import { useState } from "react";

import Button from "./Button.jsx";
import StatusMessage from "./StatusMessage.jsx";
import { apiPost } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6";
const formatDate = (value) =>
  new Date(value).toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });

// ET-09: ask an expert. ER-05: the expert's result beside the AI's.
export default function ExpertReview({ scan, onChange }) {
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [open, setOpen] = useState(false);
  const [note, setNote] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const review = scan.review;
  const name = (d) => (language === "ur" ? d.name_ur : d.name_en);

  if (!review && !["analysed", "uncertain"].includes(scan.status)) return null;

  async function send(event) {
    event.preventDefault();
    setSending(true);
    setError(null);
    try {
      const created = await apiPost(`/api/scans/${scan.id}/review/`, { note });
      onChange({ ...scan, review: created });
    } catch (err) {
      setError(friendlyError(err, i18n));
    } finally {
      setSending(false);
    }
  }

  if (!review) {
    return (
      <section className={card} data-testid="expert-review">
        <h2 className="font-bold text-lg mb-1">{t("review.askTitle")}</h2>
        <p className="text-sm text-brand-muted mb-4">{t("review.askText")}</p>
        {!open ? (
          <button type="button" onClick={() => setOpen(true)}
            className="text-sm font-bold px-4 py-2 rounded-xl border border-brand-input-border bg-white hover:bg-brand-surface">
            {t("review.askButton")}
          </button>
        ) : (
          <form onSubmit={send} className="space-y-3">
            {error && <StatusMessage tone="error">{error}</StatusMessage>}
            <label htmlFor="review_note" className="block text-sm font-semibold">{t("review.noteLabel")}</label>
            <textarea id="review_note" rows={3} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)}
              placeholder={t("review.notePlaceholder")}
              className="w-full border border-brand-input-border rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary" />
            <div className="w-48"><Button type="submit" loading={sending}>{t("review.send")}</Button></div>
          </form>
        )}
      </section>
    );
  }

  if (review.status === "waiting") {
    return (
      <section className={card} data-testid="expert-review">
        <div className="flex items-center justify-between gap-2 mb-2">
          <h2 className="font-bold text-lg">{t("review.title")}</h2>
          <span className="rounded-full border border-amber-200 bg-amber-50 text-amber-800 text-xs font-semibold px-2.5 py-1">{t("review.waiting")}</span>
        </div>
        <p className="text-sm">{t("review.waitingText")}</p>
        {review.farmer_note && <p className="text-sm text-brand-muted mt-2">{t("review.yourNote")}: {review.farmer_note}</p>}
      </section>
    );
  }

  const ai = scan.status === "analysed" ? (scan.is_healthy ? t("result.healthy") : scan.disease_detail && name(scan.disease_detail)) : t("scanStatus.uncertain");
  const expert = review.is_healthy ? t("result.healthy") : review.disease_detail && name(review.disease_detail);
  return (
    <section className={card} data-testid="expert-review">
      <div className="flex items-center justify-between gap-2 mb-4">
        <h2 className="font-bold text-lg">{t("review.title")}</h2>
        <span className="rounded-full border border-green-300 bg-green-50 text-green-900 text-xs font-semibold px-2.5 py-1">{t("review.reviewed")}</span>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-xl border border-brand-input-border p-3">
          <p className="text-xs text-brand-muted mb-1">{t("review.aiResult")}</p>
          <p className="font-bold">{ai}</p>
          {scan.confidence && <p className="text-xs text-brand-muted"><bdi>{Math.round(scan.confidence * 100)}%</bdi></p>}
        </div>
        <div className="rounded-xl border-2 border-brand-primary p-3">
          <p className="text-xs text-brand-muted mb-1">{t("review.expertResult")}</p>
          <p className="font-bold">{expert}</p>
          <p className="text-xs text-brand-muted">{t(review.decision === "confirmed" ? "review.confirmed" : "review.corrected")}</p>
        </div>
      </div>
      <p className="text-sm mt-4"><span className="font-semibold">{t("review.reason")}:</span> {review.reason}</p>
      <p className="text-xs text-brand-muted mt-2">{review.expert_name} · {formatDate(review.reviewed_at)}</p>
    </section>
  );
}
