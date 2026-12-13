// Password rules (AS-01). The backend checks the same rules in
// backend/accounts/validators.py. Keep both lists the same.
// The text of each rule is in translations.js under passwordRules.<id>.
export const PASSWORD_RULES = [
  { id: "length", test: (p) => p.length >= 8 },
  { id: "upper", test: (p) => /[A-Z]/.test(p) },
  { id: "lower", test: (p) => /[a-z]/.test(p) },
  { id: "number", test: (p) => /[0-9]/.test(p) },
  { id: "special", test: (p) => /[^A-Za-z0-9]/.test(p) },
];

export function passwordMeetsRules(password) {
  return PASSWORD_RULES.every((rule) => rule.test(password));
}
