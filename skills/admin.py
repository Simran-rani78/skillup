from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count, Q
from .models import Skill, UserSkill


class UserSkillInline(admin.TabularInline):
    model = UserSkill
    extra = 0
    fields = ('profile', 'skill_type', 'proficiency_level', 'created_at')
    readonly_fields = ('created_at',)
    show_change_link = True
    classes = ('collapse',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'category',
        'teachers_count',
        'learners_count',
        'total_users',
        'created_at',
        'edit_button',
    )
    # Direct inline editing of category from the list table
    list_editable = ('category',)
    list_display_links = ('name',)
    list_filter = ('category', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)
    inlines = [UserSkillInline]
    list_per_page = 20

    fieldsets = (
        ('Skill Details', {
            'fields': ('name', 'category', 'description'),
            'description': 'Edit skill attributes, naming, and category classification.'
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ('created_at',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            _teachers_count=Count('user_skills', filter=Q(user_skills__skill_type='TEACH')),
            _learners_count=Count('user_skills', filter=Q(user_skills__skill_type='LEARN')),
            _total_users=Count('user_skills'),
        )

    @admin.display(description='Teachers', ordering='_teachers_count')
    def teachers_count(self, obj):
        count = getattr(obj, '_teachers_count', 0)
        return format_html(
            '<span class="badge-count-teachers">{}</span>',
            count
        )

    @admin.display(description='Learners', ordering='_learners_count')
    def learners_count(self, obj):
        count = getattr(obj, '_learners_count', 0)
        return format_html(
            '<span class="badge-count-learners">{}</span>',
            count
        )

    @admin.display(description='Total Enrolled', ordering='_total_users')
    def total_users(self, obj):
        count = getattr(obj, '_total_users', 0)
        return format_html(
            '<strong class="badge-count-total">{}</strong>',
            count
        )

    @admin.display(description='Actions')
    def edit_button(self, obj):
        url = reverse('admin:skills_skill_change', args=[obj.pk])
        return format_html(
            '<a href="{}" class="admin-edit-btn">'
            '✏️ Edit Skill</a>',
            url
        )


@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    list_display = (
        'profile_user',
        'skill_badge',
        'skill_type',
        'proficiency_level',
        'created_at',
        'edit_action',
    )
    # Allows fast inline editing of skill type & proficiency directly in the list table
    list_editable = ('skill_type', 'proficiency_level')
    list_display_links = ('profile_user',)
    list_filter = ('skill_type', 'proficiency_level', 'skill__category')
    search_fields = ('profile__user__username', 'profile__user__first_name', 'profile__user__last_name', 'skill__name')
    ordering = ('-created_at',)
    list_per_page = 25

    fieldsets = (
        ('User & Skill Association', {
            'fields': ('profile', 'skill', 'skill_type', 'proficiency_level'),
            'description': 'Modify student skill profile assignments and proficiency levels.'
        }),
        ('Audit Info', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ('created_at',)

    @admin.display(description='Student', ordering='profile__user__username')
    def profile_user(self, obj):
        full_name = obj.profile.user.get_full_name()
        display = full_name if full_name else obj.profile.user.username
        profile_url = reverse('admin:accounts_profile_change', args=[obj.profile.pk])
        return format_html(
            '<a href="{}" class="admin-student-link">'
            '👤 {}</a> <small class="text-muted-admin">(@{})</small>',
            profile_url,
            display,
            obj.profile.user.username
        )

    @admin.display(description='Skill', ordering='skill__name')
    def skill_badge(self, obj):
        skill_url = reverse('admin:skills_skill_change', args=[obj.skill.pk])
        return format_html(
            '<a href="{}" class="admin-skill-link">'
            '🏷️ {}</a> <small class="text-muted-admin">({})</small>',
            skill_url,
            obj.skill.name,
            obj.skill.category
        )

    @admin.display(description='Actions')
    def edit_action(self, obj):
        url = reverse('admin:skills_userskill_change', args=[obj.pk])
        return format_html(
            '<a href="{}" class="admin-edit-btn-secondary">'
            'Edit</a>',
            url
        )
