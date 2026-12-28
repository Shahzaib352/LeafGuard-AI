"""
Scan API (DD-01, DD-02, DD-03, FM-03).

GET, POST           /api/scans/        my scans (newest first, 12 per page) / send a photo
                                       filters: ?field=<id> or ?field=none
GET, PATCH, DELETE  /api/scans/<id>/   one scan / change its crop or field / delete it

A photo is sent as a form upload (multipart) with "image", "source"
("upload" or "camera"), and optional "crop" and "field".
Only normal users can send scans. Each user only sees their own.
"""

from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle

from accounts.permissions import PasswordChangeNotRequired
from aimodel.analysis import analyse_safely
from farms.models import Field
from farms.permissions import IsUserRole
from farms.serializers import CropSerializer

from .models import Scan
from .serializers import ScanSerializer, ScanUpdateSerializer

USER_ONLY = [IsAuthenticated, PasswordChangeNotRequired, IsUserRole]


class ScanPages(PageNumberPagination):
    page_size = 12


class ScanUploadThrottle(UserRateThrottle):
    scope = "scan_upload"

    def allow_request(self, request, view):
        if request.method != "POST":
            return True
        return super().allow_request(request, view)


def filter_scans(scans, params):
    """FM-04: ?field=<id>|none &crop=<id> &disease=<id>|none &status= &date_from=YYYY-MM-DD &date_to=YYYY-MM-DD"""
    field = params.get("field")
    if field == "none":
        scans = scans.filter(field__isnull=True)
    elif field and field.isdigit():
        scans = scans.filter(field_id=int(field))
    crop = params.get("crop")
    if crop and crop.isdigit():
        scans = scans.filter(crop_id=int(crop))
    disease = params.get("disease")
    if disease == "none":
        scans = scans.filter(disease__isnull=True)
    elif disease and disease.isdigit():
        scans = scans.filter(disease_id=int(disease))
    status = params.get("status")
    if status in Scan.Status.values:
        scans = scans.filter(status=status)
    date_from = parse_date(params.get("date_from") or "") if params.get("date_from") else None
    date_to = parse_date(params.get("date_to") or "") if params.get("date_to") else None
    if date_from:
        scans = scans.filter(created_at__date__gte=date_from)
    if date_to:
        scans = scans.filter(created_at__date__lte=date_to)
    return scans


class FieldTimelineView(APIView):
    """FM-05: GET /api/fields/<id>/timeline/ - all scans of one field, oldest first."""

    permission_classes = USER_ONLY

    def get(self, request, pk):
        field = get_object_or_404(Field.objects.select_related("farm", "crop"), pk=pk, farm__owner=request.user)
        scans = field.scans.filter(owner=request.user).select_related("crop", "field__farm", "disease", "review__disease", "review__expert").order_by("created_at", "id")
        return Response({
            "field": {
                "id": field.id, "name": field.name, "farm_id": field.farm_id, "farm_name": field.farm.name,
                "crop": CropSerializer(field.crop).data, "planting_date": field.planting_date,
            },
            "scans": ScanSerializer(scans[:500], many=True, context={"request": request}).data,
        })


class ScanListCreateView(generics.ListCreateAPIView):
    permission_classes = USER_ONLY
    serializer_class = ScanSerializer
    pagination_class = ScanPages
    parser_classes = [MultiPartParser, FormParser]
    throttle_classes = [ScanUploadThrottle]

    def get_queryset(self):
        scans = Scan.objects.filter(owner=self.request.user).select_related("crop", "field__farm", "disease", "review__disease", "review__expert")
        return filter_scans(scans, self.request.query_params)

    def perform_create(self, serializer):
        scan = serializer.save(owner=self.request.user)
        analyse_safely(scan)  # Sprint 3: the result is ready in the reply (well under 5 seconds)


class ScanDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = USER_ONLY
    serializer_class = ScanUpdateSerializer
    parser_classes = [JSONParser]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return Scan.objects.filter(owner=self.request.user).select_related("crop", "field__farm", "review__disease", "review__expert")

    def perform_destroy(self, scan):
        scan.image.delete(save=False)
        scan.delete()
