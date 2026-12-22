(() => {
    "use strict";

    const API_URL = window.RADIO_API || "api/songs/";
    const dialog = document.getElementById("settingsDialog");
    const radio = document.getElementById("songRadio");
    const toggle = document.getElementById("songToggle");
    const songList = document.getElementById("songList");
    const dbCount = document.getElementById("dbCount");
    const modalStatus = document.getElementById("modalStatus");
    const modalClose = document.getElementById("modalClose");
    const modalDone = document.getElementById("modalDone");
    const playBtn = document.getElementById("playBtn");
    const prevBtn = document.getElementById("prevBtn");
    const nextBtn = document.getElementById("nextBtn");
    const trackTitle = document.getElementById("trackTitle");
    const trackArtist = document.getElementById("trackArtist");
    const nowLabel = document.getElementById("nowLabel");
    const player = document.getElementById("player");
    const songCount = document.getElementById("songCount");
    const topForm = document.getElementById("topForm");
    const searchInput = document.getElementById("searchInput");
    const topStatus = document.getElementById("topStatus");
    const miniPlaylist = document.getElementById("miniPlaylist");
    const resultList = document.getElementById("resultList");
    const resultCount = document.getElementById("resultCount");

    const audio = new Audio();
    audio.preload = "metadata";
    document.body.appendChild(audio);

    let playlist = [];
    let currentIndex = -1;
    let enabled = true;

    function pluralSongs(count) {
        const last = count % 10;
        const lastTwo = count % 100;
        if (last === 1 && lastTwo !== 11) {
            return "песня";
        }
        if (last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14)) {
            return "песни";
        }
        return "песен";
    }

    function syncPlayButton() {
        const playing = enabled && !audio.paused && !audio.ended;
        playBtn.dataset.playing = String(playing);
        player.classList.toggle("playing", playing);
        playBtn.setAttribute("aria-label", playing ? "Пауза" : "Воспроизвести");
    }

    function updateNow() {
        if (!enabled) {
            nowLabel.textContent = "Песни выключены";
            trackTitle.textContent = "Песни выключены";
            trackArtist.textContent = "Включите песни в окне настроек";
            syncPlayButton();
            return;
        }

        if (currentIndex >= 0 && playlist[currentIndex]) {
            const song = playlist[currentIndex];
            nowLabel.textContent = "Сейчас в эфире";
            trackTitle.textContent = song.title;
            trackArtist.textContent = song.artist;
        } else if (playlist.length) {
            nowLabel.textContent = "Готово к прослушиванию";
            trackTitle.textContent = "Песни включены";
            trackArtist.textContent = "Нажмите play, чтобы начать";
        } else {
            nowLabel.textContent = "Нет данных";
            trackTitle.textContent = "Песни не загружены";
            trackArtist.textContent = "Проверьте подключение к базе данных";
        }

        syncPlayButton();
    }

    function playAt(index, autoplay = true) {
        if (!playlist.length) {
            modalStatus.textContent = "В базе пока нет песен.";
            return false;
        }

        currentIndex = ((index % playlist.length) + playlist.length) % playlist.length;
        audio.src = playlist[currentIndex].url;

        if (enabled) {
            const song = playlist[currentIndex];
            modalStatus.textContent = `Песни включены. Играет: ${song.title} — ${song.artist}`;
            topStatus.textContent = `Играет: ${song.title} — ${song.artist}`;
        }

        if (autoplay) {
            const attempt = audio.play();
            if (attempt && attempt.catch) {
                attempt.catch(() => {
                    modalStatus.textContent = "Браузер заблокировал автозапуск. Нажмите play.";
                    topStatus.textContent = "Нажмите play, чтобы начать прослушивание.";
                });
            }
        }

        updateNow();
        return true;
    }

    function enableAndPlay() {
        enabled = true;
        toggle.checked = true;

        if (!playlist.length) {
            modalStatus.textContent = "В базе пока нет песен.";
            return;
        }

        const start = currentIndex >= 0 ? currentIndex : 0;
        playAt(start);
        const song = playlist[currentIndex];
        modalStatus.textContent = `Песни включены. Играет: ${song.title} — ${song.artist}`;
        topStatus.textContent = "Песни включены.";
    }

    function disablePlayback() {
        enabled = false;
        toggle.checked = false;
        audio.pause();
        audio.removeAttribute("src");
        audio.load();
        currentIndex = -1;
        modalStatus.textContent = "Песни выключены.";
        topStatus.textContent = "Песни выключены.";
        updateNow();
    }

    function setEnabled(value) {
        enabled = value;
        toggle.checked = value;
    }

    function renderSongList() {
        songList.innerHTML = "";

        if (!playlist.length) {
            const item = document.createElement("li");
            const empty = document.createElement("span");
            empty.className = "hint";
            empty.textContent = "В базе пока нет песен.";
            item.appendChild(empty);
            songList.appendChild(item);
            return;
        }

        playlist.forEach((song, index) => {
            const item = document.createElement("li");
            const button = document.createElement("button");
            const title = document.createElement("span");
            const artist = document.createElement("span");

            button.type = "button";
            button.className = "song-row";
            button.dataset.index = String(index);
            title.textContent = song.title;
            artist.textContent = song.artist;
            button.append(title, artist);

            button.addEventListener("click", () => {
                setEnabled(true);
                playAt(index);
                dialog.close();
                modalStatus.textContent = `Играет: ${song.title} — ${song.artist}`;
                topStatus.textContent = `Играет: ${song.title} — ${song.artist}`;
            });

            item.appendChild(button);
            songList.appendChild(item);
        });
    }

    function renderResults(query) {
        const term = query.trim().toLowerCase();
        const filtered = term
            ? playlist.filter((song) => `${song.title} ${song.artist}`.toLowerCase().includes(term))
            : playlist;

        resultList.innerHTML = "";
        resultCount.textContent = String(filtered.length);
        miniPlaylist.hidden = false;

        if (!filtered.length) {
            topStatus.textContent = term ? "Ничего не найдено." : "Введите запрос для поиска.";
            return;
        }

        filtered.slice(0, 8).forEach((song) => {
            const item = document.createElement("li");
            const button = document.createElement("button");
            const title = document.createElement("span");
            const artist = document.createElement("span");

            button.type = "button";
            button.className = "result-item";
            title.textContent = `${song.title} — ${song.artist}`;
            artist.textContent = song.artist;
            button.append(title, artist);

            button.addEventListener("click", () => {
                setEnabled(true);
                const index = playlist.indexOf(song);
                playAt(index);
                topStatus.textContent = `Играет: ${song.title} — ${song.artist}`;
            });

            item.appendChild(button);
            resultList.appendChild(item);
        });

        if (!enabled) {
            topStatus.textContent = `Найдено: ${filtered.length}. Включите песни, чтобы играть.`;
            return;
        }

        const index = playlist.indexOf(filtered[0]);
        playAt(index);
        topStatus.textContent = `Играет: ${filtered[0].title} — ${filtered[0].artist}`;
    }

    async function fetchSongs() {
        try {
            const response = await fetch(API_URL, { headers: { Accept: "application/json" } });
            if (!response.ok) {
                throw new Error("Request failed");
            }
            const data = await response.json();
            return Array.isArray(data.songs) ? data.songs : [];
        } catch (error) {
            playlist = [];
            topStatus.textContent = "Не удалось загрузить песни из базы данных.";
            modalStatus.textContent = "Не удалось загрузить песни из базы данных.";
            return [];
        }
    }

    async function loadSongs() {
        playlist = await fetchSongs();
        songCount.textContent = `${playlist.length} ${pluralSongs(playlist.length)} в базе`;
        dbCount.textContent = playlist.length ? `${playlist.length} шт.` : "пусто";
        renderSongList();
        updateNow();
    }

    radio.addEventListener("click", () => {
        toggle.checked = enabled;
        modalStatus.textContent = enabled
            ? (currentIndex >= 0 && !audio.paused
                ? "Песни включены. Идёт прослушивание."
                : "Песни включены. Нажмите play, чтобы начать.")
            : "Песни выключены.";
        renderSongList();

        if (typeof dialog.showModal === "function") {
            dialog.showModal();
        } else {
            dialog.setAttribute("open", "");
        }
    });

    radio.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            radio.click();
        }
    });

    toggle.addEventListener("change", () => {
        if (toggle.checked) {
            enableAndPlay();
        } else {
            disablePlayback();
        }
    });

    playBtn.addEventListener("click", () => {
        if (!enabled) {
            enableAndPlay();
            return;
        }

        if (audio.paused) {
            if (currentIndex >= 0 && audio.src) {
                const attempt = audio.play();
                if (attempt && attempt.catch) {
                    attempt.catch(() => {
                        topStatus.textContent = "Не удалось воспроизвести трек.";
                        modalStatus.textContent = "Не удалось воспроизвести трек.";
                    });
                }
            } else {
                playAt(0);
            }
        } else {
            audio.pause();
        }

        updateNow();
    });

    prevBtn.addEventListener("click", () => {
        if (!enabled) {
            setEnabled(true);
            toggle.checked = true;
        }
        if (playlist.length) {
            playAt(currentIndex < 0 ? 0 : currentIndex - 1);
            topStatus.textContent = enabled ? "Песни переключены." : "Песни включены.";
        }
    });

    nextBtn.addEventListener("click", () => {
        if (!enabled) {
            setEnabled(true);
            toggle.checked = true;
        }
        if (playlist.length) {
            playAt(currentIndex < 0 ? 0 : currentIndex + 1);
            topStatus.textContent = enabled ? "Песни переключены." : "Песни включены.";
        }
    });

    topForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        playlist = await fetchSongs();
        renderResults(searchInput.value);
    });

    modalClose.addEventListener("click", () => dialog.close());
    modalDone.addEventListener("click", () => dialog.close());

    audio.addEventListener("play", updateNow);
    audio.addEventListener("playing", () => {
        if (!enabled) {
            return;
        }
        const song = playlist[currentIndex];
        if (song) {
            modalStatus.textContent = `Песни включены. Играет: ${song.title} — ${song.artist}`;
            topStatus.textContent = `Играет: ${song.title} — ${song.artist}`;
        }
        updateNow();
    });
    audio.addEventListener("pause", updateNow);

    audio.addEventListener("ended", () => {
        if (playlist.length) {
            playAt(currentIndex + 1);
        }
    });

    audio.addEventListener("error", () => {
        if (audio.src) {
            modalStatus.textContent = "Не удалось воспроизвести трек.";
        }
    });

    loadSongs();
})();