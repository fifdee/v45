import time
from datetime import timedelta

from asgiref.sync import async_to_sync
from django.core.mail import send_mail
from django.db.models import Sum
from django.utils.timezone import now
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework_api_key.permissions import HasAPIKey
from rest_framework import authentication, status, serializers
from rest_framework.views import APIView

from mailing_admin.models import EmailMailing
from etsy_uploader.views import proceed_with_queue, is_listing_active
from parent.models import CreditsPack, UserProfile, UploadedImage, User, RunpodResult
from etsy_uploader.models import PaidStorageFile, EtsyToken, BulkUploadQueueElement
from pinterest.models import PinterestQueueElement, PinterestToken
from pinterest.views import create_pin
from qr.models import DesignCredits
from .serializers import CreditsPackSerializer, PaidStorageFileSerializer, UploadedImageSerializer, \
    DesignCreditsSerializer
from .utils import count_size_in_queue_paid_storage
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
    permission_classes = [HasAPIKey | IsAdminUser]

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


class DesignCreditsViewSet(ModelViewSet):
    queryset = DesignCredits.objects.all()
    serializer_class = DesignCreditsSerializer
    permission_classes = [HasAPIKey | IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            headers = self.get_success_headers(serializer.data)
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED,
                headers=headers
            )
        except serializers.ValidationError as e:
            return Response(
                {'error': str(e.detail)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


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


class QueueCheck(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:
            t1 = time.time()
            # get all users who have at least one BulkUploadQueueElement object associated with them
            users_with_queue = BulkUploadQueueElement.objects.values('user').distinct()
            for user in users_with_queue:
                user = User.objects.get(id=int(user['user']))
                request.user = user
                async_to_sync(proceed_with_queue)(request)

            print('total time - queue check: ', time.time() - t1)
            return Response(data={"result": f"queue checked"}, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"Error checking queue: {e}")
            return Response(data={"error": f"Error checking queue: {e}"}, status=status.HTTP_200_OK)


class AddPinQueueElement(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            print(f'received data for social media post: {data}')

            user = User.objects.get(id=int(data['user_id']))
            user_profile = UserProfile.objects.get(user=user)

            description = data['short_description'] + '\n\n ' + data[
                'hashtags']
            description = description[:800]

            PinterestQueueElement.objects.create(
                user=user,
                shop_id=data['shop_id'],
                listing_link=data['listing_link'],
                listing_id=data['listing_id'],
                title=data['short_title'][:100],
                description=description,
                board_id=PinterestToken.objects.get(user_profile=user_profile).chosen_board['id'],
                preview_image=data['preview_image'],  # url
            )

            return Response(data={"result": f"saved social media post data"}, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"Error saving social media post data: {e}")
            return Response(data={"error": f"Error saving social media post data {e}"}, status=status.HTTP_200_OK)


class PublishPinsFromQueue(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:
            queue_elements_to_delete = []

            queue_elements = PinterestQueueElement.objects.all()
            for queue_element in queue_elements:
                try:
                    if queue_element.added_time < now() - timedelta(days=10):
                        print(f'queue element too old: {queue_element.added_time}, deleting pin queue element')
                        queue_elements_to_delete.append(queue_element)
                        continue

                    listing_live = False

                    try:
                        is_active = async_to_sync(is_listing_active)(queue_element.listing_id, queue_element.user,
                                                                     queue_element.shop_id)
                        if is_active:
                            listing_live = True

                    except Exception as e:
                        # print(f'error checking listing: {e} (probably listing is not available anymore), deleting pin queue element')
                        queue_elements_to_delete.append(queue_element)
                        continue

                    if listing_live:
                        # publish pin to Pinterest
                        res = async_to_sync(create_pin)(queue_element)
                        if not res.get('id', None):
                            print(f'error publishing pin: {res}')
                        else:
                            print(f'published pin: {queue_element.listing_link}')

                        queue_element.delete()
                except Exception as e:
                    print(f'error with Pinterest queue_element, {queue_element.title}')
                    continue

            for queue_element in queue_elements_to_delete:
                queue_element.delete()

            return Response(data={"result": f"checked pins queue"}, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"Error checking pins queue: {e}")
            return Response(data={"error": f"Error checking pins queue {e}"}, status=status.HTTP_200_OK)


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

        # add users from BulkUploadQueueElement model
        users_with_queue = BulkUploadQueueElement.objects.values('user').distinct()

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
                user_id = user_profile.user.id
                print(
                    f'charged user {user_email}, ID: {user_id} for paid storage: {cost_per_day} credits; total credits: {user_profile.credits}')

                if user_profile.credits < 0:
                    try:
                        # if last email sent more than 47 hours ago
                        last_email = EmailMailing.objects.filter(user=user_profile.user,
                                                                 subject='v45.org warning: your credits balance is below 0!').order_by(
                            '-created_at').first()
                        if not last_email or now() - last_email.created_at > timedelta(hours=47):
                            # send warning email
                            warning_email = EmailMailing.objects.create(
                                user=user_profile.user,
                                subject='v45.org warning: your credits balance is below 0!',
                                message=f" You ran out of credits. \nPlease top up your v45.org account to avoid removal of files from paid storage. \nYour current balance: {user_profile.credits} credits. \nIf your balance goes below -500, all your files will be automatically removed from paid storage. \nThis message was sent by v45.org",
                                email_from='support@v45.org',
                                email_to=user_profile.user.email,
                            )

                            send_mail(subject=warning_email.subject, message=warning_email.message,
                                      from_email=warning_email.email_from,
                                      recipient_list=[warning_email.email_to])

                    except Exception as e:
                        print(f'error sending warning email: {e}')

        for user in users_with_queue:
            try:
                user_id = user['user']
                queue_size = count_size_in_queue_paid_storage(user_id)
                queue_cost_per_day = int(queue_size * 2 / 1000)

                if queue_cost_per_day > 0:
                    user_profile = UserProfile.objects.get(user=user_id)
                    user_profile.credits -= queue_cost_per_day
                    user_profile.save()
                    user_email = user_profile.user.email
                    print(
                        f'charged user {user_email} for paid storage (bulk upload queue elements): {queue_cost_per_day} credits; total credits: {user_profile.credits}')

            except Exception as e:
                print(f'error charging user for paid storage (bulk upload queue elements): {e}')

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


class AddRunpodResult(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            print(f'received data for runpod result: {data}')

            RunpodResult.objects.create(
                job_id=data['job_id'],
                response=data
            )

            # remove old runpod results
            RunpodResult.objects.filter(created_at__lt=now() - timedelta(days=1)).delete()

            return Response(data={"result": f"saved runpod result"}, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"Error saving runpod result: {e}")
            return Response(data={"error": f"Error saving runpod result {e}"}, status=status.HTTP_200_OK)


class GetRunpodResult(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:
            data = request.data

            runpod_result = RunpodResult.objects.get(job_id=data['job_id'])
            response = runpod_result.response

            return Response(data=response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(data={"error": f"Error getting runpod result {e}"}, status=status.HTTP_200_OK)


class GiveBackCredits(APIView):
    permission_classes = [HasAPIKey]

    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            print(f'received data to give back credits: {data}')

            user = User.objects.get(id=int(data['user_id']))
            user_profile = UserProfile.objects.get(user=user)

            user_profile.credits += int(data['app_cost'])
            user_profile.save()

            return Response(data={"result": f"returned {int(data['app_cost'])} credits to {user.email}"}, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"Error give back credits: {e}")
            return Response(data={"error": f"Error give back credits {e}"}, status=status.HTTP_200_OK)