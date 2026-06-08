import datetime
import uuid

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, MinLengthValidator, MaxLengthValidator
from django.db import models

from parent.models import UserProfile, User
from parent.utility_functions import delete_from_aws, delete_queue_element_from_aws_paid_storage


def validate_not_empty(value):
    print('value', value)
    if value == '':
        raise ValidationError('This field cannot be empty')


class EtsyUploaderNotice(models.Model):
    types = [
        ('error', 'error'),
        ('info', 'info'),
    ]

    content = models.TextField(default='')
    type = models.CharField(default='info', choices=types, max_length=50)

    def __str__(self):
        return f'{self.type}: {self.content}'


class BulkUploadError(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    error = models.TextField()
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.email} - {self.error} - {self.added_at}'


class BulkUploadStatus(models.Model):
    frequency = [
        ('asap', 'As fast as possible'),
        ('every_5_minutes', '1 listing every 5 minutes'),
        ('every_10_minutes', '1 listing every 10 minutes'),
        ('every_15_minutes', '1 listing every 15 minutes'),
        ('every_30_minutes', '1 listing every 30 minutes'),
        ('every_1_hour', '1 listing every 1 hour'),
        ('every_2_hours', '1 listing every 2 hours'),
        ('every_3_hours', '1 listing every 3 hours'),
        ('every_4_hours', '1 listing every 4 hours'),
        ('every_6_hours', '1 listing every 6 hours'),
        ('every_8_hours', '1 listing every 8 hours'),
        ('every_12_hours', '1 listing every 12 hours'),
        ('every_24_hours', '1 listing every 24 hours'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=255, default='ok')
    message = models.TextField(default='')
    upload_frequency = models.CharField(max_length=255, default='asap', choices=frequency)
    last_listing_created_at = models.JSONField(default=dict)
    add_immediately = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user.email} - {self.status} - {self.message}'


class BulkUploadQueueElement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    marketplace = models.CharField(max_length=255, default='etsy')
    designs_urls = models.JSONField()
    preset_name = models.CharField(max_length=255)
    shop_name = models.CharField(max_length=255)
    added_at = models.DateTimeField(auto_now_add=True)
    processing_started_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=255, default='waiting')

    def __str__(self):
        return f'{self.user.email} - {self.status} - {self.preset_name} - {self.shop_name} - {self.added_at} - {self.marketplace}'

    def delete(self, using=None, keep_parents=False):
        delete_queue_element_from_aws_paid_storage(self)
        super().delete(using=using, keep_parents=keep_parents)


class EtsyUploaderOptions(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    images_from_server_chosen_option = models.CharField(max_length=100, default='Image Upscale')
    paid_storage = models.BooleanField(default=False)


class PaidStorageFile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    filename = models.CharField(max_length=255, null=True, blank=True)
    size_in_mega_bytes = models.IntegerField(default=0)
    archive_password = models.CharField(max_length=255, null=True, blank=True)
    listing_url = models.URLField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.email} - {self.listing_url} - {self.filename} - {self.archive_password}'

    def delete(self, using=None, keep_parents=False):
        from parent.utility_functions import delete_from_aws_paid_storage
        delete_from_aws_paid_storage(self)
        super().delete(using=using, keep_parents=keep_parents)


class EtsyConnectedShop(models.Model):
    shop_id = models.CharField(max_length=255, unique=True)
    date_connected = models.DateTimeField(auto_now_add=True)


class EtsyToken(models.Model):
    listing_type_choices = [
        ('digital', 'Digital download - PNG/JPG files'),
        ('physical', 'Physical product - t-shirt, hoodie, etc.'),
    ]

    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='etsytoken')
    chosen_in_user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE,
                                                  related_name='chosen_etsytoken',
                                                  null=True, blank=True)
    access_token = models.CharField(max_length=255, default='')
    token_type = models.CharField(max_length=50, default='Bearer')
    expires_in = models.IntegerField(
        default=1800)  # 30 minutes - give 30 minutes threshold for tag preparation and listing creation
    refresh_token = models.CharField(max_length=255, default='')
    token_age = models.DateTimeField(auto_now_add=True)
    state = models.CharField(max_length=255, blank=True, null=True)
    code_verifier = models.CharField(max_length=255, blank=True, null=True)
    code_challenge = models.CharField(max_length=255, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    shop_id = models.CharField(max_length=255, blank=True, null=True, default=uuid.uuid4)
    shop_name = models.CharField(max_length=255, blank=True, null=True, default='waiting for connection')
    listing_type = models.CharField(max_length=255, default='digital', choices=listing_type_choices)
    shipping_profiles = models.JSONField(default=list, blank=True, null=True)
    chosen_shipping_profile = models.JSONField(default=dict, blank=True, null=True)
    processing_profiles = models.JSONField(default=list, blank=True, null=True)
    chosen_processing_profile = models.JSONField(default=dict, blank=True, null=True)
    production_partners = models.JSONField(default=list, blank=True, null=True)
    return_policies = models.JSONField(default=list, blank=True, null=True)
    chosen_return_policy = models.JSONField(default=dict, blank=True, null=True)

    def __str__(self):
        return f'{self.user_profile.user.email} - {self.shop_name} - {self.shop_id}'


class EtsyPreset(models.Model):
    swap_descriptions_choices = [
        ('standard', 'Design related description at the beginning, generic at the end'),
        ('swapped', 'Generic description at the beginning, design related at the end'),
    ]

    taxonomy_ids = [
        ('2078', 'digital prints'),
        ('6586', 'decorative paper'),
        ('77', 'digital'),
        ('6844', 'clip art & image files'),
        ('1304', 'qr code'),
        ('482', 't-shirt'),
        ('559', 't-shirt woman'),
        ('11170', 't-shirt kid'),
        ('1853', 'hoodie'),
        ('2202', 'sweatshirt'),
    ]

    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='etsy_preset')
    name = models.CharField(max_length=255, default='generic')
    alias = models.CharField(max_length=255, default='', blank=True)
    title = models.CharField(max_length=200, validators=[MinLengthValidator(3)], blank=True)
    tag1 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag2 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag3 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag4 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag5 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag6 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag7 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag8 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag9 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag10 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag11 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag12 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    tag13 = models.CharField(max_length=20, validators=[MinLengthValidator(3)], blank=True)
    keywords = models.CharField(max_length=100, default='', blank=True)
    short_description = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, validators=[MinLengthValidator(30)])
    made_with_ai = models.BooleanField(default=False)
    made_with_ai_notice = models.TextField(blank=True, default='Please note: This artwork is created using artificial intelligence. Each piece is one-of-a-kind, crafted with the assistance of AI tools to produce imaginative and innovative designs.')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=1.0,
                                validators=[MinValueValidator(0.7), MaxValueValidator(5000)], blank=True)
    # taxonomy_id = models.CharField(max_length=255, default='', validators=[MinLengthValidator(1)], blank=True)
    taxonomy_id = models.CharField(max_length=255, default='77', choices=taxonomy_ids)
    should_auto_renew = models.BooleanField(default=True)
    when_made = models.CharField(max_length=255, default=f'2020_{datetime.datetime.now().year}') # OVERWRITTEN IN LISTING CREATOR3 TO AVOID ERRORS
    publish_immediately = models.BooleanField(default=False)
    images_urls = models.TextField(default='', blank=True)
    resize_value = models.IntegerField(default=None, blank=True, null=True)
    one_image_for_video = models.BooleanField(default=False)

    quantity = models.IntegerField(default=999, validators=[MinValueValidator(1), MaxValueValidator(999)], blank=True)
    listing_type = models.CharField(max_length=255, default='digital', blank=True)
    production_partners = models.JSONField(default=list, blank=True, null=True)
    swap_descriptions = models.CharField(max_length=255, default='standard', choices=swap_descriptions_choices)

    variants = models.JSONField(default=list, blank=True,
                                null=True)  # for physical products; available options from etsy_preset_defaults

    upscale = models.BooleanField(default=False)
    crop = models.BooleanField(default=False)

    no_preview_images = models.BooleanField(default=False)

    personalization_instructions = models.CharField(max_length=200, blank=True, null=True)  # for physical products;
    personalization_char_count_max = models.IntegerField(default=50, blank=True, null=True)  # for physical products;

    def __str__(self):
        return self.user_profile.user.email + ' - ' + self.name


class EtsyPreviewImage(models.Model):
    Types = [
        ("psd", "Premium: PSD file mockup"),
        ("custom_image", "Custom static image"),
        ("image", "Single image"),
        ("collage_squares", "Collage of square images"),
        ("collage_rectangles", "Digital paper collage (seamless patterns only)"),
        ("wallart_mockup", "Wall art mockup"),
        ("collage_ar", "Collage of images with aspect ratios"),
        ("tumbler_mockup", "Tumbler wrap mockup"),
        ("collage_original", "Clipart collage"),
        ("tshirt_mockup", "T-shirt mockup"),
        ("tshirt_woman_mockup", "T-shirt for women mockup"),
        ("tshirt_boy_mockup", "T-shirt for boys (kids) mockup"),
        ("tshirt_girl_mockup", "T-shirt for girls (kids) mockup"),
        ("tshirt_collage", "Collage of T-shirts in different colors"),
        ("tshirt_woman_collage", "Collage of T-shirts for women in different colors"),
        ("tshirt_boy_collage", "Collage of T-shirts for boys (kids) in different colors"),
        ("tshirt_girl_collage", "Collage of T-shirts for girls (kids) in different colors"),
        ("hoodie_mockup", "Hoodie mockup"),
        ("hoodie_collage", "Collage of hoodies in different colors"),
        ("sweatshirt_mockup", "Sweatshirt mockup"),
        ("sweatshirt_collage", "Collage of sweatshirts in different colors"),
        ("mug_mockup", "Mug mockup"),
    ]

    Fonts = {
        ("default", "default"),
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

    ShopIconOptions = {
        ("none", "Do not include"),
        ("top_left", "Top left"),
        ("top_right", "Top right"),
        ("bottom_left", "Bottom left"),
        ("bottom_right", "Bottom right"),
    }

    DesignSizeOptions = [
        ('small', 'small'),
        ('large', 'large'),
    ]

    HoodieColorOptions = {
        ('white', 'white'),
        ('black', 'black'),
        ('blue', 'blue'),
        ('gray', 'gray'),
        ('green', 'green'),
        ('orange', 'orange'),
        ('pink', 'pink'),
        ('red', 'red'),
        ('sky blue', 'sky blue'),
        ('yellow', 'yellow'),
    }

    SweatshirtColorOptions = {
        ('white', 'white'),
        ('black', 'black'),
        ('blue', 'blue'),
        ('gray', 'gray'),
        ('green', 'green'),
        ('orange', 'orange'),
        ('pink', 'pink'),
        ('red', 'red'),
        ('sky blue', 'sky blue'),
        ('yellow', 'yellow'),
        ('indigo', 'indigo'),
        ('mint', 'mint'),
        ('sand', 'sand'),
    }

    TshirtColorOptions = {
        ('white', 'white'),
        ('black', 'black'),
        ('blue', 'blue'),
        ('gray', 'gray'),
        ('green', 'green'),
        ('orange', 'orange'),
        ('pink', 'pink'),
        ('red', 'red'),
        ('sky blue', 'sky blue'),
        ('yellow', 'yellow'),
        ('beige', 'beige'),
        ('brown', 'brown'),
        ('charcoal', 'charcoal'),
        ('french navy', 'french navy'),
        ('heather grey', 'heather grey'),
    }

    TshirtwomanColorOptions = {
        ('white', 'white'),
        ('black', 'black'),
        ('blue', 'blue'),
        ('gray', 'gray'),
        ('green', 'green'),
        ('orange', 'orange'),
        ('pink', 'pink'),
        ('red', 'red'),
        ('sky blue', 'sky blue'),
        ('yellow', 'yellow'),
        ('beige', 'beige'),
        ('brown', 'brown'),
        ('charcoal', 'charcoal'),
        ('french navy', 'french navy'),
        ('heather grey', 'heather grey'),
    }

    TshirtboyColorOptions = {
        ('white', 'white'),
        ('black', 'black'),
        ('blue', 'blue'),
        ('gray', 'gray'),
        ('green', 'green'),
        ('orange', 'orange'),
        ('pink', 'pink'),
        ('red', 'red'),
        ('yellow', 'yellow'),
    }

    TshirtgirlColorOptions = {
        ('white', 'white'),
        ('black', 'black'),
        ('blue', 'blue'),
        ('gray', 'gray'),
        ('green', 'green'),
        ('orange', 'orange'),
        ('pink', 'pink'),
        ('red', 'red'),
        ('yellow', 'yellow'),
    }


    etsy_preset = models.ForeignKey(EtsyPreset, on_delete=models.CASCADE, related_name='preview_image')
    preview_number = models.IntegerField(default=1)
    type = models.CharField(max_length=30, choices=Types,
                            default='collage_squares')
    watermark = models.BooleanField(default=True)
    watermark_text = models.CharField(max_length=30, default='preview')
    shop_icon = models.CharField(max_length=30, choices=ShopIconOptions, default='none')
    vertical_alignment = models.CharField(max_length=30, default='center', choices=[
        ('above', 'above'), ('top', 'top'), ('center', 'center'), ('bottom', 'bottom'), ('below', 'below')])
    line_1_text = models.CharField(max_length=80, blank=True, null=True)
    line_1_font_name = models.CharField(max_length=30, choices=Fonts, default='default')
    line_2_text = models.CharField(max_length=80, blank=True, null=True)
    line_2_font_name = models.CharField(max_length=30, choices=Fonts, default='default')
    line_3_text = models.CharField(max_length=80, blank=True, null=True)
    line_3_font_name = models.CharField(max_length=30, choices=Fonts, default='default')
    font_color = models.CharField(max_length=7, default='#ffffff')
    background_color = models.CharField(max_length=7, default='#000000')
    background_transparency = models.FloatField(default=0.5,
                                                validators=[MinValueValidator(0.0), MaxValueValidator(0.9)])
    bg_col_tumbler_wallart = models.CharField(max_length=7, default='#ffffff', blank=True, null=True)

    hoodie_color = models.CharField(max_length=50, default='white', blank=True, null=True, choices=HoodieColorOptions)
    sweatshirt_color = models.CharField(max_length=50, default='white', blank=True, null=True, choices=SweatshirtColorOptions)
    tshirt_color = models.CharField(max_length=50, default='white', blank=True, null=True, choices=TshirtColorOptions)
    tshirtwoman_color = models.CharField(max_length=50, default='white', blank=True, null=True, choices=TshirtwomanColorOptions)
    tshirtgirl_color = models.CharField(max_length=50, default='white', blank=True, null=True, choices=TshirtgirlColorOptions)
    tshirtboy_color = models.CharField(max_length=50, default='white', blank=True, null=True, choices=TshirtboyColorOptions)

    custom_json = models.JSONField(blank=True,
                                   null=True)  # for custom images or PSD files (json string with list of image, thumnbail, psd filenames)
    repeat_same_image = models.BooleanField(default=False)  # for PSD smart layers if more than one
    design_size = models.CharField(max_length=30, default='large', choices=DesignSizeOptions, blank=True)

    ar_diff_limit = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(10)])

    def __str__(self):
        return f'{self.etsy_preset.user_profile.user.email}, {self.etsy_preset.name} preview image, type: {self.type}, number: {self.preview_number}'