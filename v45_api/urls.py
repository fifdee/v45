from django.urls import include, path
from rest_framework import routers

from v45_api.views import V45ApiViewSet

router = routers.DefaultRouter()
router.register('v45', V45ApiViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
