from django.db import models

from parent.models import User


class ImageGeneratorOptions(models.Model):
    OPTIONS_STYLE = [
        ('photo', 'photo'),
        ('digital-art', 'digital art'),
        ('3d', '3D'),
        ('painting', 'painting'),
        ('low-poly', 'low poly'),
        ('pixel-art', 'pixel art'),
        ('anime', 'anime'),
        ('cyberpunk', 'cyberpunk'),
        ('comic', 'comic'),
        ('vintage', 'vintage'),
        ('cartoon', 'cartoon'),
        ('vector', 'vector'),
        ('studio-shot', 'studio shot'),
        ('dark', 'dark'),
        ('sketch', 'sketch'),
        ('mockup', 'mockup'),
        ('2000s-pone', '2000s pone'),
        ('70s-vibe', '70s vibe'),
        ('watercolor', 'watercolor'),
        ('art-nouveau', 'art nouveau'),
        ('origami', 'origami'),
        ('surreal', 'surreal'),
        ('fantasy', 'fantasy'),
        ('traditional-japan', 'traditional japanese'),
    ]

    OPTIONS_COLOR = [
        ('b&w', 'black and white'),
        ('pastel', 'pastel'),
        ('sepia', 'sepia'),
        ('dramatic', 'dramatic'),
        ('vibrant', 'vibrant'),
        ('orange&teal', 'orange & teal'),
        ('film-filter', 'film filter'),
        ('split', 'split'),
        ('electric', 'electric'),
        ('pastel-pink', 'pastel pink'),
        ('gold-glow', 'gold glow'),
        ('autumn', 'autumn'),
        ('muted-green', 'muted green'),
        ('deep-teal', 'deep teal'),
        ('duotone', 'duotone'),
        ('terracotta&teal', 'terracotta & teal'),
        ('red&blue', 'red & blue'),
        ('cold-neon', 'cold neon'),
        ('burgundy&blue', 'burgundy & blue'),
    ]

    OPTIONS_LIGHTNING = [
        ('studio', 'studio'),
        ('warm', 'warm'),
        ('cinematic', 'cinematic'),
        ('volumetric', 'volumetric'),
        ('golden-hour', 'golden hour'),
        ('long-exposure', 'long exposure'),
        ('cold', 'cold'),
        ('iridescent', 'iridescent'),
        ('dramatic', 'dramatic'),
        ('hardlight', 'hardlight'),
        ('redscale', 'redscale'),
        ('indoor-light', 'indoor light'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    prompt = models.TextField(default="A fashion model in a vibrant red dress, posing against a backdrop of a bustling city street at sunset, with neon lights reflecting on her outfit, capturing a dynamic urban atmosphere.")
    keywords = models.TextField(default="minimalist,abstract,painting")
    aspect_ratio = models.CharField(max_length=100, choices=[('square', 'square'), ('portrait', 'portrait'), ('landscape', 'landscape'), ('circle', 'circle')], default='square')
    remove_background = models.BooleanField(default=False)
    cut_edges = models.BooleanField(default=True)
    number_results = models.CharField(max_length=100, default='1', choices=[('1', '1'), ('2', '2'), ('3', '3'),
                                                                            ('4', '4'), ('5', '5'), ('6', '6'),
                                                                            ])

    style = models.CharField(max_length=100, choices=OPTIONS_STYLE, default='cartoon')  # legacy, was used for freepik generator
    color = models.CharField(max_length=100, choices=OPTIONS_COLOR, default='pastel')  # legacy, was used for freepik generator
    lightning = models.CharField(max_length=100, choices=OPTIONS_LIGHTNING, default='studio')  # legacy, was used for freepik generator

    def __str__(self):
        return self.user.email + ' - ' + self.prompt
