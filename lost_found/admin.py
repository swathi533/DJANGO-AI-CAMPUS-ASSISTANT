from django.contrib import admin
from .models import LostItem, FoundItem

class LostItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'status', 'reported_by', 'date_lost']
    list_filter = ['status', 'category']
    search_fields = ['title', 'description', 'location']

class FoundItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'status', 'reported_by', 'date_found']
    list_filter = ['status', 'category']
    search_fields = ['title', 'description', 'location']

admin.site.register(LostItem, LostItemAdmin)
admin.site.register(FoundItem, FoundItemAdmin)
