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
    qrcode_types = {
        ("basic", "basic"),
        ("pay", "pay"),
        ("wifi", "wifi"),
        ("google", "google"),
    }

    qrcode_payment_provider = {
        ("paypal", "Paypal"),
        ("venmo", "Venmo"),
        ("cashapp", "Cash App"),
        ("kofi", "Ko-Fi"),
        ("buymeacoffee", "Buy me a coffee"),
    }

    font_choices = {
        ("YatraOne", "YatraOne"),
        ("Yomogi", "Yomogi"),
        ("ProtestRiot", "ProtestRiot"),
        ("RubikBeastly", "RubikBeastly"),
        ("SonsieOne", "SonsieOne"),
        ("MouseMemoirs", "MouseMemoirs"),
        ("NewRocker", "NewRocker"),
        ("KaushanScript", "KaushanScript"),
        ("Mansalva", "Mansalva"),
        ("ClickerScript", "ClickerScript"),
        ("BlackOpsOne", "BlackOpsOne"),
        ("CaveatBrush", "CaveatBrush"),
        ("BaiJamjuree", "BaiJamjuree"),
        ("Armata", "Armata"),
        ("XanhMono", "XanhMono"),
        ("BebasNeue", "BebasNeue"),
        ("Merriweather", "Merriweather"),
        ("Montserrat", "Montserrat"),
        ("OpenSans", "OpenSans"),
        ("PlayfairDisplay", "PlayfairDisplay"),
        ("Raleway", "Raleway"),
        ("Roboto", "Roboto"),
    }

    justify_options = {
        ('center', 'center'),
        ('left', 'left'),
        ('right', 'right'),
    }

    align_options = {
        ('center', 'center'),
        ('top', 'top'),
        ('bottom', 'bottom'),
    }

    name = models.CharField(max_length=100)
    description = models.TextField()
    texture = models.CharField(max_length=1000, default='-')
    thumbnail = models.CharField(max_length=1000, default='https://fifdee-static.s3.us-east-1.amazonaws.com/placeholder_thumbnail.jpg')
    text1 = models.CharField(max_length=100)
    text1_font = models.CharField(max_length=100, choices=sorted(font_choices), default='Montserrat')
    text1_label = models.CharField(max_length=100)
    text1_v_w = models.IntegerField(blank=True, null=True)
    text1_v_h = models.IntegerField(blank=True, null=True)
    text1_v_x = models.IntegerField(blank=True, null=True)
    text1_v_y = models.IntegerField(blank=True, null=True)
    text1_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    text1_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    text2 = models.CharField(max_length=100, blank=True, null=True)
    text2_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text2_label = models.CharField(max_length=100, blank=True, null=True)
    text2_v_w = models.IntegerField(blank=True, null=True)
    text2_v_h = models.IntegerField(blank=True, null=True)
    text2_v_x = models.IntegerField(blank=True, null=True)
    text2_v_y = models.IntegerField(blank=True, null=True)
    text2_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    text2_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    text3 = models.CharField(max_length=100, blank=True, null=True)
    text3_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text3_label = models.CharField(max_length=100, blank=True, null=True)
    text3_v_w = models.IntegerField(blank=True, null=True)
    text3_v_h = models.IntegerField(blank=True, null=True)
    text3_v_x = models.IntegerField(blank=True, null=True)
    text3_v_y = models.IntegerField(blank=True, null=True)
    text3_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    text3_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    text4 = models.CharField(max_length=100, blank=True, null=True)
    text4_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text4_label = models.CharField(max_length=100, blank=True, null=True)
    text4_v_w = models.IntegerField(blank=True, null=True)
    text4_v_h = models.IntegerField(blank=True, null=True)
    text4_v_x = models.IntegerField(blank=True, null=True)
    text4_v_y = models.IntegerField(blank=True, null=True)
    text4_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    text4_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    text5 = models.CharField(max_length=100, blank=True, null=True)
    text5_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text5_label = models.CharField(max_length=100, blank=True, null=True)
    text5_v_w = models.IntegerField(blank=True, null=True)
    text5_v_h = models.IntegerField(blank=True, null=True)
    text5_v_x = models.IntegerField(blank=True, null=True)
    text5_v_y = models.IntegerField(blank=True, null=True)
    text5_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    text5_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    qrcode1 = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_payment_provider = models.CharField(max_length=100, default='venmo', choices=qrcode_payment_provider)
    qrcode1_extra_1 = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_extra_1_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_extra_2 = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_extra_2_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_extra_3 = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_extra_3_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode1_image = models.CharField(max_length=1000, blank=True, null=True)
    qrcode1_image_change_color = models.BooleanField(default=False)
    qrcode1_v_type = models.CharField(max_length=100, default='basic', choices=qrcode_types)
    qrcode1_v_w = models.IntegerField(blank=True, null=True)
    qrcode1_v_h = models.IntegerField(blank=True, null=True)
    qrcode1_v_x = models.IntegerField(blank=True, null=True)
    qrcode1_v_y = models.IntegerField(blank=True, null=True)
    qrcode1_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    qrcode1_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    qrcode2 = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_payment_provider = models.CharField(max_length=100, default='venmo', choices=qrcode_payment_provider)
    qrcode2_extra_1 = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_extra_1_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_extra_2 = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_extra_2_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_extra_3 = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_extra_3_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode2_image = models.CharField(max_length=1000, blank=True, null=True)
    qrcode2_image_change_color = models.BooleanField(default=False)
    qrcode2_v_type = models.CharField(max_length=100, default='basic', choices=qrcode_types)
    qrcode2_v_w = models.IntegerField(blank=True, null=True)
    qrcode2_v_h = models.IntegerField(blank=True, null=True)
    qrcode2_v_x = models.IntegerField(blank=True, null=True)
    qrcode2_v_y = models.IntegerField(blank=True, null=True)
    qrcode2_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    qrcode2_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    qrcode3 = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_payment_provider = models.CharField(max_length=100, default='venmo', choices=qrcode_payment_provider)
    qrcode3_extra_1 = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_extra_1_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_extra_2 = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_extra_2_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_extra_3 = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_extra_3_label = models.CharField(max_length=100, blank=True, null=True)
    qrcode3_image = models.CharField(max_length=1000, blank=True, null=True)
    qrcode3_image_change_color = models.BooleanField(default=False)
    qrcode3_v_type = models.CharField(max_length=100, default='basic', choices=qrcode_types)
    qrcode3_v_w = models.IntegerField(blank=True, null=True)
    qrcode3_v_h = models.IntegerField(blank=True, null=True)
    qrcode3_v_x = models.IntegerField(blank=True, null=True)
    qrcode3_v_y = models.IntegerField(blank=True, null=True)
    qrcode3_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    qrcode3_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    logo1 = models.CharField(max_length=1000, blank=True, null=True)
    logo1_change_color = models.BooleanField(default=False)
    logo1_label = models.CharField(max_length=100, blank=True, null=True)
    logo1_v_w = models.IntegerField(blank=True, null=True)
    logo1_v_h = models.IntegerField(blank=True, null=True)
    logo1_v_x = models.IntegerField(blank=True, null=True)
    logo1_v_y = models.IntegerField(blank=True, null=True)
    logo1_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    logo1_v_align = models.CharField(max_length=100, default='center', choices=align_options)
    logo2 = models.CharField(max_length=1000, blank=True, null=True)
    logo2_change_color = models.BooleanField(default=False)
    logo2_label = models.CharField(max_length=100, blank=True, null=True)
    logo2_v_w = models.IntegerField(blank=True, null=True)
    logo2_v_h = models.IntegerField(blank=True, null=True)
    logo2_v_x = models.IntegerField(blank=True, null=True)
    logo2_v_y = models.IntegerField(blank=True, null=True)
    logo2_v_justify = models.CharField(max_length=100, default='center', choices=justify_options)
    logo2_v_align = models.CharField(max_length=100, default='center', choices=align_options)

    module_shape = models.CharField(max_length=20, default='square')
    finder_pattern_shape = models.CharField(max_length=20, default='square')

    obj_color = models.CharField(max_length=20, default='#000000')
    bg_color = models.CharField(max_length=20, default='#FFFFFF')

    created_at = models.DateTimeField(auto_now_add=True)
    etsy_link = models.URLField(blank=True, null=True)
    gumroad_link = models.URLField(blank=True, null=True)
    zazzle_ids = models.CharField(blank=True, null=True, max_length=1000)

    def __str__(self):
        return f"{self.name} {self.description}"


class Design(DesignTemplate):
    buyer_email = models.EmailField()

    def __str__(self):
        return f"{self.name} {self.buyer_email}"


class DesignCredits(models.Model):
    buyer_email = models.EmailField()
    design_template_name = models.CharField(max_length=100)
    unique_id = models.CharField(max_length=255, default=generate_short_unique)
    credits_amount = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.buyer_email} {self.design_template_name} {self.unique_id}"