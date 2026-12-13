"""
Password rules for LeafGuard AI (AS-01).

A password must have at least 8 characters (checked by Django's
MinimumLengthValidator) and must contain:
- one capital letter (A-Z)
- one small letter (a-z)
- one number (0-9)
- one special character, for example ! @ # $ %
"""

import re

from django.core.exceptions import ValidationError


class PasswordComplexityValidator:
    rules = [
        (r"[A-Z]", "password_no_upper", "one capital letter (A-Z)"),
        (r"[a-z]", "password_no_lower", "one small letter (a-z)"),
        (r"[0-9]", "password_no_number", "one number (0-9)"),
        (r"[^A-Za-z0-9]", "password_no_special", "one special character (for example ! @ # $ %)"),
    ]

    def validate(self, password, user=None):
        errors = [
            ValidationError(f"The password must contain at least {text}.", code=code)
            for pattern, code, text in self.rules
            if not re.search(pattern, password or "")
        ]
        if errors:
            raise ValidationError(errors)

    def get_help_text(self):
        parts = ", ".join(text for _, _, text in self.rules)
        return f"Your password must contain at least {parts}."
