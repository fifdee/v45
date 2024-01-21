from django.core.exceptions import ValidationError
from rest_framework import serializers

from parent.models import CreditsPack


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
        elif credits_amount >= 5000:
            gratis_multiplication = 1.2
        elif credits_amount >= 10000:
            gratis_multiplication = 1.3

        if credits_amount is None:
            raise ValidationError("Credits amount is required.")
        else:
            credits_amount = int(credits_amount * gratis_multiplication)
            return CreditsPack.objects.create(credits_amount=credits_amount)
