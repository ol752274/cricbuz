from django.urls import path
from . import views

urlpatterns = [
    path("player/",  views.player_stats, name="player-stats"),
    path("players/", views.player_list,  name="player-list"),
]
