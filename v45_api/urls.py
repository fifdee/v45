from django.urls import include, path
from rest_framework import routers

from v45_api.views import CreditsPackViewSet

router = routers.DefaultRouter()
router.register('credits-pack', CreditsPackViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
