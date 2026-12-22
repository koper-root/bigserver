from django.db import models


class Song(models.Model):
    title = models.CharField("название", max_length=120)
    artist = models.CharField("исполнитель", max_length=120, blank=True, default="")
    audio = models.FileField("аудиофайл", upload_to="audio/")
    duration = models.PositiveIntegerField("длительность, сек", default=0)
    is_active = models.BooleanField("в эфире", default=True)
    position = models.PositiveSmallIntegerField("порядок", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = "песня"
        verbose_name_plural = "песни"

    def __str__(self):
        return f"{self.title} — {self.artist}"