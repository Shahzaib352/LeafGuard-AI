"""
Adds "error_codes" to every validation error reply, next to the English
messages. Example:

    {"email": ["An account with this email already exists..."],
     "error_codes": {"email": ["email_taken"]}}

The frontend uses the codes to show each message in English or Urdu (AS-05).
"""

from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler as drf_exception_handler


def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is not None and isinstance(exc, ValidationError) and isinstance(response.data, dict):
        response.data["error_codes"] = exc.get_codes()
    return response
