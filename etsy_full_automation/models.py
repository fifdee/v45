from django.db import models
from etsy_full_automation.utils import GPTIdea, tasks, Icons


# Create your models here.
class Idea(models.Model):
    user_profile = models.ForeignKey('parent.UserProfile', on_delete=models.CASCADE)
    idea = models.CharField(max_length=1000, blank=True, null=True)
    used = models.BooleanField(default=False)
    icons_json = models.JSONField(blank=True, null=True)
    target_app = models.CharField(max_length=100)  # svg_pattern, text_pattern, circular_design, etc.
    target_shop = models.CharField(max_length=100)
    target_preset = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.idea or 'No idea'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if not self.idea:
            gpt_idea = GPTIdea()

            while True:
                idea = gpt_idea.generate_idea(tasks[self.target_app])
                if not Idea.objects.filter(user_profile=self.user_profile, idea=idea).exists():
                    self.idea = idea
                    break
                print(f'repeating, idea already exists for user {self.user_profile.user.email}')

            # get icons_json
            icons = Icons(self.target_app, self.idea)
            self.icons_json = icons.responses

            self.save()


