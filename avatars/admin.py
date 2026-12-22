from django.contrib import admin

from .models import AvatarProfile, AvatarStyle, WardrobeItem


@admin.register(AvatarProfile)
class AvatarProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "updated_at"]
    search_fields = ["user__username"]
    raw_id_fields = ["user"]


@admin.register(AvatarStyle)
class AvatarStyleAdmin(admin.ModelAdmin):
    list_display = ["user", "context", "updated_at"]
    list_filter = ["context"]
    search_fields = ["user__username"]
    raw_id_fields = ["user"]


@admin.register(WardrobeItem)
class WardrobeItemAdmin(admin.ModelAdmin):
    list_display = ["user", "code", "acquired_via", "acquired_at"]
    list_filter = ["acquired_via"]
    search_fields = ["user__username", "code"]
    raw_id_fields = ["user"]
