from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient_user', 'actor_user', 'verb_summary', 'read_badge', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('recipient__username', 'actor__username', 'verb')
    ordering = ('-created_at',)
    list_per_page = 30
    actions = ['mark_as_read', 'mark_as_unread']

    @admin.display(description='Recipient', ordering='recipient__username')
    def recipient_user(self, obj):
        url = reverse('admin:auth_user_change', args=[obj.recipient.pk])
        return format_html('<a href="{}" style="font-weight: 600; color: #6366f1; text-decoration: none;">👤 {}</a>', url, obj.recipient.username)

    @admin.display(description='Actor', ordering='actor__username')
    def actor_user(self, obj):
        if not obj.actor:
            return 'System'
        url = reverse('admin:auth_user_change', args=[obj.actor.pk])
        return format_html('<a href="{}" style="color: #475569; text-decoration: none;">{}</a>', url, obj.actor.username)

    @admin.display(description='Notification Message')
    def verb_summary(self, obj):
        return obj.verb

    @admin.display(description='Read Status', ordering='is_read')
    def read_badge(self, obj):
        if obj.is_read:
            return format_html('<span style="color: #94a3b8; font-size: 0.75rem;">✓ Read</span>')
        return format_html('<span style="background: #e0e7ff; color: #4338ca; padding: 2px 8px; border-radius: 9999px; font-weight: 700; font-size: 0.75rem;">● Unread</span>')

    @admin.action(description='Mark selected notifications as Read')
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f"{updated} notification(s) marked as read.")

    @admin.action(description='Mark selected notifications as Unread')
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f"{updated} notification(s) marked as unread.")
