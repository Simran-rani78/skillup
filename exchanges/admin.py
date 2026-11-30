from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import SkillExchangeRequest, Feedback


class FeedbackInline(admin.StackedInline):
    model = Feedback
    extra = 0
    readonly_fields = ('created_at',)
    classes = ('collapse',)


@admin.register(SkillExchangeRequest)
class SkillExchangeRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'sender_link',
        'receiver_link',
        'skill_offered',
        'skill_requested',
        'status_badge',
        'status',
        'created_at',
        'edit_action',
    )
    list_editable = ('status',)  # Allows fast status adjustments directly in the table
    list_display_links = ('id', 'edit_action')
    list_filter = ('status', 'created_at', 'updated_at')
    search_fields = (
        'sender__username',
        'sender__first_name',
        'receiver__username',
        'receiver__first_name',
        'skill_offered__name',
        'skill_requested__name',
        'message',
    )
    date_hierarchy = 'created_at'
    ordering = ('-updated_at',)
    inlines = [FeedbackInline]
    list_per_page = 20

    fieldsets = (
        ('Exchange Participants', {
            'fields': ('sender', 'receiver'),
        }),
        ('Skills Involved', {
            'fields': ('skill_offered', 'skill_requested'),
        }),
        ('Status & Communication', {
            'fields': ('status', 'message'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(description='Sender', ordering='sender__username')
    def sender_link(self, obj):
        url = reverse('admin:auth_user_change', args=[obj.sender.pk])
        return format_html(
            '<a href="{}" style="font-weight: 600; color: #6366f1; text-decoration: none;">👤 {}</a>',
            url,
            obj.sender.get_full_name() or obj.sender.username
        )

    @admin.display(description='Receiver', ordering='receiver__username')
    def receiver_link(self, obj):
        url = reverse('admin:auth_user_change', args=[obj.receiver.pk])
        return format_html(
            '<a href="{}" style="font-weight: 600; color: #0284c7; text-decoration: none;">👤 {}</a>',
            url,
            obj.receiver.get_full_name() or obj.receiver.username
        )

    @admin.display(description='Status Badge', ordering='status')
    def status_badge(self, obj):
        colors = {
            'PENDING': ('#fef3c7', '#d97706', '⏳ Pending'),
            'ACCEPTED': ('#dbeafe', '#2563eb', '🤝 Accepted'),
            'REJECTED': ('#fee2e2', '#dc2626', '❌ Rejected'),
            'COMPLETED': ('#d1fae5', '#059669', '✅ Completed'),
            'CANCELLED': ('#f1f5f9', '#64748b', '🚫 Cancelled'),
        }
        bg, fg, label = colors.get(obj.status, ('#f1f5f9', '#64748b', obj.status))
        return format_html(
            '<span style="background-color: {}; color: {}; padding: 4px 10px; border-radius: 9999px; '
            'font-weight: 700; font-size: 0.75rem; display: inline-block;">{}</span>',
            bg, fg, label
        )

    @admin.display(description='Actions')
    def edit_action(self, obj):
        url = reverse('admin:exchanges_skillexchangerequest_change', args=[obj.pk])
        return format_html(
            '<a href="{}" style="background-color: #f1f5f9; color: #475569; padding: 4px 10px; '
            'border-radius: 6px; text-decoration: none; font-size: 0.75rem; font-weight: 600;">Edit</a>',
            url
        )


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'exchange_request', 'reviewer', 'stars_display', 'comment_short', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('reviewer__username', 'comment')
    ordering = ('-created_at',)
    list_per_page = 25

    @admin.display(description='Rating', ordering='rating')
    def stars_display(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #f59e0b; font-size: 1rem; letter-spacing: 2px;">{}</span> '
            '<small style="font-weight: 700; color: #475569;">({}/5)</small>',
            stars,
            obj.rating
        )

    @admin.display(description='Comment')
    def comment_short(self, obj):
        if not obj.comment:
            return '—'
        return obj.comment[:60] + ('...' if len(obj.comment) > 60 else '')
