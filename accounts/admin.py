from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from .models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Student Profile'
    fk_name = 'user'
    fields = ('college_or_organization', 'city', 'preferred_learning_mode', 'bio', 'profile_image')
    extra = 0


# Re-register UserAdmin to include ProfileInline
admin.site.unregister(User)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'full_name', 'is_staff', 'date_joined', 'last_login')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('-date_joined',)

    @admin.display(description='Full Name', ordering='first_name')
    def full_name(self, obj):
        name = obj.get_full_name()
        return name if name else '—'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        'avatar_and_user',
        'college_or_organization',
        'city',
        'learning_mode_badge',
        'skills_count',
        'created_at',
        'edit_action',
    )
    list_filter = ('preferred_learning_mode', 'city', 'created_at')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'user__email', 'college_or_organization', 'city')
    ordering = ('-created_at',)
    list_per_page = 20

    fieldsets = (
        ('User Association', {
            'fields': ('user', 'profile_image'),
            'description': 'Student linked to standard Django user credentials.'
        }),
        ('Academic & Location Details', {
            'fields': ('college_or_organization', 'city', 'preferred_learning_mode'),
        }),
        ('Bio & Presentation', {
            'fields': ('bio',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(description='Student Profile', ordering='user__username')
    def avatar_and_user(self, obj):
        user_url = reverse('admin:auth_user_change', args=[obj.user.pk])
        name = obj.user.get_full_name() or obj.user.username
        if obj.profile_image:
            img_html = f'<img src="{obj.profile_image.url}" style="width: 32px; height: 32px; border-radius: 50%; object-fit: cover; vertical-align: middle; margin-right: 8px;">'
        else:
            initial = name[0].upper() if name else 'U'
            img_html = f'<span style="display: inline-flex; width: 32px; height: 32px; border-radius: 50%; background: #6366f1; color: white; align-items: center; justify-content: center; font-weight: bold; margin-right: 8px; font-size: 0.85rem;">{initial}</span>'

        return format_html(
            '<div style="display: flex; align-items: center;">'
            '{}'
            '<div>'
            '<strong style="color: #0f172a;"><a href="{}" style="color: #6366f1; text-decoration: none;">{}</a></strong>'
            '<div style="color: #64748b; font-size: 0.75rem;">{}</div>'
            '</div>'
            '</div>',
            format_html(img_html),
            user_url,
            name,
            obj.user.email or f'@{obj.user.username}'
        )

    @admin.display(description='Mode', ordering='preferred_learning_mode')
    def learning_mode_badge(self, obj):
        colors = {
            'Online': '#3b82f6',
            'Offline': '#8b5cf6',
            'Both': '#10b981',
        }
        color = colors.get(obj.preferred_learning_mode, '#64748b')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 6px; font-weight: 600; font-size: 0.75rem;">{}</span>',
            color,
            obj.preferred_learning_mode
        )

    @admin.display(description='Skills (Teach / Learn)')
    def skills_count(self, obj):
        teach_cnt = obj.user_skills.filter(skill_type='TEACH').count()
        learn_cnt = obj.user_skills.filter(skill_type='LEARN').count()
        return format_html(
            '<span style="color: #10b981; font-weight: 600;">{} Teach</span> / '
            '<span style="color: #0ea5e9; font-weight: 600;">{} Learn</span>',
            teach_cnt,
            learn_cnt
        )

    @admin.display(description='Actions')
    def edit_action(self, obj):
        url = reverse('admin:accounts_profile_change', args=[obj.pk])
        return format_html(
            '<a href="{}" style="background-color: #f1f5f9; color: #475569; padding: 4px 10px; border-radius: 6px; text-decoration: none; font-size: 0.75rem; font-weight: 600;">Edit Profile</a>',
            url
        )
