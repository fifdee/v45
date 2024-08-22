from django.db import models
from parent.models import User


class EtsyShopNameGeneratorOptions(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    search_phrase = models.CharField(max_length=50, default='digital,art,printable')

    def __str__(self):
        return self.user.email + ' - ' + self.search_phrase


class EtsyShopName(models.Model):
    name = models.CharField(max_length=100)
    taken = models.BooleanField(default=False)
    search_phrase = models.ManyToManyField('EtsyShopPhrase', blank=True, related_name='shop_names')

    def __str__(self):
        return self.name


class EtsyShopPhrase(models.Model):
    search_phrase = models.CharField(max_length=50)

    def __str__(self):
        return self.search_phrase


class CheckShopNameQueue(models.Model):
    shop_name = models.CharField(max_length=30)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.shop_name
