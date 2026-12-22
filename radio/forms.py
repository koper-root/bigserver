from django import forms

from .models import Song


def _audio_duration_seconds(audio):
    """Возвращает длительность аудиофайла в секундах или None."""
    try:
        from mutagen import File as MutagenFile
    except ImportError:
        return None

    try:
        audio_file = MutagenFile(audio.path, easy=True)
    except Exception:
        return None

    if audio_file is None:
        return None

    info = getattr(audio_file, "info", None)
    length = getattr(info, "length", None)
    if length:
        return int(round(length))
    return None


class SongForm(forms.ModelForm):
    class Meta:
        model = Song
        fields = ("title", "artist", "audio")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["artist"].required = False
        self.fields["artist"].widget.attrs["placeholder"] = "Необязательно"

    def save(self, commit=True):
        song = super().save(commit=False)

        if commit:
            if not song.position:
                last = Song.objects.order_by("-position").first()
                song.position = (last.position if last else 0) + 1

            song.save()

            duration = _audio_duration_seconds(song.audio)
            if duration is not None:
                song.duration = duration
                song.save(update_fields=["duration"])

        return song


class ContactForm(forms.Form):
    name = forms.CharField(
        label="имя",
        max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Как к вам обращаться"}),
    )
    email = forms.EmailField(
        label="email",
        widget=forms.EmailInput(attrs={"placeholder": "you@example.com"}),
    )
    message = forms.CharField(
        label="сообщение",
        widget=forms.Textarea(
            attrs={"rows": 5, "placeholder": "Расскажите, что вы думаете..."}
        ),
    )


class SubscribeForm(forms.Form):
    email = forms.EmailField(
        label="email",
        widget=forms.EmailInput(attrs={"placeholder": "you@example.com"}),
    )