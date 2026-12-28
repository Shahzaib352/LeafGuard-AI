from django.db import transaction
from django.db.models import Case, IntegerField, Value, When
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsExpertRole, IsUserRole
from accounts.views import try_to_send
from audit.models import AuditLog, record
from scans.models import Scan

from .emails import send_review_done_email
from .models import Notification, ReviewCase
from .serializers import (
    DecisionSerializer, ExpertCaseSerializer, NotificationSerializer, ReviewRequestSerializer,
    ReviewSummarySerializer,
)

REVIEWABLE = ("analysed", "uncertain")


class RequestReviewView(APIView):
    """ET-09: POST /api/scans/<id>/review/ - the owner asks an expert to look at a result."""

    permission_classes = [IsAuthenticated, IsUserRole]

    def post(self, request, pk):
        scan = get_object_or_404(Scan, pk=pk, owner=request.user)
        if scan.status not in REVIEWABLE:
            return Response(
                {"detail": "Only a scan with an AI result can be sent to an expert.", "code": "not_reviewable"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if hasattr(scan, "review"):
            return Response(
                {"detail": "An expert review has already been requested for this scan.", "code": "already_requested"},
                status=status.HTTP_409_CONFLICT,
            )
        data = ReviewRequestSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        case = ReviewCase.objects.create(scan=scan, farmer_note=data.validated_data.get("note", ""))
        return Response(ReviewSummarySerializer(case).data, status=status.HTTP_201_CREATED)


class ExpertCaseListView(generics.ListAPIView):
    """ER-01: GET /api/expert/cases/?status=waiting|reviewed&crop=<id>&confidence=low|high

    Waiting cases come first; among them, low-confidence ("not sure") cases first,
    then the newest.
    """

    serializer_class = ExpertCaseSerializer
    permission_classes = [IsAuthenticated, IsExpertRole]

    def get_queryset(self):
        params = self.request.query_params
        cases = ReviewCase.objects.select_related(
            "scan", "scan__owner", "scan__crop", "scan__predicted_crop", "scan__disease", "scan__field",
            "disease", "expert",
        )
        state = params.get("status", "waiting")
        if state in ("waiting", "reviewed"):
            cases = cases.filter(status=state)
        crop = params.get("crop")
        if crop and crop.isdigit():
            cases = cases.filter(scan__crop_id=crop)
        if params.get("confidence") == "low":
            cases = cases.filter(scan__status="uncertain")
        elif params.get("confidence") == "high":
            cases = cases.filter(scan__status="analysed")
        urgent = Case(When(scan__status="uncertain", then=Value(0)), default=Value(1), output_field=IntegerField())
        if state == "reviewed":
            return cases.order_by("-reviewed_at")
        return cases.annotate(urgent=urgent).order_by("urgent", "-created_at")


class ExpertCaseDetailView(generics.RetrieveAPIView):
    """ER-02: GET /api/expert/cases/<id>/"""

    serializer_class = ExpertCaseSerializer
    permission_classes = [IsAuthenticated, IsExpertRole]
    queryset = ReviewCase.objects.select_related("scan", "scan__owner", "disease", "expert")


class ExpertDecisionView(APIView):
    """ER-03: POST /api/expert/cases/<id>/decision/ - confirm or correct, with a reason.

    ER-05: the user gets a notification in the app and an email.
    """

    permission_classes = [IsAuthenticated, IsExpertRole]

    def post(self, request, pk):
        with transaction.atomic():
            case = get_object_or_404(ReviewCase.objects.select_for_update().select_related("scan"), pk=pk)
            if case.status == ReviewCase.Status.REVIEWED:
                return Response(
                    {"detail": "This case has already been reviewed.", "code": "already_reviewed"},
                    status=status.HTTP_409_CONFLICT,
                )
            data = DecisionSerializer(data=request.data, context={"case": case})
            data.is_valid(raise_exception=True)
            v = data.validated_data
            case.decision, case.disease, case.is_healthy = v["decision"], v.get("disease"), v.get("is_healthy", False)
            case.reason, case.expert = v["reason"], request.user
            case.status, case.reviewed_at = ReviewCase.Status.REVIEWED, timezone.now()
            case.save()
            Notification.objects.create(user=case.scan.owner, kind=Notification.Kind.REVIEW_DONE, scan=case.scan)
            record(
                request.user, AuditLog.Action.REVIEW_DONE, target=case.scan.owner, reason=case.reason,
                details={"scan": case.scan_id, "decision": case.decision,
                         "disease": case.disease.name_en if case.disease else ("Healthy" if case.is_healthy else "")},
            )
        try_to_send(lambda _user: send_review_done_email(case), case.scan.owner)
        return Response(ExpertCaseSerializer(case, context={"request": request}).data)


class NotificationListView(APIView):
    """ER-05: GET /api/notifications/ - the newest 20 and how many are unread."""

    def get(self, request):
        items = request.user.notifications.all()
        return Response({
            "unread": items.filter(is_read=False).count(),
            "results": NotificationSerializer(items[:20], many=True).data,
        })


class NotificationReadView(APIView):
    """POST /api/notifications/read/ with {"id": n} marks one as read; without an id, all."""

    def post(self, request):
        items = request.user.notifications.filter(is_read=False)
        if request.data.get("id"):
            items = items.filter(id=request.data["id"])
        items.update(is_read=True)
        return Response(status=status.HTTP_204_NO_CONTENT)
