// Icons for the farm pages.

const base = {
  fill: "none",
  viewBox: "0 0 24 24",
  stroke: "currentColor",
  strokeWidth: 1.8,
  strokeLinecap: "round",
  strokeLinejoin: "round",
  "aria-hidden": true,
};

export function FarmIcon({ className = "h-6 w-6" }) {
  return (
    <svg className={className} {...base}>
      <path d="M3 21h18" />
      <path d="M5 21V11l7-5 7 5v10" />
      <path d="M10 21v-5h4v5" />
    </svg>
  );
}

export function SproutIcon({ className = "h-5 w-5" }) {
  return (
    <svg className={className} {...base}>
      <path d="M12 21v-9" />
      <path d="M12 12C12 8 9 5 4 5c0 4 3 7 8 7z" />
      <path d="M12 14c0-3.5 2.5-6 7-6 0 3.5-2.5 6-7 6z" />
    </svg>
  );
}

export function PinIcon({ className = "h-5 w-5" }) {
  return (
    <svg className={className} {...base}>
      <path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z" />
      <circle cx="12" cy="9.5" r="2.5" />
    </svg>
  );
}

export function BackIcon({ className = "h-4 w-4" }) {
  return (
    <svg className={`${className} rtl:rotate-180`} {...base}>
      <path d="M15 18l-6-6 6-6" />
    </svg>
  );
}
