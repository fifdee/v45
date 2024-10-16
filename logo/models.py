from django.db import models

from parent.models import User


class LogoOptions(models.Model):
    OPTIONS_FONT = [        
        ('AzeretMono', 'AzeretMono'),        
        ('ChivoMono', 'ChivoMono'),
        ('Inconsolata', 'Inconsolata'),        
        ('KodeMono', 'KodeMono'),    
        ('MartianMono', 'MartianMono'),        
        ('OverpassMono', 'OverpassMono'),
        ('RedditMono', 'RedditMono'),
        ('RedHatMono', 'RedHatMono'),
        ('RobotoMono', 'RobotoMono'),
        ('SometypeMono', 'SometypeMono'),
        ('Sono', 'Sono'),
        ('SplineSansMono', 'SplineSansMono'),
        ('VictorMono', 'VictorMono'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    images_from_server_chosen_option = models.CharField(max_length=100, default='Free to use')

    text = models.CharField(max_length=60, default='WORKING ON MY MEOWSCLES')
    font = models.CharField(max_length=50, default='MartianMono', choices=OPTIONS_FONT)
    number_results = models.CharField(max_length=100, default='1', choices=[('1', '1'), ('2', '2'), ('3', '3'),
                                                                            ('4', '4'), ('5', '5'), ('6', '6'),
                                                                            ])

    def __str__(self):
        return self.user.email + ' - '
