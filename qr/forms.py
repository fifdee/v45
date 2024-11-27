from django import forms

from qr.models import DesignTemplate


class DesignTemplateForm(forms.ModelForm):
    class Meta:
        model = DesignTemplate
        exclude = ['description', 'etsy_link', 'gumroad_link', 'zazzle_ids']

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance')
        super().__init__(*args, **kwargs)

        if instance:
            # Filter out fields that are None in the instance
            non_none_fields = [field.name for field in instance._meta.fields if
                               getattr(instance, field.name) is not None]

            # Check for dynamic drop-down key-values
            for field_name in list(self.fields):
                field_value = getattr(instance, field_name, None)
                if isinstance(field_value, str) and field_value.startswith('[') and field_value.endswith(']'):
                    # Extract options from the string
                    options_str = field_value[1:-1]  # Remove brackets
                    choices = [opt.strip() for opt in options_str.split(',')]

                    # Create the HTML for our custom select
                    custom_select_html = f'''
                                    <div class="select-container">
                                        <button type="button" class="select-button">
                                            <div class="select-button-content">
                                                <span>{choices[0]}</span>
                                            </div>
                                            <svg class="chevron-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                                            </svg>
                                        </button>
                                        <div class="select-dropdown">
                                            {''.join(f'<div class="select-option" data-value="{choice}">{choice}</div>' for choice in choices)}
                                        </div>
                                        <input type="hidden" name="{field_name}" value="{choices[0]}">
                                    </div>
                                '''

                    # Replace the field with our custom widget
                    self.fields[field_name] = forms.CharField(
                        required=False,
                        widget=forms.TextInput(attrs={
                            'type': 'hidden',
                            'value': choices[0],
                        })
                    )

                    # Store the custom HTML to be rendered in the template
                    self.fields[field_name].widget.custom_select_html = custom_select_html

            # Remove fields ending in '_label' and set their values as labels for related fields
            for field_name in list(self.fields):
                if field_name not in non_none_fields:
                    self.fields.pop(field_name)
                elif field_name.endswith('_label'):
                    # Get the base field name, e.g., "text1" from "text1_label"
                    base_field_name = field_name[:-6]  # Remove "_label"
                    if base_field_name in self.fields:
                        # Set the label for the base field
                        self.fields[base_field_name].label = getattr(instance, field_name)
                    # Remove the label field from the form
                    self.fields.pop(field_name)
                else:
                    # Make fields read-only if their name includes "name", "description", or "label"
                    if any(keyword in field_name for keyword in ["description"]):
                        self.fields[field_name].disabled = True

            for field_name in list(self.fields):
                if field_name.endswith('_font'):
                    base_field_name = field_name[:-5]  # Remove "_font"
                    if not self.fields.get(base_field_name):
                        self.fields.pop(field_name)
                    else:
                        self.fields[field_name].label = self.fields[base_field_name].label + ' font'

                elif field_name.endswith('_change_color'):
                    base_field_name = field_name[:-13]
                    if not self.fields.get(base_field_name):
                        self.fields.pop(field_name)
                    else:
                        self.fields[field_name].label = 'Set image color same as text color (transparent images only)'

                elif field_name.endswith('_image'):
                    base_field_name = field_name[:-6]
                    if not self.fields.get(base_field_name):
                        self.fields.pop(field_name)
                    else:
                        self.fields[field_name].label = 'Image inside QR code'

                elif field_name.endswith('_payment_provider'):
                    base_field_name = field_name[:-17]
                    qr_type = self.initial.get(f'{base_field_name}_v_type')
                    print('qr_type', qr_type)
                    if not self.fields.get(base_field_name) or qr_type != 'pay':
                        self.fields.pop(field_name)

                elif field_name.endswith('_v_align'):
                    base_field_name = field_name[:-8]
                    if not self.fields.get(base_field_name):
                        self.fields.pop(field_name)

                elif field_name.endswith('_v_justify'):
                    base_field_name = field_name[:-10]
                    if not self.fields.get(base_field_name):
                        self.fields.pop(field_name)

                elif field_name.endswith('_v_type'):
                    base_field_name = field_name[:-7]
                    if not self.fields.get(base_field_name):
                        self.fields.pop(field_name)


class DesignTemplateAdminForm(forms.ModelForm):
    class Meta:
        model = DesignTemplate
        exclude = []

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance')
        super().__init__(*args, **kwargs)

        if instance:
            # Filter out fields that are None in the instance
            non_none_fields = [field.name for field in instance._meta.fields if
                               getattr(instance, field.name) is not None]

            for field_name in list(self.fields):
                if field_name not in non_none_fields:
                    self.fields.pop(field_name)