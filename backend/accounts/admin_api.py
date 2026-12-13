"""
Admin endpoints (AP-02 and expert accounts). Only the admin role can use them.

GET    /api/admin/stats/                     numbers for the admin dashboard
GET    /api/admin/users/                     list users and experts
                                             (?search=, ?role=user|expert, ?status=active|suspended, ?page=)
POST   /api/admin/users/<id>/suspend/        suspend an account (optional reason)
POST   /api/admin/users/<id>/reactivate/     reactivate an account (optional reason)
POST   /api/admin/experts/                   create an expert with a temporary password
PATCH  /api/admin/experts/<id>/              change an expert's name, email or phone
DELETE /api/admin/experts/<id>/              delete an expert account

Admin accounts never appear in these lists and cannot be changed here.
Every change is written to the audit log.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers, status
from rest_framework.fields import get_error_detail
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from audit.models import AuditLog, record

from .permissions import IsAdminRole
from .serializers import check_full_name, normalise_phone

User = get_user_model()
MANAGED_ROLES = [User.Role.USER, User.Role.EXPERT]


def managed_accounts():
    """Users and experts. Admin accounts are never listed or changed here."""
    return User.objects.filter(role__in=MANAGED_ROLES)


def sign_out_everywhere(user):
    for outstanding in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=outstanding)


# --- Serializers -------------------------------------------------------------

class AdminUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "email", "full_name", "phone", "role", "is_active", "is_email_verified",
            "must_change_password", "date_joined", "last_login",
        ]
        read_only_fields = fields


class ReasonSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=500, required=False, allow_blank=True)


def check_unique_email(value, exclude_pk=None):
    email = value.strip().lower()
    taken = User.objects.filter(email__iexact=email)
    if exclude_pk:
        taken = taken.exclude(pk=exclude_pk)
    if taken.exists():
        raise serializers.ValidationError("An account with this email already exists.", code="email_taken")
    return email


class ExpertCreateSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=254)
    phone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    temporary_password = serializers.CharField(trim_whitespace=False, max_length=128)

    def validate_full_name(self, value):
        return check_full_name(value)

    def validate_email(self, value):
        return check_unique_email(value)

    def validate_phone(self, value):
        return normalise_phone(value)

    def validate(self, attrs):
        candidate = User(email=attrs["email"], full_name=attrs["full_name"])
        try:
            validate_password(attrs["temporary_password"], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"temporary_password": get_error_detail(exc)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["temporary_password"],
            full_name=validated_data["full_name"],
            phone=validated_data.get("phone", ""),
            role=User.Role.EXPERT,
            # The admin vouches for the expert, so no verification email is needed.
            is_email_verified=True,
            must_change_password=True,
        )


class ExpertUpdateSerializer(serializers.ModelSerializer):
    """The admin can change an expert's details, but never their password."""

    class Meta:
        model = User
        fields = ["full_name", "email", "phone"]

    def validate_full_name(self, value):
        return check_full_name(value)

    def validate_email(self, value):
        return check_unique_email(value, exclude_pk=self.instance.pk)

    def validate_phone(self, value):
        return normalise_phone(value)


# --- Views -------------------------------------------------------------------

class AdminStatsView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        accounts = managed_accounts()
        return Response({
            "users": accounts.filter(role=User.Role.USER).count(),
            "experts": accounts.filter(role=User.Role.EXPERT).count(),
            "suspended": accounts.filter(is_active=False).count(),
        })


class AdminUserListView(generics.ListAPIView):
    """AP-02: search users by name or email, and filter by role and status."""

    permission_classes = [IsAdminRole]
    serializer_class = AdminUserSerializer

    def get_queryset(self):
        accounts = managed_accounts().order_by("-date_joined")
        params = self.request.query_params
        search = params.get("search", "").strip()
        if search:
            accounts = accounts.filter(Q(full_name__icontains=search) | Q(email__icontains=search))
        if params.get("role") in MANAGED_ROLES:
            accounts = accounts.filter(role=params["role"])
        if params.get("status") == "active":
            accounts = accounts.filter(is_active=True)
        elif params.get("status") == "suspended":
            accounts = accounts.filter(is_active=False)
        return accounts


class AdminSuspendView(APIView):
    """AP-02: a suspended account is signed out everywhere and cannot sign in."""

    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        account = get_object_or_404(managed_accounts(), pk=pk)
        reason = ReasonSerializer(data=request.data)
        reason.is_valid(raise_exception=True)
        if account.is_active:
            account.is_active = False
            account.save(update_fields=["is_active"])
            sign_out_everywhere(account)
            record(request.user, AuditLog.Action.USER_SUSPENDED, account, reason.validated_data.get("reason", ""))
        return Response(AdminUserSerializer(account).data)


class AdminReactivateView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        account = get_object_or_404(managed_accounts(), pk=pk)
        reason = ReasonSerializer(data=request.data)
        reason.is_valid(raise_exception=True)
        if not account.is_active:
            account.is_active = True
            account.save(update_fields=["is_active"])
            record(request.user, AuditLog.Action.USER_REACTIVATED, account, reason.validated_data.get("reason", ""))
        return Response(AdminUserSerializer(account).data)


class AdminExpertCreateView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request):
        serializer = ExpertCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        expert = serializer.save()
        # The temporary password is never written to the audit log.
        record(request.user, AuditLog.Action.EXPERT_CREATED, expert)
        return Response(AdminUserSerializer(expert).data, status=status.HTTP_201_CREATED)


class AdminExpertDetailView(APIView):
    permission_classes = [IsAdminRole]

    def get_expert(self, pk):
        return get_object_or_404(User.objects.filter(role=User.Role.EXPERT), pk=pk)

    def patch(self, request, pk):
        expert = self.get_expert(pk)
        before = {field: getattr(expert, field) for field in ["full_name", "email", "phone"]}
        serializer = ExpertUpdateSerializer(expert, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        changes = {f: [before[f], getattr(expert, f)] for f in before if before[f] != getattr(expert, f)}
        if changes:
            record(request.user, AuditLog.Action.EXPERT_UPDATED, expert, details={"changes": changes})
        return Response(AdminUserSerializer(expert).data)

    def delete(self, request, pk):
        expert = self.get_expert(pk)
        reason = ReasonSerializer(data=request.data)
        reason.is_valid(raise_exception=True)
        record(
            request.user, AuditLog.Action.EXPERT_DELETED, expert, reason.validated_data.get("reason", ""),
            details={"full_name": expert.full_name},
        )
        expert.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
