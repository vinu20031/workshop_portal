import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from workshops.models import Registration, Workshop

# (title, speaker, category, days from now, hour, duration, venue, seats)
DATA = [
    ("Hands-on Docker for Data Engineers", "Dr. Anita Rao", "workshop", 2, 10, 180, "Lab 3, CS Block", 25),
    ("Prompt Engineering in Practice", "Karthik Menon", "workshop", 3, 14, 120, "Seminar Hall B", 40),
    ("Research Colloquium: Graph Neural Networks", "Prof. S. Iyer", "colloquium", 4, 11, 90, "Auditorium", 120),
    ("Git & GitHub for Teams", "Neha Kapoor", "workshop", 5, 10, 150, "Lab 1, CS Block", 20),
    ("Intro to Vector Databases", "Rahul Verma", "seminar", 6, 15, 60, "Seminar Hall A", 60),
    ("Django Deployment Bootcamp", "Meera Nair", "workshop", 8, 9, 240, "Lab 2, CS Block", 18),
    ("Ethics in Applied AI", "Dr. Farah Khan", "colloquium", 9, 16, 90, "Auditorium", 100),
    ("SQL Performance Tuning", "Vikram Shah", "workshop", 11, 10, 180, "Lab 3, CS Block", 22),
    ("Cloud Cost Optimisation", "Ishita Das", "seminar", 13, 11, 75, "Seminar Hall B", 50),
    ("Building REST APIs with FastAPI", "Arjun Pillai", "workshop", 15, 14, 180, "Lab 1, CS Block", 25),
    ("Academic Writing for Researchers", "Prof. L. Fernandes", "seminar", 17, 10, 120, "Library Hall", 45),
    ("Kubernetes Fundamentals", "Sana Qureshi", "workshop", 20, 9, 240, "Lab 2, CS Block", 16),
    ("Data Visualisation with D3", "Tara Joseph", "workshop", -5, 10, 120, "Lab 3, CS Block", 20),
    ("Competitive Programming Clinic", "Dev Malhotra", "seminar", -12, 15, 90, "Seminar Hall A", 60),
]


class Command(BaseCommand):
    help = "Load demo users and workshops (users: priya / arjun / nisha, password demo12345)"

    def handle(self, *args, **opts):
        if Workshop.objects.exists():
            self.stdout.write("Workshops already exist — skipping seed.")
            return
        users = [User.objects.create_user(n, f"{n}@example.com", "demo12345", first_name=n.title())
                 for n in ("priya", "arjun", "nisha")]
        rng = random.Random(7)
        now = timezone.now()
        for i, (title, speaker, cat, days, hour, dur, venue, seats) in enumerate(DATA):
            start = (now + timedelta(days=days)).astimezone(timezone.get_current_timezone()).replace(
                hour=hour, minute=0, second=0, microsecond=0)
            w = Workshop.objects.create(
                organizer=users[i % 3], title=title, speaker_name=speaker,
                speaker_email=speaker.lower().replace(" ", ".").replace("..", ".") + "@example.edu",
                category=cat, session_date=start, duration_minutes=dur, venue=venue, seat_limit=seats,
                description="Bring your laptop. Prerequisites: basic familiarity with the topic. "
                            "Certificates of participation will be issued.")
            for u in rng.sample(users, k=rng.randint(0, 3)):
                Registration.objects.get_or_create(workshop=w, user=u)
        # make one session nearly full so the "Filling fast" badge is visible
        w = Workshop.objects.get(title__startswith="Git & GitHub")
        w.seat_limit = 3
        w.save()
        self.stdout.write(self.style.SUCCESS(f"Seeded 3 users and {len(DATA)} workshops."))
