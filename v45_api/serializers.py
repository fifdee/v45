from django.core.exceptions import ValidationError
from rest_framework import serializers

from etsy_uploader.models import PaidStorageFile
from parent.models import CreditsPack, User


class CreditsPackSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditsPack
        fields = ['credits_amount', 'unique_id']

    def create(self, validated_data):
        credits_amount = validated_data.get("credits_amount", None)

        # include gratis credits
        gratis_multiplication = 1
        if credits_amount >= 2000:
            gratis_multiplication = 1.1
        if credits_amount >= 5000:
            gratis_multiplication = 1.2
        if credits_amount >= 10000:
            gratis_multiplication = 1.3

        if credits_amount is None:
            raise ValidationError("Credits amount is required.")
        else:
            credits_amount = int(credits_amount * gratis_multiplication)
            return CreditsPack.objects.create(credits_amount=credits_amount)


class PaidStorageFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaidStorageFile
        fields = ['user', 'filename', 'size_in_mega_bytes', 'archive_password', 'listing_url']

    def create(self, validated_data):
        user_id = validated_data.get("user_id", None)
        filename = validated_data.get("filename", None)
        size_in_mega_bytes = validated_data.get("size_in_mega_bytes", None)
        archive_password = validated_data.get("archive_password", None)
        listing_url = validated_data.get("listing_url", None)

        if filename is None:
            raise ValidationError("File is required.")
        if user_id is None:
            raise ValidationError("User id is required.")
        if size_in_mega_bytes is None:
            raise ValidationError("Size in mega bytes is required.")
        if listing_url is None:
            raise ValidationError("Listing URL is required.")
        return PaidStorageFile.objects.create(user=User.objects.get(id=int(user_id)), filename=filename,
                                              size_in_mega_bytes=size_in_mega_bytes, archive_password=archive_password,
                                              listing_url=listing_url)
