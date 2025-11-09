from django import forms
from django.forms import inlineformset_factory
from .models import Observation, ObservationEvent, EventImage
from trades.models import Trade


class ObservationForm(forms.ModelForm):
    """Form for creating and editing observations"""
    
    class Meta:
        model = Observation
        fields = (
            'title',
            'emotion',
            'content',
            'tags',
            'trade'
        )
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'e.g., EUR/USD Breakout Pattern, Pre-NFP Market Analysis'
            }),
            'emotion': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'Describe what you observed in the market, your thought process, patterns you noticed, psychological factors, or lessons learned...',
                'rows': 8
            }),
            'tags': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'e.g., breakout support-resistance NFP fibonacci'
            }),
            'trade': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filter trades to only show user's trades
        if user:
            self.fields['trade'].queryset = Trade.objects.filter(user=user).order_by('-entry_date')
            self.fields['trade'].empty_label = "No trade linked"
        
        # Make trade optional
        self.fields['trade'].required = False

    def clean_tags(self):
        """Clean and normalize tags"""
        tags = self.cleaned_data.get('tags')
        if tags:
            # Remove extra spaces and normalize
            tags = ' '.join(tags.split())
            return tags.lower()
        return tags

    def clean_content(self):
        """Validate content has minimum length"""
        content = self.cleaned_data.get('content')
        if content and len(content.strip()) < 10:
            raise forms.ValidationError("Observation content should be at least 10 characters long.")
        return content


class ObservationEventForm(forms.ModelForm):
    """Form for creating timeline events"""
    
    class Meta:
        model = ObservationEvent
        fields = ('title', 'description')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'e.g., First candle broke resistance, Price action reversal'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'Describe what happened at this specific moment in time...',
                'rows': 5
            }),
        }

    def clean_description(self):
        """Validate description has minimum length"""
        description = self.cleaned_data.get('description')
        if description and len(description.strip()) < 5:
            raise forms.ValidationError("Event description should be at least 5 characters long.")
        return description


class EventImageForm(forms.ModelForm):
    """Form for uploading event images"""
    
    class Meta:
        model = EventImage
        fields = ('image', 'caption')
        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100 file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:text-sm file:font-semibold file:bg-blue-600 file:text-white hover:file:bg-blue-700',
                'accept': 'image/*'
            }),
            'caption': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'Describe this screenshot...'
            }),
        }

    def clean_image(self):
        """Validate image file"""
        image = self.cleaned_data.get('image')
        if image:
            # Check file size (max 5MB)
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file size should not exceed 5MB.")
            
            # Check file type
            if not image.content_type.startswith('image/'):
                raise forms.ValidationError("Only image files are allowed.")
        
        return image


# Formset for multiple event images
EventImageFormSet = inlineformset_factory(
    ObservationEvent,
    EventImage,
    form=EventImageForm,
    extra=3,  # Show 3 empty forms by default
    max_num=10,  # Maximum 10 images per event
    can_delete=True,
    fields=('image', 'caption')
)


class QuickObservationForm(forms.ModelForm):
    """Simplified form for quick observation entry"""
    
    class Meta:
        model = Observation
        fields = ('title', 'emotion', 'content')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'Quick observation title'
            }),
            'emotion': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'What did you observe?',
                'rows': 4
            }),
        }

    def save(self, commit=True):
        """Set default date to now"""
        from django.utils import timezone
        instance = super().save(commit=False)
        if not instance.date:
            instance.date = timezone.now()
        
        if commit:
            instance.save()
        
        return instance
