import io
import math
import random
import wave
from array import array

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from radio.models import Song

SR = 22050

SONGS = [
    {
        "title": "Neon Sunrise",
        "artist": "Aurora Waves",
        "duration": 28,
        "progression": [[57, 60, 64], [53, 57, 60], [55, 59, 62], [50, 53, 57]],
    },
    {
        "title": "Midline",
        "artist": "North Signal",
        "duration": 26,
        "progression": [[53, 57, 60], [55, 59, 62], [57, 60, 64], [50, 53, 57]],
    },
    {
        "title": "Paper Skies",
        "artist": "Ember & Glass",
        "duration": 30,
        "progression": [[55, 59, 62], [60, 64, 67], [57, 60, 64], [53, 57, 60]],
    },
    {
        "title": "Deep Current",
        "artist": "Blue Meridian",
        "duration": 27,
        "progression": [[50, 53, 57], [55, 59, 62], [53, 57, 60], [57, 60, 64]],
    },
    {
        "title": "Golden Hour",
        "artist": "Solstice Club",
        "duration": 29,
        "progression": [[57, 62, 64], [53, 58, 60], [55, 59, 62], [60, 64, 67]],
    },
    {
        "title": "Static Bloom",
        "artist": "Vale Nine",
        "duration": 25,
        "progression": [[52, 56, 59], [55, 59, 62], [53, 57, 60], [58, 62, 65]],
    },
    {
        "title": "Night Ferry",
        "artist": "Lumen Road",
        "duration": 31,
        "progression": [[57, 60, 64], [55, 59, 62], [53, 57, 60], [50, 53, 57]],
    },
    {
        "title": "Almost Summer",
        "artist": "Coastline Kids",
        "duration": 24,
        "progression": [[57, 62, 64], [60, 64, 67], [55, 59, 62], [53, 58, 60]],
    },
]


def _freq(midi):
    return 440 * (2 ** ((midi - 69) / 12))


def _render(seconds, progression, seed):
    rng = random.Random(seed)
    total = int(SR * seconds)
    samples = [0.0] * total
    bars = int(seconds // 4) + 1

    for bar in range(bars):
        chord = progression[bar % len(progression)]
        start = bar * 4 * SR
        end = min(total, start + 4 * SR)
        for midi in chord:
            freq = _freq(midi)
            for i in range(start, end):
                local = i / SR - bar * 4
                env = min(1.0, local / 1.2) * min(1.0, (end - i) / SR / 1.2)
                samples[i] += 0.035 * math.sin(2 * math.pi * freq * (i / SR)) * env

    step = 0.45
    scale = [69, 72, 76, 79, 81, 84]
    index = 0
    while index * step < seconds:
        t = index * step
        chord = progression[int(t // 4) % len(progression)]
        midi = rng.choice(chord) + 12 if index % 2 == 0 else rng.choice(scale)
        freq = _freq(midi)
        dur = min(step * 2.0, seconds - t)
        start_i = int(t * SR)
        end_i = min(total, int((t + dur) * SR))
        amp = 0.09 if index % 2 == 0 else 0.055
        for i in range(start_i, end_i):
            local = (i - start_i) / SR
            env = math.exp(-local * 3.2) * min(1.0, local / 0.01)
            samples[i] += amp * (
                math.sin(2 * math.pi * freq * local)
                + 0.25 * math.sin(2 * math.pi * 2 * freq * local)
            ) * env
        index += 1

    for bar in range(bars):
        t = bar * 2
        if t >= seconds:
            break
        root = progression[bar % len(progression)][0] - 24
        freq = _freq(root)
        start_i = int(t * SR)
        end_i = min(total, int((t + 1.8) * SR))
        for i in range(start_i, end_i):
            local = (i - start_i) / SR
            env = math.exp(-local * 2.0) * min(1.0, local / 0.005)
            samples[i] += 0.11 * math.sin(2 * math.pi * freq * local) * env

    peak = max(abs(value) for value in samples) or 1.0
    gain = 0.72 / peak
    return array(
        "h",
        (
            int(max(-1.0, min(1.0, value * gain)) * 32767)
            for value in samples
        ),
    )


def _wav_bytes(frames):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SR)
        wav.writeframes(frames.tobytes())
    return buffer.getvalue()


class Command(BaseCommand):
    help = "Создаёт песни и аудиофайлы для радио."

    def handle(self, *args, **options):
        created = 0

        for position, song_data in enumerate(SONGS, start=1):
            song, was_created = Song.objects.get_or_create(
                title=song_data["title"],
                defaults={
                    "artist": song_data["artist"],
                    "duration": song_data["duration"],
                    "is_active": True,
                    "position": position,
                },
            )

            if was_created or not default_storage.exists(song.audio.name):
                frames = _render(
                    song_data["duration"],
                    song_data["progression"],
                    seed=position * 7919 + len(song_data["title"]),
                )
                filename = f"{position:02d}-{slugify(song_data['title'])}.wav"
                song.audio.save(filename, ContentFile(_wav_bytes(frames)), save=True)
                song.duration = int(round(len(frames) / SR))
                song.save(update_fields=["duration", "audio"])

            if was_created:
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово: {Song.objects.count()} песен в базе "
                f"({created} создано, аудио в media/audio)."
            )
        )