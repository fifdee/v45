from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework_api_key.permissions import HasAPIKey
from rest_framework import authentication, status

from parent.models import CreditsPack
from etsy_uploader.models import PaidStorageFile
from .serializers import CreditsPackSerializer, PaidStorageFileSerializer


class CreditsPackViewSet(ModelViewSet):
    queryset = CreditsPack.objects.all()
    serializer_class = CreditsPackSerializer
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


class PaidStorageFileViewSet(ModelViewSet):
    queryset = PaidStorageFile.objects.all()
    serializer_class = PaidStorageFileSerializer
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