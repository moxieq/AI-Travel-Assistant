# Instrukcja uruchomienia AI Travel Assistant

## 1. Wymagania

Do uruchomienia aplikacji potrzebne są:

- Python 3
- Ollama
- Model Qwen 2.5 3B
- Terminal

## 2. Instalacja Ollama

Pobierz i zainstaluj Ollama ze strony:

https://ollama.com/

Następnie pobierz model, wpisując w terminalu:

```bash
ollama pull qwen2.5:3b
```

## 3. Pobranie projektu

Sklonuj repozytorium GitHub:

```bash
git clone https://github.com/moxieq/AI-Travel-Assistant.git
```

Przejdź do folderu projektu:

```bash
cd AI-Travel-Assistant
```

## 4. Przygotowanie środowiska Python

Utwórz środowisko wirtualne:

```bash
python3 -m venv venv
```

Aktywuj środowisko:

```bash
source venv/bin/activate
```

Zainstaluj wymagane biblioteki:

```bash
pip install -r requirements.txt
```

## 5. Uruchomienie Ollama

Upewnij się, że Ollama jest uruchomiona i model Qwen 2.5 3B jest dostępny.

Możesz sprawdzić modele poleceniem:

```bash
ollama list
```

## 6. Uruchomienie aplikacji

W folderze projektu wykonaj:

```bash
python3 app.py
```

## 7. Otworzenie aplikacji

Otwórz przeglądarkę i przejdź pod adres:

http://127.0.0.1:5000

Możesz teraz korzystać z AI Travel Assistant.

## 8. Baza danych

Aplikacja automatycznie tworzy bazę danych SQLite o nazwie:

`travel_assistant.db`

W bazie przechowywane są rozmowy i wiadomości użytkownika.

## 9. Zatrzymanie aplikacji

Aby zatrzymać serwer Flask, użyj skrótu:

`Ctrl + C`

## Informacja

Aplikacja korzysta z lokalnego modelu AI. Do generowania odpowiedzi wymagane jest działające Ollama z pobranym modelem Qwen 2.5 3B.