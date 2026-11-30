from django.contrib import admin
from .models import Registration, Workshop


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = ("title", "speaker_name", "session_date", "venue", "seat_limit", "organizer")
    list_filter = ("category", "session_date")
    search_fields = ("title", "speaker_name", "venue")


admin.site.register(Registration)
