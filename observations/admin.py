from django.contrib import admin
from .models import Observation, ObservationEvent, EventImage

class ObservationEventInline(admin.TabularInline):
    model = ObservationEvent
    extra = 1
    fields = ['title', 'timestamp', 'description']

class EventImageInline(admin.TabularInline):
    model = EventImage
    extra = 1
    fields = ['image', 'caption']

@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'emotion', 'date', 'trade', 'get_event_count']
    list_filter = ['emotion', 'date', 'user']
    search_fields = ['title', 'content', 'tags', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ObservationEventInline]
    date_hierarchy = 'date'

@admin.register(ObservationEvent)
class ObservationEventAdmin(admin.ModelAdmin):
    list_display = ['title', 'observation', 'timestamp', 'created_at']
    list_filter = ['timestamp', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [EventImageInline]
    date_hierarchy = 'timestamp'

@admin.register(EventImage)
class EventImageAdmin(admin.ModelAdmin):
    list_display = ['event', 'caption', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['caption']
