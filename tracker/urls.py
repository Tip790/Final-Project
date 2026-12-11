from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("tracker/", views.my_tracker, name="my_tracker"),
    path("tracker/options/<int:pk>/submit/", views.submit_proof, name="submit_proof"),
    path(
        "tracker/submissions/<int:pk>/withdraw/",
        views.withdraw_submission,
        name="withdraw_submission",
    ),
    path("submissions/<int:pk>/file/", views.submission_file, name="submission_file"),
    path("staff/queue/", views.review_queue, name="review_queue"),
    path("staff/students/", views.student_list, name="student_list"),
    path("staff/students/<int:pk>/credit/", views.add_credit, name="add_credit"),
    path("staff/students/<int:pk>/", views.student_detail, name="student_detail"),
    path(
        "staff/submissions/<int:pk>/approve/",
        views.approve_submission,
        name="approve_submission",
    ),
    path(
        "staff/submissions/<int:pk>/reject/",
        views.reject_submission,
        name="reject_submission",
    ),
    path(
        "staff/submissions/<int:pk>/undo/",
        views.undo_submission,
        name="undo_submission",
    ),
]
