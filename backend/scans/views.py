"""
Scan API (DD-01, DD-02, DD-03, FM-03).

GET, POST           /api/scans/        my scans (newest first, 12 per page) / send a photo
                                       filters: ?field=<id> or ?field=none
GET, PATCH, DELETE  /api/scans/<id>/   one scan / change its crop or field / delete it

A photo is sent as a form upload (multipart) with "image", "source"
("upload" or "camera"), and optional "crop" and "field".
Only normal users can send scans. Each user only sees their own.
"""

from rest_framework import generics
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle

from accounts.permissions import PasswordChangeNotRequired
from farms.permissions import IsUserRole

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


class ScanListCreateView(generics.ListCreateAPIView):
    permission_classes = USER_ONLY
    serializer_class = ScanSerializer
    pagination_class = ScanPages
    parser_classes = [MultiPartParser, FormParser]
    throttle_classes = [ScanUploadThrottle]

    def get_queryset(self):
        scans = Scan.objects.filter(owner=self.request.user).select_related("crop", "field__farm")
        field = self.request.query_params.get("field")
        if field == "none":
            scans = scans.filter(field__isnull=True)
        elif field and field.isdigit():
            scans = scans.filter(field_id=int(field))
        return scans

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ScanDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = USER_ONLY
    serializer_class = ScanUpdateSerializer
    parser_classes = [JSONParser]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return Scan.objects.filter(owner=self.request.user).select_related("crop", "field__farm")

    def perform_destroy(self, scan):
        scan.image.delete(save=False)
        scan.delete()
