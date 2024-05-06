from django.db import models

from parent.models import User


# Create your models here.
class EmailMailing(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    email_from = models.EmailField()
    email_to = models.EmailField()
    subject = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Subject: {self.subject}, To: {self.email_to}, From: {self.email_from}, {self.created_at}'
