"""
Farm and field API (FM-01, FM-02).

GET           /api/crops/                   supported crops (any signed-in account)
GET, POST     /api/farms/                   my farms / add a farm
GET, PATCH,   /api/farms/<id>/              one farm with its fields / edit / delete
  DELETE
GET, POST     /api/farms/<id>/fields/       fields of a farm / add a field
GET           /api/fields/                  all my fields, with their farm (for the scan form)
GET, PATCH,   /api/fields/<id>/             one field / edit / delete
  DELETE

A user only ever sees their own farms. Someone else's farm answers 404,
so nobody can find out which farm numbers exist.
"""

from django.shortcuts import get_object_or_404
from rest_framework import generics

from accounts.permissions import PasswordChangeNotRequired
from rest_framework.permissions import IsAuthenticated

from .models import Crop, Farm, Field
from .permissions import IsUserRole
from .serializers import CropSerializer, FarmDetailSerializer, FarmSerializer, FieldSerializer


USER_ONLY = [IsAuthenticated, PasswordChangeNotRequired, IsUserRole]


class CropListView(generics.ListAPIView):
    serializer_class = CropSerializer
    pagination_class = None
    queryset = Crop.objects.filter(is_active=True)


class FarmListCreateView(generics.ListCreateAPIView):
    permission_classes = USER_ONLY
    serializer_class = FarmSerializer
    pagination_class = None

    def get_queryset(self):
        return Farm.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class FarmDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = USER_ONLY
    serializer_class = FarmDetailSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return Farm.objects.filter(owner=self.request.user).prefetch_related("fields__crop")


class FieldListCreateView(generics.ListCreateAPIView):
    permission_classes = USER_ONLY
    serializer_class = FieldSerializer
    pagination_class = None

    def get_farm(self):
        return get_object_or_404(Farm, pk=self.kwargs["farm_id"], owner=self.request.user)

    def get_queryset(self):
        return self.get_farm().fields.select_related("crop")

    def perform_create(self, serializer):
        serializer.save(farm=self.get_farm())


class MyFieldsView(generics.ListAPIView):
    permission_classes = USER_ONLY
    serializer_class = FieldSerializer
    pagination_class = None

    def get_queryset(self):
        return Field.objects.filter(farm__owner=self.request.user).select_related("crop", "farm").order_by("farm__name", "name")


class FieldDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = USER_ONLY
    serializer_class = FieldSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return Field.objects.filter(farm__owner=self.request.user).select_related("crop")
