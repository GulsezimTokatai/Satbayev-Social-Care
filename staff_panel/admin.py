from django.contrib import admin
from .models import Application, StudentStatusRegistry, StaffNote, Campaign

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'social_status_type', 'status', 'submitted_at')
    list_filter = ('status', 'social_status_type', 'submitted_at')
    search_fields = ('student__username', 'social_status_type')

@admin.register(StudentStatusRegistry)
class StudentStatusRegistryAdmin(admin.ModelAdmin):
    list_display = ('student', 'social_status_type', 'confirmed_at', 'campaign_name')
    search_fields = ('student__username', 'social_status_type')

@admin.register(StaffNote)
class StaffNoteAdmin(admin.ModelAdmin):
    list_display = ('application', 'staff', 'created_at')

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_open')
    list_filter = ('is_open',)