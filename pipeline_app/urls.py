from django.urls import path

from . import views

app_name = "pipeline_app"

urlpatterns = [
    path("", views.index, name="index"),
    path("run/<int:pk>/", views.detail, name="detail"),
    path("history/", views.history, name="history"),
]
