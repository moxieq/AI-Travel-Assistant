# ✈️ AI Travel Assistant

AI Travel Assistant to aplikacja internetowa umożliwiająca planowanie podróży z wykorzystaniem sztucznej inteligencji.

## Funkcjonalności

- Planowanie wycieczek i wakacji.
- Szacowanie budżetu podróży.
- Porównywanie miast i krajów.
- Tworzenie list rzeczy do spakowania.
- Dopasowywanie propozycji do zainteresowań użytkownika.
- Prowadzenie rozmów z asystentem AI.
- Zapisywanie historii rozmów w bazie SQLite.
- Tworzenie, otwieranie i usuwanie rozmów.

## Technologie

- Python
- Flask
- SQLite
- Ollama
- Qwen 2.5 3B
- HTML
- CSS
- JavaScript

## Struktura projektu

```text
AI-Travel-Assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── INSTRUKCJA.md
├── travel_assistant.db
│
├── static/
│   └── style.css
│
└── templates/
    └── index.html
```

Baza danych `travel_assistant.db` jest tworzona automatycznie przy uruchomieniu aplikacji i nie musi znajdować się w repozytorium.

## Uruchomienie

Szczegółowa instrukcja instalacji i uruchomienia znajduje się w pliku `INSTRUKCJA.md`.

## Model AI

Aplikacja korzysta z lokalnego modelu Qwen 2.5 3B uruchamianego za pomocą Ollama.

Model działa lokalnie, dlatego korzystanie z asystenta nie wymaga płatnego klucza API OpenAI.

## Autorka

Mokhinur Mirakhmatova