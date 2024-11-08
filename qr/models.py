import time
import uuid

from django.db import models

def generate_short_unique():
    while True:
        print('generating short unique loop')
        short_unique = str(uuid.uuid4()).replace('-', '')[:8]
        if not DesignCredits.objects.filter(unique_id=short_unique).exists():
            return short_unique
        time.sleep(1)



class DesignTemplate(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    text1 = models.CharField(max_length=100)
    text1_label = models.CharField(max_length=100)
    text1_v_w = models.IntegerField(blank=True, null=True)
    text1_v_h = models.IntegerField(blank=True, null=True)
    text1_v_x = models.IntegerField(blank=True, null=True)
    text1_v_y = models.IntegerField(blank=True, null=True)
    text2 = models.CharField(max_length=100, blank=True, null=True)
    text2_label = models.CharField(max_length=100, blank=True, null=True)
    text2_v_w = models.IntegerField(blank=True, null=True)
    text2_v_h = models.IntegerField(blank=True, null=True)
    text2_v_x = models.IntegerField(blank=True, null=True)
    text2_v_y = models.IntegerField(blank=True, null=True)
    text3 = models.CharField(max_length=100, blank=True, null=True)
    text3_label = models.CharField(max_length=100, blank=True, null=True)
    text3_v_w = models.IntegerField(blank=True, null=True)
    text3_v_h = models.IntegerField(blank=True, null=True)
    text3_v_x = models.IntegerField(blank=True, null=True)
    text3_v_y = models.IntegerField(blank=True, null=True)
    text4 = models.CharField(max_length=100, blank=True, null=True)
    text4_label = models.CharField(max_length=100, blank=True, null=True)
    text4_v_w = models.IntegerField(blank=True, null=True)
    text4_v_h = models.IntegerField(blank=True, null=True)
    text4_v_x = models.IntegerField(blank=True, null=True)
    text4_v_y = models.IntegerField(blank=True, null=True)
    text5 = models.CharField(max_length=100, blank=True, null=True)
    text5_label = models.CharField(max_length=100, blank=True, null=True)
    text5_v_w = models.IntegerField(blank=True, null=True)
    text5_v_h = models.IntegerField(blank=True, null=True)
    text5_v_x = models.IntegerField(blank=True, null=True)
    text5_v_y = models.IntegerField(blank=True, null=True)
    qr_code1 = models.CharField(max_length=100, blank=True, null=True)
    qr_code1_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code1_v_w = models.IntegerField(blank=True, null=True)
    qr_code1_v_h = models.IntegerField(blank=True, null=True)
    qr_code1_v_x = models.IntegerField(blank=True, null=True)
    qr_code1_v_y = models.IntegerField(blank=True, null=True)
    qr_code2 = models.CharField(max_length=100, blank=True, null=True)
    qr_code2_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code2_v_w = models.IntegerField(blank=True, null=True)
    qr_code2_v_h = models.IntegerField(blank=True, null=True)
    qr_code2_v_x = models.IntegerField(blank=True, null=True)
    qr_code2_v_y = models.IntegerField(blank=True, null=True)
    logo1 = models.CharField(max_length=100, blank=True, null=True)
    logo1_label = models.CharField(max_length=100, blank=True, null=True)
    logo1_v_w = models.IntegerField(blank=True, null=True)
    logo1_v_h = models.IntegerField(blank=True, null=True)
    logo1_v_x = models.IntegerField(blank=True, null=True)
    logo1_v_y = models.IntegerField(blank=True, null=True)
    logo2 = models.CharField(max_length=100, blank=True, null=True)
    logo2_label = models.CharField(max_length=100, blank=True, null=True)
    logo2_v_w = models.IntegerField(blank=True, null=True)
    logo2_v_h = models.IntegerField(blank=True, null=True)
    logo2_v_x = models.IntegerField(blank=True, null=True)
    logo2_v_y = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} {self.description}"


class Design(DesignTemplate):
    buyer_email = models.EmailField()

    def __str__(self):
        return f"{self.name} {self.buyer_email}"


class DesignCredits(models.Model):
    buyer_email = models.EmailField()
    design_template = models.ForeignKey(DesignTemplate, on_delete=models.CASCADE)
    unique_id = models.CharField(max_length=255, default=generate_short_unique)
    credits_amount = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.buyer_email} {self.design_template} {self.unique_id}"