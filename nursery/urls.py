
from django.urls import path

from . import views


app_name = "nursery"


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
]
