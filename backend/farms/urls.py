from django.urls import path

from . import views

urlpatterns = [
    path("crops/", views.CropListView.as_view(), name="crop-list"),
    path("diseases/", views.DiseaseListView.as_view(), name="disease-list"),
    path("diseases/<int:pk>/", views.DiseaseDetailView.as_view(), name="disease-detail"),
    path("farms/", views.FarmListCreateView.as_view(), name="farm-list"),
    path("farms/<int:pk>/", views.FarmDetailView.as_view(), name="farm-detail"),
    path("farms/<int:farm_id>/fields/", views.FieldListCreateView.as_view(), name="field-list"),
    path("fields/", views.MyFieldsView.as_view(), name="my-fields"),
    path("fields/<int:pk>/", views.FieldDetailView.as_view(), name="field-detail"),
]
