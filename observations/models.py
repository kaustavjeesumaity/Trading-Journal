from django.db import models
from django.conf import settings
from django.utils import timezone
from trades.models import Trade

class Observation(models.Model):
    """Model for market observations"""
    EMOTION_CHOICES = [
        ('Confident', 'Confident'),
        ('Anxious', 'Anxious'),
        ('Greedy', 'Greedy'),
        ('Fearful', 'Fearful'),
        ('Disciplined', 'Disciplined'),
        ('Impulsive', 'Impulsive'),
        ('Calm', 'Calm'),
        ('Frustrated', 'Frustrated'),
        ('Excited', 'Excited'),
        ('Overwhelmed', 'Overwhelmed'),
        ('Focused', 'Focused'),
        ('Neutral', 'Neutral'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='observations')
    trade = models.ForeignKey(Trade, on_delete=models.SET_NULL, blank=True, null=True, related_name='observations')
    
    title = models.CharField(max_length=200)
    date = models.DateTimeField(default=timezone.now)
    emotion = models.CharField(max_length=20, choices=EMOTION_CHOICES, default='Neutral')
    content = models.TextField(help_text="Detailed observation content", default='')
    tags = models.CharField(max_length=200, blank=True, help_text="Space-separated tags", default='')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.title} - {self.date.strftime('%Y-%m-%d %H:%M')}"
    
    def get_event_count(self):
        """Get total number of events for this observation"""
        return self.events.count()

class ObservationEvent(models.Model):
    """Model for individual events within an observation"""
    observation = models.ForeignKey(Observation, on_delete=models.CASCADE, related_name='events')
    
    # Event details
    title = models.CharField(max_length=200, default='')
    timestamp = models.DateTimeField(default=timezone.now)
    description = models.TextField(help_text="What happened at this specific moment", default='')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.title} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

class EventImage(models.Model):
    """Model for images attached to observation events"""
    event = models.ForeignKey(ObservationEvent, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='observation_images/%Y/%m/%d/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['uploaded_at']
    
    def __str__(self):
        return f"Image for {self.event} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"
