from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Workshop

DT_FORMAT = "%Y-%m-%dT%H:%M"


class WorkshopForm(forms.ModelForm):
    class Meta:
        model = Workshop
        fields = ["title", "speaker_name", "speaker_email", "category", "session_date",
                  "duration_minutes", "venue", "seat_limit", "description"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Hands-on Docker for Data Engineers",
                                            "required": True, "minlength": 5, "maxlength": 150}),
            "speaker_name": forms.TextInput(attrs={"placeholder": "e.g. Dr. Anita Rao", "required": True, "minlength": 2}),
            "speaker_email": forms.EmailInput(attrs={"placeholder": "speaker@university.edu", "required": True}),
            "session_date": forms.DateTimeInput(format=DT_FORMAT, attrs={"type": "datetime-local", "required": True}),
            "duration_minutes": forms.NumberInput(attrs={"min": 30, "max": 480, "step": 15}),
            "venue": forms.TextInput(attrs={"placeholder": "e.g. Seminar Hall B, CS Block", "required": True}),
            "seat_limit": forms.NumberInput(attrs={"min": 1, "max": 500}),
            "description": forms.Textarea(attrs={"rows": 4, "maxlength": 1000,
                                                 "placeholder": "What will participants learn? Prerequisites?"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["session_date"].input_formats = [DT_FORMAT, "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M"]

    def clean_title(self):
        t = " ".join(self.cleaned_data["title"].split())
        if len(t) < 5:
            raise forms.ValidationError("Title must be at least 5 characters.")
        return t

    def clean_speaker_name(self):
        s = " ".join(self.cleaned_data["speaker_name"].split())
        if not s:
            raise forms.ValidationError("Speaker name cannot be empty.")
        return s

    def clean_venue(self):
        v = " ".join(self.cleaned_data["venue"].split())
        if not v:
            raise forms.ValidationError("Venue cannot be empty.")
        return v

    def clean_session_date(self):
        d = self.cleaned_data["session_date"]
        # Date rules apply to new workshops and whenever the date is actually changed
        if not self.instance.pk or "session_date" in self.changed_data:
            now = timezone.now()
            if d <= now:
                raise forms.ValidationError("The session must be scheduled in the future.")
            if d > now + timedelta(days=365):
                raise forms.ValidationError("Sessions can be scheduled at most one year ahead.")
        return d

    def clean_seat_limit(self):
        n = self.cleaned_data["seat_limit"]
        if self.instance.pk and n < self.instance.seats_taken:
            raise forms.ValidationError(
                f"{self.instance.seats_taken} seats are already booked — the limit can't go below that.")
        return n

    def clean(self):
        data = super().clean()
        d, dur = data.get("session_date"), data.get("duration_minutes")
        if d and dur:
            start = timezone.localtime(d)
            if (start + timedelta(minutes=dur)).date() != start.date():
                self.add_error("duration_minutes", "The session must finish on the same day it starts (before midnight).")
        return data
