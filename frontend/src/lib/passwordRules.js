// Password rules (AS-01). The backend checks the same rules in
// backend/accounts/validators.py. Keep both lists the same.
export const PASSWORD_RULES = [
  { id: "length", label: "At least 8 characters", test: (p) => p.length >= 8 },
  { id: "upper", label: "One capital letter (A-Z)", test: (p) => /[A-Z]/.test(p) },
  { id: "lower", label: "One small letter (a-z)", test: (p) => /[a-z]/.test(p) },
  { id: "number", label: "One number (0-9)", test: (p) => /[0-9]/.test(p) },
  { id: "special", label: "One special character (@ # $)", test: (p) => /[^A-Za-z0-9]/.test(p) },
];

export function passwordMeetsRules(password) {
  return PASSWORD_RULES.every((rule) => rule.test(password));
}
