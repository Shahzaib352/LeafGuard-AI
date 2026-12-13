from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    """Simple check that the backend is running. Used by the frontend setup page."""
    return Response({
        "status": "ok",
        "service": "LeafGuard AI backend",
        "time": timezone.now().isoformat(),
    })
