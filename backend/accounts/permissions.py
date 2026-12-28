"""Role checks for API endpoints. Example: permission_classes = [IsAdminRole]"""

from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    """Allows only signed-in users whose role is in allowed_roles."""

    allowed_roles: tuple = ()

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in self.allowed_roles)


class IsAdminRole(HasRole):
    allowed_roles = ("admin",)


class IsExpertRole(HasRole):
    allowed_roles = ("expert",)


class IsUserRole(HasRole):
    allowed_roles = ("user",)


class PasswordChangeNotRequired(BasePermission):
    """
    Blocks an expert who still has the temporary password an admin gave them.
    Only the endpoints for "who am I", changing the password and signing out
    stay open until they choose their own password.
    """

    message = "Please choose your own password first."
    code = "password_change_required"

    def has_permission(self, request, view):
        user = request.user
        return not (user and user.is_authenticated and user.must_change_password)
