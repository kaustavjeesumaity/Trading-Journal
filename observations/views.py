from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta
from .models import Observation, ObservationEvent, EventImage
from .forms import ObservationForm, ObservationEventForm, EventImageFormSet

@login_required
def observation_list(request):
    """List all observations for the current user"""
    observations = Observation.objects.filter(user=request.user).order_by('-date')
    
    # Apply filters
    search = request.GET.get('search')
    emotion = request.GET.get('emotion')
    has_trade = request.GET.get('has_trade')
    period = request.GET.get('period')
    
    if search:
        observations = observations.filter(
            Q(title__icontains=search) | 
            Q(content__icontains=search) |
            Q(tags__icontains=search)
        )
    
    if emotion:
        observations = observations.filter(emotion=emotion)
    
    if has_trade == 'yes':
        observations = observations.filter(trade__isnull=False)
    elif has_trade == 'no':
        observations = observations.filter(trade__isnull=True)
    
    if period:
        if period == 'today':
            start_date = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
            observations = observations.filter(date__gte=start_date)
        elif period.isdigit():
            days = int(period)
            start_date = timezone.now() - timedelta(days=days)
            observations = observations.filter(date__gte=start_date)
    
    observations_with_events = observations.filter(events__isnull=False).distinct().count()
    
    return render(request, 'observations/observation_list.html', {
        'observations': observations,
        'observations_with_events': observations_with_events
    })

@login_required
def observation_create(request):
    """Create a new observation"""
    if request.method == 'POST':
        form = ObservationForm(request.POST, user=request.user)
        if form.is_valid():
            observation = form.save(commit=False)
            observation.user = request.user
            observation.save()
            messages.success(request, f'Observation "{observation.title}" has been created successfully!')
            return redirect('observations:observation_detail', pk=observation.pk)
    else:
        form = ObservationForm(user=request.user)
    
    return render(request, 'observations/observation_form.html', {'form': form})

@login_required
def observation_detail(request, pk):
    """View details of a specific observation"""
    observation = get_object_or_404(Observation, pk=pk, user=request.user)
    events = observation.events.all()
    return render(request, 'observations/observation_detail.html', {
        'observation': observation,
        'events': events
    })

@login_required
def observation_edit(request, pk):
    """Edit an existing observation"""
    observation = get_object_or_404(Observation, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ObservationForm(request.POST, instance=observation, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Observation "{observation.title}" has been updated successfully!')
            return redirect('observations:observation_detail', pk=observation.pk)
    else:
        form = ObservationForm(instance=observation, user=request.user)
    
    return render(request, 'observations/observation_form.html', {'form': form, 'observation': observation})

@login_required
def observation_delete(request, pk):
    """Delete an observation"""
    observation = get_object_or_404(Observation, pk=pk, user=request.user)
    if request.method == 'POST':
        title = observation.title
        observation.delete()
        messages.success(request, f'Observation "{title}" has been deleted.')
        return redirect('observations:observation_list')
    return render(request, 'observations/observation_confirm_delete.html', {'observation': observation})

@login_required
def event_create(request, pk):
    """Add a new event to an observation"""
    observation = get_object_or_404(Observation, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = ObservationEventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.observation = observation
            event.save()
            
            # Handle multiple image uploads
            for i in range(1, 4):  # Support up to 3 images
                image_field = f'image_{i}'
                caption_field = f'caption_{i}'
                
                if image_field in request.FILES:
                    EventImage.objects.create(
                        event=event,
                        image=request.FILES[image_field],
                        caption=request.POST.get(caption_field, '')
                    )
            
            messages.success(request, f'Event "{event.title}" has been added to the timeline!')
            return redirect('observations:observation_detail', pk=observation.pk)
    else:
        form = ObservationEventForm()
    
    return render(request, 'observations/event_form.html', {'form': form, 'observation': observation})
