from django.urls import path

from . import views

app_name = "radio"

urlpatterns = [
    path("", views.index, name="index"),
    path("api/songs/", views.songs_api, name="songs-api"),
    path("upload/", views.song_upload, name="song-upload"),
]