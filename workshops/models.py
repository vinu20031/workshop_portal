from datetime import timedelta

from django.conf import settings
from django.core.validators import MaxValueValidator, MinLengthValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Workshop(models.Model):
    class Category(models.TextChoices):
        WORKSHOP = "workshop", "Hands-on workshop"
        COLLOQUIUM = "colloquium", "Research colloquium"
        SEMINAR = "seminar", "Seminar"

    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workshops")
    title = models.CharField(max_length=150, validators=[MinLengthValidator(5)])
    speaker_name = models.CharField(max_length=100, validators=[MinLengthValidator(2)])
    speaker_email = models.EmailField()
    category = models.CharField(max_length=12, choices=Category.choices, default=Category.WORKSHOP)
    session_date = models.DateTimeField("Session date & time")
    duration_minutes = models.PositiveSmallIntegerField(
        "Duration (minutes)", default=120, validators=[MinValueValidator(30), MaxValueValidator(480)])
    venue = models.CharField(max_length=120)
    seat_limit = models.PositiveSmallIntegerField(
        "Seat limit", default=30, validators=[MinValueValidator(1), MaxValueValidator(500)])
    description = models.TextField(max_length=1000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["session_date", "id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("workshop_detail", args=[self.pk])

    # ---- derived data used by the templates ----
    @property
    def end_time(self):
        return self.session_date + timedelta(minutes=self.duration_minutes)

    @property
    def duration_display(self):
        h, m = divmod(self.duration_minutes, 60)
        return f"{h} h {m} min" if h and m else (f"{h} h" if h else f"{m} min")

    @property
    def seats_taken(self):
        # uses the annotated value when the queryset provided one (avoids N+1 queries)
        return self.taken_count if hasattr(self, "taken_count") else self.registrations.count()

    @property
    def seats_left(self):
        return max(self.seat_limit - self.seats_taken, 0)

    @property
    def is_full(self):
        return self.seats_left == 0

    @property
    def fill_percent(self):
        return min(100, round(self.seats_taken * 100 / self.seat_limit))

    @property
    def is_past(self):
        return self.end_time < timezone.now()

    @property
    def state(self):
        now = timezone.now()
        if self.end_time < now:
            return "completed"
        if self.session_date <= now:
            return "live"
        if self.is_full:
            return "full"
        if self.seats_left <= max(3, self.seat_limit // 5):
            return "few"
        return "open"

    @property
    def state_label(self):
        return {"completed": "Completed", "live": "Happening now", "full": "Fully booked",
                "few": "Filling fast", "open": "Seats open"}[self.state]


class Registration(models.Model):
    workshop = models.ForeignKey(Workshop, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="registrations")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("workshop", "user")
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.user} → {self.workshop}"
