import time

from asgiref.sync import async_to_sync
from django.db.models import Sum
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework_api_key.permissions import HasAPIKey
from rest_framework import authentication, status
from rest_framework.views import APIView

from etsy_uploader.views import proceed_with_queue
from parent.models import CreditsPack, UserProfile, UploadedImage
from etsy_uploader.models import PaidStorageFile, EtsyToken, BulkUploadQueueElement
from .serializers import CreditsPackSerializer, PaidStorageFileSerializer, UploadedImageSerializer
from .verify_email import _verify_email


class UploadedImageViewSet(ModelViewSet):
    queryset = UploadedImage.objects.all()
    serializer_class = UploadedImageSerializer
    permission_classes = [HasAPIKey | IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            self.perform_create(serializer)
        except Exception as e:
            return Response({'error': e}, status=status.HTTP_200_OK)
        headers = self.get_success_headers(serializer.data)

        return Response(serializer.data, status=status.HTTP_201_CREATED,
                        headers=headers)


class CreditsPackViewSet(ModelViewSet):
    queryset = CreditsPack.objects.all()
    serializer_class = CreditsPackSerializer
    permission_classes = [HasAPIKey]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            self.perform_create(serializer)
        except Exception as e:
            return Response({'error': e}, status=status.HTTP_200_OK)
        headers = self.get_success_headers(serializer.data)

        return Response(serializer.data, status=status.HTTP_201_CREATED,
                        headers=headers)


class RemoveQueueElement(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:
            # get queue element id from request
            queue_element_id = int(request.data.get('queue_element_id', None))
            print(f'received queue element id: {queue_element_id}')

            if queue_element_id:
                # remove queue element from BulkUploadQueueElement model
                queue_element = BulkUploadQueueElement.objects.filter(id=queue_element_id).first()
                user = queue_element.user
                queue_element.delete()
                print(f'removed queue element with id: {queue_element_id}')

                request.user = user
                async_to_sync(proceed_with_queue)(request)
                print('proceeded with queue')

            return Response(data={"result": f"queue element id: {queue_element_id}"}, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"Error removing queue element: {e}")
            return Response(data={"error": f"Error removing queue element: {e}"}, status=status.HTTP_200_OK)


class AddPinQueueElement(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:

            data = request.data.get('queue_element_id', None)
            print(f'received data for social media post: {data}')

            ...

            return Response(data={"result": f"saved social media post data"}, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"Error saving social media post data: {e}")
            return Response(data={"error": f"Error saving social media post data {e}"}, status=status.HTTP_200_OK)


class PaidStorageFileViewSet(ModelViewSet):
    queryset = PaidStorageFile.objects.all()
    serializer_class = PaidStorageFileSerializer
    permission_classes = [HasAPIKey]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            self.perform_create(serializer)
        except Exception as e:
            return Response({'error': e}, status=status.HTTP_200_OK)
        headers = self.get_success_headers(serializer.data)

        return Response(serializer.data, status=status.HTTP_201_CREATED,
                        headers=headers)


class ChargeForPaidStorage(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        t1 = time.time()

        my_result = 'ok'

        # filter all users who have at least one paid storage file associated with them
        users_with_paid_storage = PaidStorageFile.objects.values('user').distinct()
        for user in users_with_paid_storage:
            # get all paid storage files for this user
            paid_storage_files = PaidStorageFile.objects.filter(user=user['user'])
            # calculate total size of all paid storage files
            total_size = paid_storage_files.aggregate(size_in_mega_bytes=Sum('size_in_mega_bytes'))
            # calculate total cost for this user
            cost_per_day = int(total_size['size_in_mega_bytes'] * 2 / 1000)

            # charge user for paid storage
            if cost_per_day > 0:
                user_profile = UserProfile.objects.get(user=user['user'])
                user_profile.credits -= cost_per_day
                user_profile.save()
                user_email = user_profile.user.email
                print(
                    f'charged user {user_email} for paid storage: {cost_per_day} credits; total credits: {user_profile.credits}')

        print('total time - charge for paid storage: ', time.time() - t1)

        return Response(data={"result": my_result}, status=status.HTTP_200_OK)


class GetShopIds(APIView):
    permission_classes = [HasAPIKey]

    def get(self, request, *args, **kwargs):
        # get all shop ids from EtsyToken model
        shop_ids = EtsyToken.objects.all().values_list('shop_id', flat=True)
        return Response(data={"shop_ids": shop_ids}, status=status.HTTP_200_OK)


class VerifyEmails(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        # get emails from request
        emails = request.data.get('emails', [])
        print('emails to verify:', emails)

        verified_emails = []
        for email in emails:
            if email:
                verified_emails.append(async_to_sync(_verify_email)(email))
            else:
                verified_emails.append(None)

        for i in range(len(emails)):
            if not verified_emails[i]:
                emails[i] = None

        print('emails verified')

        return Response(data={"emails": emails}, status=status.HTTP_200_OK)
