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

    name = models.CharField(max_length=100)
    description = models.TextField()
    texture = models.CharField(max_length=1000, default='-')
    text1 = models.CharField(max_length=100)
    text1_font = models.CharField(max_length=100, choices=sorted(font_choices), default='Montserrat')
    text1_label = models.CharField(max_length=100)
    text1_v_w = models.IntegerField(blank=True, null=True)
    text1_v_h = models.IntegerField(blank=True, null=True)
    text1_v_x = models.IntegerField(blank=True, null=True)
    text1_v_y = models.IntegerField(blank=True, null=True)
    text2 = models.CharField(max_length=100, blank=True, null=True)
    text2_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text2_label = models.CharField(max_length=100, blank=True, null=True)
    text2_v_w = models.IntegerField(blank=True, null=True)
    text2_v_h = models.IntegerField(blank=True, null=True)
    text2_v_x = models.IntegerField(blank=True, null=True)
    text2_v_y = models.IntegerField(blank=True, null=True)
    text3 = models.CharField(max_length=100, blank=True, null=True)
    text3_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text3_label = models.CharField(max_length=100, blank=True, null=True)
    text3_v_w = models.IntegerField(blank=True, null=True)
    text3_v_h = models.IntegerField(blank=True, null=True)
    text3_v_x = models.IntegerField(blank=True, null=True)
    text3_v_y = models.IntegerField(blank=True, null=True)
    text4 = models.CharField(max_length=100, blank=True, null=True)
    text4_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text4_label = models.CharField(max_length=100, blank=True, null=True)
    text4_v_w = models.IntegerField(blank=True, null=True)
    text4_v_h = models.IntegerField(blank=True, null=True)
    text4_v_x = models.IntegerField(blank=True, null=True)
    text4_v_y = models.IntegerField(blank=True, null=True)
    text5 = models.CharField(max_length=100, blank=True, null=True)
    text5_font = models.CharField(max_length=100, choices=sorted(font_choices), blank=True, null=True)
    text5_label = models.CharField(max_length=100, blank=True, null=True)
    text5_v_w = models.IntegerField(blank=True, null=True)
    text5_v_h = models.IntegerField(blank=True, null=True)
    text5_v_x = models.IntegerField(blank=True, null=True)
    text5_v_y = models.IntegerField(blank=True, null=True)
    qr_code1 = models.CharField(max_length=100, blank=True, null=True)
    qr_code1_image = models.CharField(max_length=1000, blank=True, null=True)
    qr_code1_image_change_color = models.BooleanField(default=False)
    qr_code1_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code1_v_type = models.CharField(max_length=100, blank=True, null=True)
    qr_code1b = models.CharField(max_length=100, blank=True, null=True)
    qr_code1b_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code1c = models.CharField(max_length=100, blank=True, null=True)
    qr_code1c_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code1d = models.CharField(max_length=100, blank=True, null=True)
    qr_code1d_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code1_v_w = models.IntegerField(blank=True, null=True)
    qr_code1_v_h = models.IntegerField(blank=True, null=True)
    qr_code1_v_x = models.IntegerField(blank=True, null=True)
    qr_code1_v_y = models.IntegerField(blank=True, null=True)
    qr_code2 = models.CharField(max_length=100, blank=True, null=True)
    qr_code2_image = models.CharField(max_length=1000, blank=True, null=True)
    qr_code2_image_change_color = models.BooleanField(default=False)
    qr_code2_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code2_v_type = models.CharField(max_length=100, blank=True, null=True)
    qr_code2b = models.CharField(max_length=100, blank=True, null=True)
    qr_code2b_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code2c = models.CharField(max_length=100, blank=True, null=True)
    qr_code2c_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code2d = models.CharField(max_length=100, blank=True, null=True)
    qr_code2d_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code2_v_w = models.IntegerField(blank=True, null=True)
    qr_code2_v_h = models.IntegerField(blank=True, null=True)
    qr_code2_v_x = models.IntegerField(blank=True, null=True)
    qr_code2_v_y = models.IntegerField(blank=True, null=True)
    qr_code3 = models.CharField(max_length=100, blank=True, null=True)
    qr_code3_image = models.CharField(max_length=1000, blank=True, null=True)
    qr_code3_image_change_color = models.BooleanField(default=False)
    qr_code3_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code3_v_type = models.CharField(max_length=100, blank=True, null=True)
    qr_code3b = models.CharField(max_length=100, blank=True, null=True)
    qr_code3b_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code3c = models.CharField(max_length=100, blank=True, null=True)
    qr_code3c_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code3d = models.CharField(max_length=100, blank=True, null=True)
    qr_code3d_label = models.CharField(max_length=100, blank=True, null=True)
    qr_code3_v_w = models.IntegerField(blank=True, null=True)
    qr_code3_v_h = models.IntegerField(blank=True, null=True)
    qr_code3_v_x = models.IntegerField(blank=True, null=True)
    qr_code3_v_y = models.IntegerField(blank=True, null=True)
    logo1 = models.CharField(max_length=1000, blank=True, null=True)
    logo1_change_color = models.BooleanField(default=False)
    logo1_label = models.CharField(max_length=100, blank=True, null=True)
    logo1_v_w = models.IntegerField(blank=True, null=True)
    logo1_v_h = models.IntegerField(blank=True, null=True)
    logo1_v_x = models.IntegerField(blank=True, null=True)
    logo1_v_y = models.IntegerField(blank=True, null=True)
    logo2 = models.CharField(max_length=1000, blank=True, null=True)
    logo2_change_color = models.BooleanField(default=False)
    logo2_label = models.CharField(max_length=100, blank=True, null=True)
    logo2_v_w = models.IntegerField(blank=True, null=True)
    logo2_v_h = models.IntegerField(blank=True, null=True)
    logo2_v_x = models.IntegerField(blank=True, null=True)
    logo2_v_y = models.IntegerField(blank=True, null=True)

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