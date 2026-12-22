from django import forms

from .models import Song


class SongForm(forms.ModelForm):
    class Meta:
        model = Song
        fields = ("title", "artist", "audio", "duration", "is_active", "position")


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