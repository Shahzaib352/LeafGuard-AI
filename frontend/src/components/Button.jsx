// Main button of the app. variant="primary" (dark green), "secondary" (white)
// or "danger" (red, for suspending and deleting).
// loading=true shows a spinner and blocks clicks.
export default function Button({
  children,
  type = "button",
  variant = "primary",
  loading = false,
  disabled = false,
  className = "",
  ...props
}) {
  const styles = {
    primary:
      "bg-brand-primary hover:bg-brand-primary-hover text-white shadow-btn focus:ring-brand-primary",
    secondary:
      "bg-white hover:bg-brand-surface text-brand-dark border border-brand-input-border shadow-input focus:ring-brand-primary",
    danger: "bg-red-700 hover:bg-red-800 text-white focus:ring-red-700",
  };

  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={`w-full py-3.5 px-6 rounded-2xl font-bold text-base tracking-wide flex items-center justify-center gap-2 transition duration-200 active:scale-[0.99] focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-60 disabled:cursor-not-allowed ${styles[variant]} ${className}`}
      {...props}
    >
      {loading && (
        <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" aria-hidden="true" />
      )}
      {children}
    </button>
  );
}
