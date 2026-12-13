// Text field in the LeafGuard AI style.
// label: read by screen readers (the placeholder is what users see).
// icon: optional icon shown at the start of the field.
// error: message shown in red under the field.
// rightSlot: optional element at the end, for example a show-password button.
// ltr: keep the field left-to-right even on Urdu pages (emails, passwords, phone numbers).
export default function TextInput({ id, label, icon, error, rightSlot, ltr = false, className = "", ...props }) {
  return (
    <div className={className}>
      <label htmlFor={id} className="sr-only">
        {label}
      </label>
      <div className="relative" dir={ltr ? "ltr" : undefined}>
        {icon && (
          <div className="absolute inset-y-0 start-0 ps-4 flex items-center pointer-events-none text-brand-muted">
            {icon}
          </div>
        )}
        <input
          id={id}
          aria-invalid={error ? "true" : undefined}
          aria-describedby={error ? `${id}-error` : undefined}
          className={`block w-full ${icon ? "ps-11" : "ps-4"} ${rightSlot ? "pe-12" : "pe-4"} py-3.5 bg-white border rounded-2xl text-brand-dark placeholder:text-gray-400 text-sm sm:text-base shadow-input transition-all duration-200 focus:outline-none focus:ring-2 focus:border-transparent ${
            error ? "border-red-400 focus:ring-red-400" : "border-brand-input-border focus:ring-brand-primary"
          }`}
          {...props}
        />
        {rightSlot && <div className="absolute inset-y-0 end-0 pe-4 flex items-center">{rightSlot}</div>}
      </div>
      {error && (
        <p id={`${id}-error`} className="mt-1.5 text-sm text-red-600">
          {error}
        </p>
      )}
    </div>
  );
}
