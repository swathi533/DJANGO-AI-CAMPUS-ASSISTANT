from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import LostItem, FoundItem, CATEGORY_CHOICES
from .forms import LostItemForm, FoundItemForm
from notifications.models import create_notification
from accounts.models import User

@login_required
def lost_found_list(request):
    lost_items = LostItem.objects.filter(status='lost')
    found_items = FoundItem.objects.filter(status='unclaimed')
    
    # Search filter
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    
    if query:
        lost_items = lost_items.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))
        found_items = found_items.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(location__icontains=query))
        
    if category:
        lost_items = lost_items.filter(category=category)
        found_items = found_items.filter(category=category)
        
    # Pagination
    lost_paginator = Paginator(lost_items, 9)
    lost_page = request.GET.get('lost_page')
    lost_page_obj = lost_paginator.get_page(lost_page)
    
    found_paginator = Paginator(found_items, 9)
    found_page = request.GET.get('found_page')
    found_page_obj = found_paginator.get_page(found_page)
    
    active_tab = request.GET.get('tab', 'lost')
    
    return render(request, 'lost_found/lost_found_list.html', {
        'lost_page_obj': lost_page_obj,
        'found_page_obj': found_page_obj,
        'query': query,
        'selected_category': category,
        'categories': CATEGORY_CHOICES,
        'active_tab': active_tab
    })

@login_required
def report_lost(request):
    if request.method == 'POST':
        form = LostItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.reported_by = request.user
            item.status = 'lost'
            item.save()
            messages.success(request, "Lost item reported successfully.")
            return redirect('lost_found:list')
    else:
        form = LostItemForm()
    return render(request, 'lost_found/lost_item_form.html', {'form': form})

@login_required
def report_found(request):
    if request.method == 'POST':
        form = FoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.reported_by = request.user
            item.status = 'unclaimed'
            item.save()
            messages.success(request, "Found item reported successfully.")
            return redirect('lost_found:list')
    else:
        form = FoundItemForm()
    return render(request, 'lost_found/found_item_form.html', {'form': form})

@login_required
def lost_item_detail(request, pk):
    item = get_object_or_404(LostItem, pk=pk)
    return render(request, 'lost_found/lost_item_detail.html', {'item': item})

@login_required
def found_item_detail(request, pk):
    item = get_object_or_404(FoundItem, pk=pk)
    return render(request, 'lost_found/found_item_detail.html', {'item': item})

@login_required
def mark_as_claimed(request, item_type, pk):
    # Check if item reporter or admin
    if item_type == 'lost':
        item = get_object_or_404(LostItem, pk=pk)
        if item.reported_by != request.user and request.user.role != 'admin':
            messages.error(request, "Permission denied.")
            return redirect('lost_found:list')
        item.status = 'claimed'
        item.save()
        messages.success(request, "Item marked as resolved/claimed.")
    elif item_type == 'found':
        item = get_object_or_404(FoundItem, pk=pk)
        if item.reported_by != request.user and request.user.role != 'admin':
            messages.error(request, "Permission denied.")
            return redirect('lost_found:list')
        item.status = 'claimed'
        item.save()
        messages.success(request, "Item marked as claimed/resolved.")
        
    return redirect('lost_found:list')
