from django.template.defaultfilters import register


@register.filter
def add_class(field, class_name):
    try:
        return field.as_widget(attrs={
            "class": " ".join((field.css_classes(), class_name))
        })
    except Exception as e:
        # print('add_class error:', e)
        # print('field:', field)
        # print('class_name:', class_name)
        return field


@register.filter
def field_type(field):
    return field.field.__class__.__name__

@register.filter
def replace_underscore(value):
    return value.replace('_', ' ').title()
