"""Farms and fields are only for normal users (not experts or admins)."""

from accounts.permissions import HasRole


class IsUserRole(HasRole):
    allowed_roles = ("user",)
