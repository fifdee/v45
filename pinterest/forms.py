from django import forms

from pinterest.models import PinterestToken


class PinterestBoardsForm(forms.Form):
    board_title = forms.Select()

    def __init__(self, *args, **kwargs):
        super(PinterestBoardsForm, self).__init__(*args, **kwargs)
        choices = [(board['id'], board['name']) for board in
                   kwargs['initial']['boards']]
        self.fields['board_title'] = forms.ChoiceField(choices=sorted(choices))

        if kwargs['initial']['chosen']:
            self.initial['board_title'] = kwargs['initial']['chosen']['id']


class PinterestNoBannerForm(forms.ModelForm):
    class Meta:
        model = PinterestToken
        fields = ['no_banner']
        labels = {
            'no_banner': 'Remove v45 banner from Pinterest pin (+5 credits cost per listing)'
        }
