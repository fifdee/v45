from django.core.exceptions import ValidationError
from rest_framework import serializers

from etsy_uploader.models import PaidStorageFile
from parent.models import CreditsPack, User, UploadedImage
from qr.models import DesignCredits, DesignTemplate


class UploadedImageSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    image_filename = serializers.CharField(max_length=255)
    thumbnail_filename = serializers.CharField(max_length=255)
    app_name = serializers.CharField(max_length=255)
    type = serializers.CharField(max_length=255)

    def create(self, validated_data):
        user_id = validated_data.get("user_id", None)
        image_filename = validated_data.get("image_filename", None)
        thumbnail_filename = validated_data.get("thumbnail_filename", None)
        app_name = validated_data.get("app_name", None)
        type = validated_data.get("type", None)

        print("user_id", user_id, "image_filename", image_filename, "thumbnail_filename", thumbnail_filename,
              "app_name", app_name, "type", type)
        return UploadedImage.objects.create(user=User.objects.get(id=int(user_id)), image_filename=image_filename,
                                            thumbnail_filename=thumbnail_filename, app_name=app_name, type=type)

    def update(self, instance, validated_data):
        pass


class CreditsPackSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditsPack
        fields = ['credits_amount', 'unique_id', 'buyer_email']

    def create(self, validated_data):
        credits_amount = validated_data.get("credits_amount", None)
        buyer_email = validated_data.get("buyer_email", None)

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
            return CreditsPack.objects.create(credits_amount=credits_amount, buyer_email=buyer_email)


class DesignCreditsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DesignCredits
        fields = ['buyer_email', 'design_template_name', 'credits_amount', 'unique_id']

    def create(self, validated_data):
        credits_amount = validated_data.get("credits_amount", None)
        buyer_email = validated_data.get("buyer_email", None)
        design_template_name = str(validated_data.get("design_template_name", None))

        print('DesignCreditsSerializer:')
        print('credits_amount', credits_amount)
        print('buyer_email', buyer_email)
        print('design_template_name', design_template_name)

        try:
            design_template = DesignTemplate.objects.get(name=design_template_name)
        except DesignTemplate.DoesNotExist:
            raise serializers.ValidationError({
                "design_template": f"Design template '{design_template_name}' does not exist."
            })

        if not design_template:
            raise serializers.ValidationError({
                "design_template": "Design template is required."
            })

        return DesignCredits.objects.create(
            credits_amount=int(credits_amount),
            buyer_email=buyer_email,
            design_template_name=design_template_name
        )


class PaidStorageFileSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    filename = serializers.CharField(max_length=255)
    size_in_mega_bytes = serializers.IntegerField()
    archive_password = serializers.CharField(max_length=255, required=False)
    listing_url = serializers.URLField(max_length=255)

    def create(self, validated_data):
        user_id = validated_data.get("user_id", None)
        filename = validated_data.get("filename", None)
        size_in_mega_bytes = validated_data.get("size_in_mega_bytes", None)
        archive_password = validated_data.get("archive_password", None)
        listing_url = validated_data.get("listing_url", None)
        return PaidStorageFile.objects.create(user=User.objects.get(id=int(user_id)), filename=filename,
                                              size_in_mega_bytes=size_in_mega_bytes, archive_password=archive_password,
                                              listing_url=listing_url)

    def update(self, instance, validated_data):
        user_id = validated_data.get("user_id", None)
        user = User.objects.get(id=int(user_id))

        instance.user = user if user else instance.user
        instance.filename = validated_data.get('filename', instance.filename)
        instance.size_in_mega_bytes = validated_data.get('size_in_mega_bytes', instance.size_in_mega_bytes)
        instance.archive_password = validated_data.get('archive_password', instance.archive_password)
        instance.listing_url = validated_data.get('listing_url', instance.listing_url)
        instance.save()

        return instance
