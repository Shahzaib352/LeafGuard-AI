import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import AppHeader from "../components/AppHeader.jsx";
import Button from "../components/Button.jsx";
import StatusMessage from "../components/StatusMessage.jsx";
import { apiGet, apiPost, mediaUrl } from "../lib/api.js";
import { friendlyError } from "../lib/errors.js";
import { useLanguage } from "../lib/i18n.jsx";

const card = "bg-white border border-brand-input-border rounded-2xl shadow-input p-6";
const field = "w-full border border-brand-input-border rounded-xl px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-brand-primary";
const percent = (v) => Math.round(Number(v) * 100);

// ER-02: everything about one case. ER-03: confirm or correct, with a reason.
export default function ExpertCasePage() {
  const { caseId } = useParams();
  const i18n = useLanguage();
  const { t, language } = i18n;
  const [item, setItem] = useState(null);
  const [diseases, setDiseases] = useState([]);
  const [choice, setChoice] = useState("");
  const [answer, setAnswer] = useState("");
  const [reason, setReason] = useState("");
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState(null);
  const name = (d) => (language === "ur" ? d.name_ur : d.name_en);

  useEffect(() => {
    apiGet(`/api/expert/cases/${caseId}/`).then((c) => {
      setItem(c);
      setChoice(c.scan.status === "analysed" ? "confirmed" : "corrected");
      const crops = [c.scan.crop_detail, c.scan.predicted_crop_detail].filter(Boolean)
        .filter((crop, i, all) => all.findIndex((x) => x.id === crop.id) === i);
      Promise.all(crops.map((crop) => apiGet(`/api/diseases/?crop=${crop.id}`).then((list) => list.map((d) => ({ ...d, crop_detail: crops.length > 1 ? crop : null })))))
        .then((lists) => setDiseases(lists.flat())).catch(() => setDiseases([]));
    }).catch((err) => setMessage({ tone: "error", text: friendlyError(err, i18n) }));
  }, [caseId, i18n]);

  async function submit(event) {
    event.preventDefault();
    if (!reason.trim() || (choice === "corrected" && !answer)) {
      setMessage({ tone: "error", text: t("expertCase.fillIn") });
      return;
    }
    setSaving(true);
    setMessage(null);
    const body = { decision: choice, reason };
    if (choice === "corrected") Object.assign(body, answer === "healthy" ? { is_healthy: true } : { disease: Number(answer) });
    try {
      setItem(await apiPost(`/api/expert/cases/${caseId}/decision/`, body));
      setMessage({ tone: "success", text: t("expertCase.saved") });
    } catch (err) {
      setMessage({ tone: "error", text: friendlyError(err, i18n) });
    } finally {
      setSaving(false);
    }
  }

  const scan = item?.scan;
  const ai = scan && (scan.status === "analysed" ? (scan.is_healthy ? t("result.healthy") : scan.disease_detail && name(scan.disease_detail)) : t("scanStatus.uncertain"));
  const rows = scan ? [
    [t("scan.crop"), scan.crop_detail ? name(scan.crop_detail) : t("scans.cropUnknown")],
    scan.crop_auto && [t("expertCase.cropAuto"), t("expertCase.yes")],
    scan.crop_mismatch && [t("expertCase.looksLike"), scan.predicted_crop_detail && name(scan.predicted_crop_detail)],
    scan.field_name && [t("scan.field"), scan.field_name],
    [t("expertCase.farmer"), item.farmer_name],
    [t("expertCase.model"), scan.model_version],
  ].filter(Boolean) : [];

  return (
    <div className="min-h-screen bg-brand-cream">
      <AppHeader />
      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <Link to="/expert/cases" className="text-sm text-brand-muted hover:underline">‹ {t("expertCase.back")}</Link>
        <h1 className="text-3xl font-bold tracking-tight mt-3 mb-6">{t("expertCase.title")}</h1>
        {message && <div className="mb-5"><StatusMessage tone={message.tone}>{message.text}</StatusMessage></div>}
        {scan && (
          <div className="grid gap-6 md:grid-cols-2">
            <img src={mediaUrl(scan.image_url)} alt={t("scans.photoAlt")} className="w-full rounded-2xl border border-brand-input-border bg-white object-contain max-h-[32rem]" />
            <div className="space-y-5">
              <section className={card} data-testid="case-ai">
                <h2 className="font-bold text-lg mb-3">{t("review.aiResult")}</h2>
                <p className="text-xl font-bold">{ai}</p>
                {scan.confidence && <p className="text-sm text-brand-muted">{t("result.confidence", { value: percent(scan.confidence) })}</p>}
                {scan.top_predictions?.length > 0 && (
                  <ul className="mt-3 space-y-1 text-sm">
                    {scan.top_predictions.map((p) => (
                      <li key={`${p.crop}-${p.disease}`} className="flex justify-between gap-3">
                        <span>{language === "ur" ? p.disease_ur : p.disease_en} <span className="text-brand-muted">· {language === "ur" ? p.crop_ur : p.crop_en}</span></span>
                        <bdi className="font-semibold">{percent(p.probability)}%</bdi>
                      </li>
                    ))}
                  </ul>
                )}
                <dl className="mt-4 border-t border-brand-input-border pt-3 space-y-2 text-sm">
                  {rows.map(([k, v]) => <div key={k} className="flex justify-between gap-4"><dt className="text-brand-muted">{k}</dt><dd className="font-medium">{v}</dd></div>)}
                </dl>
                <div className="mt-4 rounded-xl bg-brand-cream p-3 text-sm">
                  <p className="font-semibold mb-1">{t("expertCase.note")}</p>
                  <p>{item.farmer_note || t("expertCase.noNote")}</p>
                </div>
              </section>

              {item.status === "reviewed" ? (
                <section className={card} data-testid="case-decision">
                  <h2 className="font-bold text-lg mb-2">{t("review.expertResult")}</h2>
                  <p className="font-bold">{item.is_healthy ? t("result.healthy") : item.disease_detail && name(item.disease_detail)}</p>
                  <p className="text-xs text-brand-muted">{t(item.decision === "confirmed" ? "review.confirmed" : "review.corrected")} · {item.expert_name}</p>
                  <p className="text-sm mt-3"><span className="font-semibold">{t("review.reason")}:</span> {item.reason}</p>
                </section>
              ) : (
                <form onSubmit={submit} className={`${card} space-y-4`} data-testid="case-form">
                  <h2 className="font-bold text-lg">{t("expertCase.yourDecision")}</h2>
                  <fieldset className="space-y-2 text-sm">
                    {scan.status === "analysed" && (
                      <label className="flex items-center gap-2"><input type="radio" name="choice" checked={choice === "confirmed"} onChange={() => setChoice("confirmed")} /> {t("expertCase.confirm")}</label>
                    )}
                    <label className="flex items-center gap-2"><input type="radio" name="choice" checked={choice === "corrected"} onChange={() => setChoice("corrected")} /> {t("expertCase.correct")}</label>
                  </fieldset>
                  {choice === "corrected" && (
                    <div>
                      <label htmlFor="answer" className="block text-sm font-semibold mb-1">{t("expertCase.correctResult")}</label>
                      <select id="answer" className={field} value={answer} onChange={(e) => setAnswer(e.target.value)}>
                        <option value="">{t("expertCase.choose")}</option>
                        <option value="healthy">{t("result.healthy")}</option>
                        {diseases.map((d) => <option key={d.id} value={d.id}>{name(d)}{d.crop_detail ? ` · ${name(d.crop_detail)}` : ""}</option>)}
                      </select>
                    </div>
                  )}
                  <div>
                    <label htmlFor="reason" className="block text-sm font-semibold mb-1">{t("review.reason")}</label>
                    <textarea id="reason" rows={3} maxLength={500} className={field} value={reason} onChange={(e) => setReason(e.target.value)} placeholder={t("expertCase.reasonPlaceholder")} />
                  </div>
                  <div className="w-48"><Button type="submit" loading={saving}>{t("expertCase.submit")}</Button></div>
                </form>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
