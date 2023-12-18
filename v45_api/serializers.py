from django.core.exceptions import ValidationError
from rest_framework import serializers

from parent.models import CreditsPack


class CreditsPackSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditsPack
        fields = ['credits_amount', 'unique_id']

    def create(self, validated_data):
        credits_amount = validated_data.get("credits_amount", None)

        if credits_amount is None:
            raise ValidationError("Credits amount is required.")
        else:
            return CreditsPack.objects.create(credits_amount=credits_amount)
