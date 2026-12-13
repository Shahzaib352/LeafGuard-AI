// LeafGuard AI logo: two leaves and the name.
// size="md" for headers, size="lg" for sign-in pages.
export default function Logo({ size = "md", className = "" }) {
  const iconSize = size === "lg" ? "w-10 h-10" : "w-8 h-8";
  const textSize = size === "lg" ? "text-2xl" : "text-xl";

  return (
    <div className={`flex items-center gap-2.5 ${className}`}>
      <svg className={iconSize} viewBox="0 0 36 36" fill="none" aria-hidden="true">
        <path d="M18 19C18 11.5 10 7.5 4 10C3.5 17.5 9 24 16.5 24.5L18 19Z" fill="#48A337" />
        <path d="M18 19C18 9 24.5 4 32 5C32.5 14 26.5 23 18 25V19Z" fill="#173E23" />
      </svg>
      <span className={`${textSize} font-bold tracking-tight text-brand-dark`}>
        LeafGuard <span className="text-brand-accent font-extrabold">AI</span>
      </span>
    </div>
  );
}
