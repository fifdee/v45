from django.urls import include, path
from rest_framework import routers

from v45_api.views import CreditsPackViewSet, PaidStorageFileViewSet, ChargeForPaidStorage, GetShopIds, VerifyEmails, \
    UploadedImageViewSet, RemoveQueueElement, AddPinQueueElement, PublishPinsFromQueue, QueueCheck, AddRunpodResult, \
    GetRunpodResult, GiveBackCredits, DesignCreditsViewSet

router = routers.DefaultRouter()
router.register('credits-pack', CreditsPackViewSet)
router.register('design-credits', DesignCreditsViewSet)
router.register('paid-storage-file', PaidStorageFileViewSet)
router.register('uploaded-image', UploadedImageViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('charge-for-paid-storage/', ChargeForPaidStorage.as_view()),
    path('get-shop-ids/', GetShopIds.as_view()),
    path('verify-emails/', VerifyEmails.as_view()),
    path('remove-queue-element/', RemoveQueueElement.as_view()),
    path('add-pin-queue-element/', AddPinQueueElement.as_view()),
    path('publish-pins-from-queue/', PublishPinsFromQueue.as_view()),
    path('queue-check/', QueueCheck.as_view()),
    path('add-runpod-result/', AddRunpodResult.as_view()),
    path('get-runpod-result/', GetRunpodResult.as_view()),
    path('give-back-credits/', GiveBackCredits.as_view()),
]
