from django import forms


class PresetsForm(forms.Form):
    name = forms.Select()

    def __init__(self, *args, **kwargs):
        super(PresetsForm, self).__init__(*args, **kwargs)
        choices = [(preset.id, preset.name) for preset in kwargs['initial']['presets']]
        self.fields['name'] = forms.ChoiceField(choices=sorted(choices))
        self.initial['name'] = kwargs['initial']['chosen']


class TargetAppForm(forms.Form):
    name = forms.Select()

    def __init__(self, *args, **kwargs):
        super(TargetAppForm, self).__init__(*args, **kwargs)
        choices = [(i, target_app) for i, target_app in enumerate(kwargs['initial']['target_apps'])]
        self.fields['name'] = forms.ChoiceField(choices=sorted(choices))
        self.initial['name'] = kwargs['initial']['chosen']