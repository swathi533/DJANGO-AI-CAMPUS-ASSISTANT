from django.contrib import admin
from .models import ChatHistory

class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'message', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['user__username', 'message', 'response']

admin.site.register(ChatHistory, ChatHistoryAdmin)
