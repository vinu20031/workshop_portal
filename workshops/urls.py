from django.urls import path
from . import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("my-workshops/", views.my_workshops, name="my_workshops"),
    path("workshop/new/", views.workshop_create, name="workshop_create"),
    path("workshop/<int:pk>/", views.workshop_detail, name="workshop_detail"),
    path("workshop/<int:pk>/edit/", views.workshop_update, name="workshop_update"),
    path("workshop/<int:pk>/delete/", views.workshop_delete, name="workshop_delete"),
    path("workshop/<int:pk>/reserve/", views.reserve_seat, name="reserve_seat"),
    path("workshop/<int:pk>/cancel/", views.cancel_seat, name="cancel_seat"),
]
