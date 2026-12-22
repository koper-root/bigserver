from django.contrib import admin
from django.utils.html import format_html

from .models import Song


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "duration", "is_active", "position", "audio_link")
    list_filter = ("is_active",)
    search_fields = ("title", "artist")
    readonly_fields = ("created_at", "audio_link")

    def audio_link(self, obj):
        if obj.audio:
            return format_html('<a href="{}" target="_blank">{}</a>', obj.audio.url, obj.audio.name)
        return "—"
    audio_link.short_description = "Аудиофайл"