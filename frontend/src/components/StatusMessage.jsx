// Coloured message box. tone="success" (green), "error" (red) or "info" (neutral).
export default function StatusMessage({ tone = "info", children }) {
  const styles = {
    success: "bg-brand-accent/10 border-brand-accent/30 text-brand-primary",
    error: "bg-red-50 border-red-200 text-red-700",
    info: "bg-white border-brand-input-border text-brand-dark",
  };

  return (
    <div role={tone === "error" ? "alert" : "status"} className={`border rounded-2xl px-4 py-3 text-sm ${styles[tone]}`}>
      {children}
    </div>
  );
}
