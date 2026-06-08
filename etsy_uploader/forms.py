from django import forms

from etsy_uploader.models import EtsyPreset, EtsyPreviewImage, EtsyUploaderOptions, EtsyToken, BulkUploadStatus
from django.templatetags.static import static
from django.forms.widgets import Select

from etsy_uploader.variation_properties import variation


class ImageAsUrlCheckNoThumbnail(forms.Form):
    image = forms.URLField(max_length=1000, required=True)


class ConnectedShopsForm(forms.Form):
    shop_name = forms.Select()

    def __init__(self, *args, **kwargs):
        super(ConnectedShopsForm, self).__init__(*args, **kwargs)
        choices = [(token.shop_id, token.shop_name) for token in kwargs['initial']['shops']]
        self.fields['shop_name'] = forms.ChoiceField(choices=sorted(choices))
        self.initial['shop_name'] = kwargs['initial']['chosen']


class EtsyProcessingProfileForm(forms.Form):
    processing_profile = forms.ChoiceField(choices=[])

    def __init__(self, *args, **kwargs):
        # Extract the list passed from the view
        processing_profiles = kwargs.pop('initial', {}).get('processing_profiles', [])
        chosen = kwargs.pop('initial', {}).get('chosen', None)

        super().__init__(*args, **kwargs)

        # This matches the 'processing_profile_id' we set in the function above
        self.fields['processing_profile'].choices = [
            (p['processing_profile_id'], p['title']) for p in processing_profiles
        ]

        if chosen:
            # Handle if chosen is a dict or just the ID
            initial_val = chosen.get('processing_profile_id') if isinstance(chosen, dict) else chosen
            self.fields['processing_profile'].initial = initial_val


class EtsyShippingProfileForm(forms.Form):
    shipping_profile_title = forms.Select()

    def __init__(self, *args, **kwargs):
        super(EtsyShippingProfileForm, self).__init__(*args, **kwargs)
        choices = [(shipping_profile['shipping_profile_id'], shipping_profile['title']) for shipping_profile in
                   kwargs['initial']['shipping_profiles']]
        self.fields['shipping_profile_title'] = forms.ChoiceField(choices=sorted(choices))
        self.initial['shipping_profile_title'] = kwargs['initial']['chosen']


class EtsyReturnPolicyForm(forms.Form):
    return_policy_title = forms.Select()

    def __init__(self, *args, **kwargs):
        super(EtsyReturnPolicyForm, self).__init__(*args, **kwargs)
        choices = [(return_policy['return_policy_id'],
                    f"Deadline: {return_policy['return_deadline']} days, accept returns: {return_policy['accepts_returns']}, accept exchanges: {return_policy['accepts_exchanges']}")
                   for return_policy in
                   kwargs['initial']['return_policies']]
        self.fields['return_policy_title'] = forms.ChoiceField(choices=sorted(choices))
        self.initial['return_policy_title'] = kwargs['initial']['chosen']


class EtsyListingTypeForm(forms.ModelForm):
    class Meta:
        model = EtsyToken
        fields = ['listing_type']
        labels = {
            'listing_type': 'Listing type'
        }


class EtsyUploadFrequencyForm(forms.ModelForm):
    class Meta:
        model = BulkUploadStatus
        fields = ['upload_frequency']
        labels = {
            'upload_frequency': 'Upload frequency'
        }


class EtsyUploadAddImmediatelyForm(forms.ModelForm):
    class Meta:
        model = BulkUploadStatus
        fields = ['add_immediately']
        labels = {
            'add_immediately': 'Add to queue immediately after upload'
        }


class EtsyPaidStorageForm(forms.ModelForm):
    class Meta:
        model = EtsyUploaderOptions
        fields = ['paid_storage']
        labels = {
            'paid_storage': 'Enable paid storage - images will be stored on our servers in original size (up to 5000x5000px) and quality. Your listings will include PDF file with link and password to protected ZIP archive with selected images. Cost: 2 credits per day per 1000 MB (1 GB) of storage, scaled accordingly to your usage.'
        }
        widgets = {
            'paid_storage': forms.CheckboxInput()
        }


class EtsyPersonalizationForm(forms.ModelForm):
    class Meta:
        model = EtsyPreset
        fields = ['personalization_instructions', 'personalization_char_count_max']
        labels = {
            'personalization_instructions': 'Personalization instructions (i.e. "Please provide the name and age you want to be added to the design."). Leave blank if you do not want any personalization.',
            'personalization_char_count_max': 'Maximum number of characters for personalization (length of the text that can be added by the customer)'
        }


class EtsyPresetForm(forms.ModelForm):
    taxonomy_id = forms.ChoiceField(
        choices=[],
        label='Listing category',
        required=False
    )

    class Meta:
        model = EtsyPreset
        fields = ['name', 'alias', 'title', 'tag1', 'tag2', 'tag3', 'tag4', 'tag5', 'tag6', 'tag7', 'tag8', 'tag9', 'tag10',
                  'tag11', 'tag12', 'tag13', 'keywords', 'description', 'price', 'should_auto_renew',
                  'publish_immediately', 'one_image_for_video', 'short_description', 'quantity', 'swap_descriptions',
                  'made_with_ai', 'made_with_ai_notice', 'upscale', 'crop', 'no_preview_images', 'taxonomy_id']
        labels = {
            'name': 'Chosen preset:',
            'alias': 'Chosen preset:',
            'title': 'Title',
            'tag1': 'Tag 1',
            'tag2': 'Tag 2',
            'tag3': 'Tag 3',
            'tag4': 'Tag 4',
            'tag5': 'Tag 5',
            'tag6': 'Tag 6',
            'tag7': 'Tag 7',
            'tag8': 'Tag 8',
            'tag9': 'Tag 9',
            'tag10': 'Tag 10',
            'tag11': 'Tag 11',
            'tag12': 'Tag 12',
            'tag13': 'Tag 13',
            'short_description': 'Description beginning - related to design',
            'description': 'Description',
            'price': 'Price (your shop currency)',
            'quantity': 'Quantity',
            'taxonomy_id': 'Listing category',
            'should_auto_renew': 'Auto renew listing',
            # 'when_made': 'When made',
            'publish_immediately': 'Select if you want to publish listing immediately (Etsy fees will apply). If not, it will be saved as draft (you will have to publish it manually via Etsy dashboard).',
            'keywords': 'Comma separated keywords for the purpose of title and tags preparation.',
            'one_image_for_video': 'Select if you want to use only first image for video creation.',
            'made_with_ai': 'If you used AI to create this design, please check this box.',
            'made_with_ai_notice': 'Text that will be added to the end of the description if the "Made with AI" box is checked.',
            'upscale': 'Upscale input image(s) x4: settings & credits cost same as using Image Upscale & Repair',
            'crop': 'Crop input image(s): settings & credits cost same as using Crop to common frame size',
            'no_preview_images': 'Do not create preview images & video. Lowers listing creation cost by 10 credits. When selected, preview images options will not take any effect. Your listing will always be saved as draft. Pinterest pin will not be created.',
        }
        widgets = {
            'title': forms.Textarea(attrs={'rows': 2}),
            # 'description': forms.Textarea(attrs={'rows': 2}),
            # 'price': forms.NumberInput(attrs={'step': '0.1'}),
            'name': forms.TextInput(attrs={'readonly': 'readonly'}),
            # 'taxonomy_id': forms.TextInput(attrs={'placeholder': 'Optional'})
        }

    def __init__(self, *args, **kwargs):
        # Get taxonomy choices from kwargs if provided
        taxonomy_choices = kwargs.pop('taxonomy_choices', [])
        super().__init__(*args, **kwargs)

        # Set the choices for taxonomy_id field
        self.fields['taxonomy_id'].choices = taxonomy_choices

    def clean_taxonomy_id(self):
        """
        Validate the taxonomy_id field
        """
        taxonomy_id = self.cleaned_data.get('taxonomy_id')
        if not taxonomy_id:
            raise forms.ValidationError("Please select a valid category.")
        return taxonomy_id


class VariationForm(forms.Form):
    def __init__(self, variants, selected_variants=None, *args, **kwargs):
        super(VariationForm, self).__init__(*args, **kwargs)

        print('selected variants inside form', selected_variants)

        # Prepare a dictionary for quick lookup of selected values by property name
        selected_variants_dict = {}
        if selected_variants:
            for var in selected_variants:
                field_name = var['property_name'].replace(' ', '_').lower()
                selected_variants_dict[field_name] = var['value_ids'].split(',')

        for var in variants:
            field_name = var['property_name'].replace(' ', '_').lower()
            field_label = var['property_name']
            choices = list(zip(var['value_ids'].split(','), var['values'].split(',')))

            print('choices', choices)

            # Set initial value to pre-select the defaults
            initial = selected_variants_dict.get(field_name, [])

            print('initial', initial)

            # Create a MultipleChoiceField for each variation with pre-selected values
            self.fields[field_name] = forms.MultipleChoiceField(
                label=field_label,
                choices=choices,
                widget=forms.CheckboxSelectMultiple,  # Use checkboxes to allow multiple selections
                required=True,  # Make sure at least one option is selected
                initial=initial  # Pre-select the values that are in the preset
            )


class EtsyBulkUploadPresetForm(forms.ModelForm):
    taxonomy_id = forms.ChoiceField(
        choices=[],
        label='Listing category',
        required=False
    )

    class Meta:
        model = EtsyPreset
        fields = ['name', 'alias', 'keywords', 'description', 'price', 'should_auto_renew',
                  'publish_immediately', 'one_image_for_video', 'quantity', 'swap_descriptions', 'made_with_ai',
                  'made_with_ai_notice', 'upscale', 'crop', 'no_preview_images', 'taxonomy_id',]
        labels = {
            'name': 'Chosen preset:',
            'alias': 'Chosen preset:',
            'description': 'Description',
            'price': 'Price (your shop currency)',
            'quantity': 'Quantity',
            'should_auto_renew': 'Auto renew listing',
            'publish_immediately': 'Select if you want to publish listing immediately (Etsy fees will apply). If not, it will be saved as draft (you will have to publish it manually via Etsy dashboard).',
            'keywords': 'Comma separated keywords for the purpose of title and tags preparation.',
            'one_image_for_video': 'Select if you want to use only first image for video creation.',
            'made_with_ai': 'If you used AI to create this design, please check this box.',
            'made_with_ai_notice': 'Text that will be added to the end of the description if the "Made with AI" box is checked.',
            'upscale': 'Upscale input image(s) x4: settings & credits cost same as using Image Upscale & Repair',
            'crop': 'Crop input image(s): settings & credits cost same as using Crop to common frame size',
            'no_preview_images': 'Do not create preview images & video. Lowers listing creation cost by 10 credits. When selected, preview images options will not take any effect. Your listing will always be saved as draft. Pinterest pin will not be created.',
        }
        widgets = {
            'name': forms.TextInput(attrs={'readonly': 'readonly'}),
        }

    def __init__(self, *args, **kwargs):
        # Get taxonomy choices from kwargs if provided
        taxonomy_choices = kwargs.pop('taxonomy_choices', [])
        super().__init__(*args, **kwargs)

        # Set the choices for taxonomy_id field
        self.fields['taxonomy_id'].choices = taxonomy_choices

    def clean_taxonomy_id(self):
        """
        Validate the taxonomy_id field
        """
        taxonomy_id = self.cleaned_data.get('taxonomy_id')
        if not taxonomy_id:
            raise forms.ValidationError("Please select a valid category.")
        return taxonomy_id


class EtsyPreviewImageForm(forms.ModelForm):
    class Meta:
        model = EtsyPreviewImage
        fields = ['etsy_preset', 'preview_number', 'type', 'watermark', 'watermark_text', 'shop_icon', 'line_1_text',
                  'line_1_font_name', 'line_2_text',
                  'line_2_font_name', 'line_3_text', 'line_3_font_name', 'font_color', 'background_color',
                  'background_transparency', 'custom_json', 'repeat_same_image', 'bg_col_tumbler_wallart',
                  'design_size', 'vertical_alignment', 'hoodie_color', 'sweatshirt_color', 'tshirt_color',
                  'tshirtwoman_color', 'tshirtboy_color', 'tshirtgirl_color', 'ar_diff_limit']
        labels = {
            'type': 'Type of preview image',
            'watermark': 'Add watermark',
            'watermark_text': 'Watermark text',
            'shop_icon': 'Shop icon',
            'line_1_text': 'Line 1 text',
            'line_1_font_name': 'Line 1 font',
            'line_2_text': 'Line 2 text',
            'line_2_font_name': 'Line 2 font',
            'line_3_text': 'Line 3 text',
            'line_3_font_name': 'Line 3 font',
            'font_color': 'Font color for text lines',
            'background_color': 'Background color behind text lines',
            'background_transparency': 'Background transparency (0.0 covers the image, 0.9 is barely visible)',
            'bg_col_tumbler_wallart': 'Background color behind transparent image',
            'design_size': 'Design size',
            'vertical_alignment': 'Vertical alignment (part of the mockup where text will be placed)',
            'repeat_same_image': 'Repeat same image: select if you want to use only one image for all smart layers found in the PSD file (if there is only one smart layer, this option does not change anything).',
            'hoodie_color': 'Hoodie color',
            'sweatshirt_color': 'Sweatshirt color',
            'tshirt_color': 'T-shirt color',
            'tshirtwoman_color': 'T-shirt for women color',
            'tshirtboycolor': 'T-shirt for boys color',
            'tshirtgirlcolor': 'T-shirt for girls color',
            'ar_diff_limit': 'Allowed aspect ratio difference between your image aspect ratio and aspect ratio of the frame inside mockup. Lower value is more strict, but reduces number of possible mockups. In extreme situations low value can lead to preview image not being created at all (depending on your image aspect ratio). Choose between 1 and 10.'
        }

        widgets = {
            'line_1_text': forms.TextInput(attrs={'placeholder': 'Optional'}),
            'line_2_text': forms.TextInput(attrs={'placeholder': 'Optional'}),
            'line_3_text': forms.TextInput(attrs={'placeholder': 'Optional'}),
            'font_color': forms.TextInput(attrs={'type': 'color'}),
            'background_color': forms.TextInput(attrs={'type': 'color'}),
            'bg_col_tumbler_wallart': forms.TextInput(attrs={'type': 'color'}),
            # 'background_transparency': forms.NumberInput(attrs={'step': '0.1'}),
            'ar_diff_limit': forms.NumberInput(attrs={'step': '1', 'value': 5}),
        }
