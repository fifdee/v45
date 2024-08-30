from django import forms


class PinterestBoardsForm(forms.Form):
    board_title = forms.Select()

    def __init__(self, *args, **kwargs):
        super(PinterestBoardsForm, self).__init__(*args, **kwargs)
        choices = [(board['id'], board['name']) for board in
                   kwargs['initial']['boards']]
        self.fields['board_title'] = forms.ChoiceField(choices=sorted(choices))

        if kwargs['initial']['chosen']:
            self.initial['board_title'] = kwargs['initial']['chosen']['id']
