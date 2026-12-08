from django.contrib import admin

from .models import SiteRequest


@admin.register(SiteRequest)
class SiteRequestAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'service', 'created_at')
    list_filter = ('service', 'created_at')
    search_fields = ('full_name', 'email', 'message')
    readonly_fields = ('created_at',)
