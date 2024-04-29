from django.urls import include, path
from rest_framework import routers

from v45_api.views import CreditsPackViewSet, PaidStorageFileViewSet

router = routers.DefaultRouter()
router.register('credits-pack', CreditsPackViewSet)
router.register('paid-storage-file', PaidStorageFileViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
