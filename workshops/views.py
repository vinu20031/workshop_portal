from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import WorkshopForm
from .models import Registration, Workshop

PER_PAGE = 5


def with_seats(qs):
    return qs.annotate(taken_count=Count("registrations"))


def catalog(request):
    now = timezone.now()
    when = request.GET.get("when", "upcoming")
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")

    qs = with_seats(Workshop.objects.select_related("organizer", "organizer__profile"))
    if when == "past":
        qs = qs.filter(session_date__lt=now).order_by("-session_date")
    elif when == "all":
        qs = qs.order_by("-session_date")
    else:
        when = "upcoming"
        qs = qs.filter(session_date__gte=now)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(speaker_name__icontains=q) | Q(venue__icontains=q))
    if category in Workshop.Category.values:
        qs = qs.filter(category=category)

    paginator = Paginator(qs, PER_PAGE)
    # get_page() safely handles non-integer, negative, empty and out-of-range values
    page_obj = paginator.get_page(request.GET.get("page"))
    raw = request.GET.get("page")
    if raw and raw != str(page_obj.number):
        messages.info(request, f"Page “{raw}” doesn't exist — showing page {page_obj.number}.")

    params = request.GET.copy()
    params.pop("page", None)
    qstr = params.urlencode()
    upcoming = Workshop.objects.filter(session_date__gte=now)
    return render(request, "workshops/catalog.html", {
        "page_obj": page_obj,
        "page_range": list(paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1)),
        "ellipsis": paginator.ELLIPSIS,
        "qs": qstr + "&" if qstr else "",
        "q": q, "when": when, "category": category,
        "categories": Workshop.Category.choices,
        "next_up": upcoming.order_by("session_date").first(),
        "stats": {"upcoming": upcoming.count(),
                  "speakers": upcoming.values("speaker_name").distinct().count(),
                  "registrations": Registration.objects.filter(workshop__session_date__gte=now).count()},
        "filtered": bool(q or category or when != "upcoming"),
    })


def workshop_detail(request, pk):
    w = get_object_or_404(with_seats(Workshop.objects.select_related("organizer", "organizer__profile")), pk=pk)
    user = request.user
    is_owner = user.is_authenticated and w.organizer_id == user.id
    return render(request, "workshops/workshop_detail.html", {
        "w": w, "is_owner": is_owner,
        "registered": user.is_authenticated and w.registrations.filter(user=user).exists(),
        "attendees": w.registrations.select_related("user", "user__profile") if is_owner else None,
    })


@login_required
def workshop_create(request):
    form = WorkshopForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        w = form.save(commit=False)
        w.organizer = request.user
        w.save()
        messages.success(request, "Proposal published — participants can now reserve seats! 🎟️")
        return redirect(w)
    return render(request, "workshops/workshop_form.html", {"form": form, "heading": "Propose a workshop", "creating": True})


@login_required
def workshop_update(request, pk):
    w = get_object_or_404(Workshop, pk=pk)
    if w.organizer != request.user:
        raise PermissionDenied
    form = WorkshopForm(request.POST or None, instance=w)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Workshop updated.")
        return redirect(w)
    return render(request, "workshops/workshop_form.html", {"form": form, "heading": "Edit workshop", "w": w})


@login_required
def workshop_delete(request, pk):
    w = get_object_or_404(Workshop, pk=pk)
    if w.organizer != request.user:
        raise PermissionDenied
    if request.method == "POST":
        w.delete()
        messages.success(request, "Workshop deleted.")
        return redirect("my_workshops")
    return render(request, "workshops/workshop_confirm_delete.html", {"w": w})


@login_required
@require_POST
def reserve_seat(request, pk):
    with transaction.atomic():
        w = get_object_or_404(Workshop, pk=pk)
        if w.is_past:
            messages.error(request, "This session has already finished.")
        elif w.registrations.filter(user=request.user).exists():
            messages.info(request, "You already have a seat.")
        elif w.is_full:
            messages.error(request, "Sorry — this session is fully booked.")
        else:
            Registration.objects.create(workshop=w, user=request.user)
            messages.success(request, "Seat reserved! See you there 🎟️")
    return redirect(w)


@login_required
@require_POST
def cancel_seat(request, pk):
    w = get_object_or_404(Workshop, pk=pk)
    deleted, _ = Registration.objects.filter(workshop=w, user=request.user).delete()
    messages.info(request, "Your seat was released." if deleted else "You had no seat to cancel.")
    return redirect(w)


@login_required
def my_workshops(request):
    return render(request, "workshops/my_workshops.html", {
        "organised": with_seats(Workshop.objects.filter(organizer=request.user)).select_related("organizer__profile"),
        "joined": Registration.objects.filter(user=request.user).select_related("workshop").order_by("-workshop__session_date"),
    })
