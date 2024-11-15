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
                    # Get the base field name, e.g., "text1" from "text1_font"
                    base_field_name = field_name[:-5]  # Remove "_font"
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

