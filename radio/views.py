from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render

from .forms import ContactForm, SongForm, SubscribeForm
from .models import Song


@login_required
def song_upload(request):
    if request.method == "POST":
        form = SongForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Трек загружен.")
            return redirect("radio:index")
    else:
        form = SongForm()
    return render(request, "radio/song_upload.html", {"form": form})


def index(request):
    contact_form = ContactForm()
    subscribe_form = SubscribeForm()

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "contact":
            contact_form = ContactForm(request.POST)
            if contact_form.is_valid():
                messages.success(request, "Спасибо! Ваше сообщение отправлено.")
                return redirect("radio:index")
        elif action == "subscribe":
            subscribe_form = SubscribeForm(request.POST)
            if subscribe_form.is_valid():
                messages.success(request, "Готово! Вы подписаны на рассылку.")
                return redirect("radio:index")

    return render(
        request,
        "radio/index.html",
        {
            "contact_form": contact_form,
            "subscribe_form": subscribe_form,
            "song_count": Song.objects.filter(is_active=True).count(),
        },
    )


def songs_api(request):
    songs = Song.objects.filter(is_active=True).order_by("position", "id")
    payload = [
        {
            "id": song.id,
            "title": song.title,
            "artist": song.artist,
            "url": song.audio.url,
            "duration": song.duration,
        }
        for song in songs
    ]
    return JsonResponse({"count": len(payload), "songs": payload})