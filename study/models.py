from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    join_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name} ({self.email})"

class Notes(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='notes/')
    extracted_text = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Notes"

    def __str__(self):
        return self.title

class Summary(models.Model):
    notes = models.OneToOneField(Notes, on_delete=models.CASCADE)
    short_summary = models.TextField()
    detailed_summary = models.TextField()
    key_points = models.TextField()
    important_concepts = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Summaries"

    def __str__(self):
        return f"Summary of {self.notes.title}"

class Quiz(models.Model):
    notes = models.ForeignKey(Notes, on_delete=models.CASCADE)
    num_questions = models.IntegerField()
    difficulty = models.CharField(max_length=20)
    questions_data = models.JSONField()  # Store quiz structure: List of dicts with question, options, answer
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Quizzes"

    def __str__(self):
        return f"Quiz ({self.difficulty}) for {self.notes.title}"

class Flashcard(models.Model):
    notes = models.ForeignKey(Notes, on_delete=models.CASCADE)
    questions_answers_data = models.JSONField()  # List of dicts with question and answer
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Flashcards for {self.notes.title}"

class ChatHistory(models.Model):
    notes = models.ForeignKey(Notes, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Chat Histories"

    def __str__(self):
        return f"Chat for {self.notes.title} by {self.user.username}"

# Django signals to auto-create and save UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # Use getattr to prevent errors during Django user creation where profile might not exist yet
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()
