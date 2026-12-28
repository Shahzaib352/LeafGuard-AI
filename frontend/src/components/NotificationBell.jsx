import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router";

import { apiGet, apiPost } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/i18n.jsx";

const formatDate = (value) => new Date(value).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

// A short soft two-note chime, made in the browser (no sound file needed).
function chime() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    [[880, 0], [1320, 0.16]].forEach(([freq, at]) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(0.0001, ctx.currentTime + at);
      gain.gain.exponentialRampToValueAtTime(0.15, ctx.currentTime + at + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + at + 0.35);
      osc.connect(gain).connect(ctx.destination);
      osc.start(ctx.currentTime + at);
      osc.stop(ctx.currentTime + at + 0.4);
    });
    setTimeout(() => ctx.close(), 1000);
  } catch {
    // no sound available
  }
}

// ER-05: the bell in the top bar. Checks for new messages every minute.
export default function NotificationBell() {
  const { t } = useLanguage();
  const navigate = useNavigate();
  const [data, setData] = useState({ unread: 0, results: [] });
  const [open, setOpen] = useState(false);
  const box = useRef(null);
  const { user } = useAuth();
  const lastUnread = useRef(null);
  const soundOn = user?.notification_sound !== false;

  const load = useCallback(() => apiGet("/api/notifications/").then((d) => {
    // Play the chime when a new notification arrives (not on the first check).
    if (lastUnread.current !== null && d.unread > lastUnread.current && soundOn) chime();
    lastUnread.current = d.unread;
    setData(d);
  }).catch(() => {}), [soundOn]);
  useEffect(() => {
    load();
    const timer = setInterval(load, 60000);
    return () => clearInterval(timer);
  }, [load]);
  useEffect(() => {
    if (!open) return;
    const close = (e) => { if (box.current && !box.current.contains(e.target)) setOpen(false); };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, [open]);

  async function openItem(item) {
    setOpen(false);
    if (!item.is_read) await apiPost("/api/notifications/read/", { id: item.id }).catch(() => {});
    load();
    if (item.scan) navigate(`/scans/${item.scan}`);
  }

  return (
    <div className="relative" ref={box}>
      <button type="button" onClick={() => setOpen(!open)} aria-label={t("notify.label")} aria-expanded={open}
        className="relative p-2 rounded-xl hover:bg-brand-surface" data-testid="bell">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
          <path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" /><path d="M13.7 21a2 2 0 0 1-3.4 0" />
        </svg>
        {data.unread > 0 && (
          <span className="absolute -top-0.5 -end-0.5 min-w-[18px] h-[18px] rounded-full bg-red-600 text-white text-[11px] font-bold flex items-center justify-center px-1" data-testid="bell-count">
            {data.unread}
          </span>
        )}
      </button>
      {open && (
        <div className="absolute bottom-full start-0 mb-2 w-72 bg-white border border-brand-input-border rounded-2xl shadow-lg z-20 p-2">
          {data.results.length === 0 && <p className="text-sm text-brand-muted p-3">{t("notify.empty")}</p>}
          {data.results.map((item) => (
            <button key={item.id} type="button" onClick={() => openItem(item)}
              className={`w-full text-start p-3 rounded-xl hover:bg-brand-surface ${item.is_read ? "" : "bg-brand-cream"}`}>
              <p className={`text-sm ${item.is_read ? "" : "font-bold"}`}>{t(`notify.${item.kind}`)}</p>
              <p className="text-xs text-brand-muted"><bdi>{formatDate(item.created_at)}</bdi></p>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
