from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("tracker/", views.my_tracker, name="my_tracker"),
    path("staff/queue/", views.review_queue, name="review_queue"),
]
