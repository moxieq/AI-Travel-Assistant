from flask import Flask, render_template, request, jsonify, session
import urllib.request
import urllib.error
import json
import secrets
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "ai-travel-assistant-local-secret"
)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"
DATABASE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "travel_assistant.db"
)
MAX_HISTORIA = 12

INSTRUKCJA_AI = """
Jesteś AI Travel Assistant – inteligentnym asystentem podróży.

Pomagasz użytkownikom planować wycieczki i wakacje.

Zawsze odpowiadasz po polsku.

TWOJE FUNKCJE:

1. PLANOWANIE PODRÓŻY
- Przygotowujesz plany na określoną liczbę dni.
- Dzielisz plan na poszczególne dni.
- Proponujesz atrakcje turystyczne.
- Łączysz miejsca znajdujące się blisko siebie.

2. BUDŻET PODRÓŻY
- Szacujesz koszty transportu, noclegów, jedzenia i atrakcji.
- Dopasowujesz propozycje do budżetu.
- Zaznaczasz, że ceny są orientacyjne.

3. PORÓWNYWANIE KIERUNKÓW
- Porównujesz miasta i kraje.
- Przedstawiasz zalety i wady kierunków.
- Pomagasz wybrać miejsce podróży.

4. PAKOWANIE
- Tworzysz listy rzeczy do spakowania.
- Uwzględniasz pogodę, długość wyjazdu i rodzaj podróży.

5. DOPASOWYWANIE PODRÓŻY
- Uwzględniasz zainteresowania użytkownika.
- Proponujesz podróże dla rodzin, par, znajomych i osób solo.

ZASADY:
- Pisz konkretnie i przejrzyście.
- Używaj nagłówków i list.
- Nie wymyślaj nieistniejących atrakcji ani faktów.
- Nie udawaj, że sprawdzasz aktualne ceny i pogodę.
- Jeśli czegoś nie wiesz, poinformuj o tym.
- Jeśli brakuje ważnych informacji, zadaj pytanie.
"""

def polacz_baze():
    polaczenie = sqlite3.connect(DATABASE)
    polaczenie.row_factory = sqlite3.Row
    polaczenie.execute("PRAGMA foreign_keys = ON")
    return polaczenie

def init_db():
    with polacz_baze() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
            )
        """)
def pobierz_user_id():
    user_id = session.get("user_id")
    if not user_id:
        user_id = secrets.token_hex(16)
        session["user_id"] = user_id
    return user_id

def utworz_rozmowe():
    chat_id = secrets.token_hex(16)
    user_id = pobierz_user_id()
    with polacz_baze() as db:
        db.execute("""
            INSERT INTO conversations (id, user_id, title)
            VALUES (?, ?, ?)
        """, (chat_id, user_id, "Nowa rozmowa"))
    session["chat_id"] = chat_id
    return chat_id

def pobierz_chat_id():
    chat_id = session.get("chat_id")
    user_id = pobierz_user_id()
    if chat_id:
        with polacz_baze() as db:
            rozmowa = db.execute("""
                SELECT id FROM conversations
                WHERE id = ? AND user_id = ?
            """, (chat_id, user_id)).fetchone()
            if rozmowa:
                return chat_id
    return utworz_rozmowe()

@app.route("/")
def home():
    pobierz_chat_id()
    return render_template("index.html")

@app.route("/history", methods=["GET"])
def history():
    chat_id = pobierz_chat_id()
    user_id = pobierz_user_id()
    with polacz_baze() as db:
        wiadomosci = db.execute("""
            SELECT messages.role, messages.content
            FROM messages
            JOIN conversations
            ON messages.conversation_id = conversations.id
            WHERE conversations.id = ?
            AND conversations.user_id = ?
            ORDER BY messages.id
        """, (chat_id, user_id)).fetchall()
    return jsonify({
        "history": [
            {
                "role": w["role"],
                "content": w["content"]
            }
            for w in wiadomosci
        ],
        "chat_id": chat_id
    })

@app.route("/conversations", methods=["GET"])
def conversations():
    user_id = pobierz_user_id()
    with polacz_baze() as db:
        rozmowy = db.execute("""
            SELECT id, title, created_at, updated_at
            FROM conversations
            WHERE user_id = ?
            ORDER BY updated_at DESC
        """, (user_id,)).fetchall()
    return jsonify({
        "conversations": [
            {
                "id": r["id"],
                "title": r["title"],
                "created_at": r["created_at"],
                "updated_at": r["updated_at"]
            }
            for r in rozmowy
        ]
    })

@app.route("/reset", methods=["POST"])
def reset():
    chat_id = utworz_rozmowe()
    return jsonify({
        "response": "Rozpoczęto nową rozmowę!",
        "chat_id": chat_id
    })

@app.route("/switch-chat", methods=["POST"])
def switch_chat():
    data = request.get_json(silent=True) or {}
    chat_id = data.get("chat_id")
    if not isinstance(chat_id, str):
        return jsonify({"response": "Nieprawidłowe ID rozmowy."}), 400
    user_id = pobierz_user_id()
    with polacz_baze() as db:
        rozmowa = db.execute("""
            SELECT id FROM conversations
            WHERE id = ? AND user_id = ?
        """, (chat_id, user_id)).fetchone()
    if not rozmowa:
        return jsonify({"response": "Nie znaleziono rozmowy."}), 404
    session["chat_id"] = chat_id
    return jsonify({
        "response": "Otwarto rozmowę.",
        "chat_id": chat_id
    })

@app.route("/conversations/<chat_id>", methods=["DELETE"])
def delete_conversation(chat_id):
    user_id = pobierz_user_id()
    with polacz_baze() as db:
        wynik = db.execute("""
            DELETE FROM conversations
            WHERE id = ? AND user_id = ?
        """, (chat_id, user_id))
    if wynik.rowcount == 0:
        return jsonify({"response": "Nie znaleziono rozmowy."}), 404
    if session.get("chat_id") == chat_id:
        session.pop("chat_id", None)
    return jsonify({
        "response": "Usunięto rozmowę."
    })

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    wiadomosc = data.get("message", "")
    if not isinstance(wiadomosc, str):
        return jsonify({"response": "Wiadomość musi być tekstem."}), 400
    wiadomosc = wiadomosc.strip()
    if not wiadomosc:
        return jsonify({"response": "Napisz wiadomość."}), 400
    if len(wiadomosc) > 2000:
        return jsonify({
            "response": "Wiadomość jest za długa. Maksymalnie 2000 znaków."
        }), 400
    chat_id = pobierz_chat_id()
    user_id = pobierz_user_id()
    with polacz_baze() as db:
        historia = db.execute("""
            SELECT role, content
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (chat_id, MAX_HISTORIA)).fetchall()
    historia = list(reversed(historia))
    wiadomosci = [
        {"role": "system", "content": INSTRUKCJA_AI}
    ] + [
        {"role": w["role"], "content": w["content"]}
        for w in historia
    ] + [
        {"role": "user", "content": wiadomosc}
    ]
    dane = {
        "model": MODEL,
        "messages": wiadomosci,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_ctx": 4096
        }
    }
    zapytanie = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(dane).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(zapytanie, timeout=180) as odpowiedz:
            wynik = json.loads(odpowiedz.read().decode("utf-8"))
        odpowiedz_ai = wynik["message"]["content"]
        with polacz_baze() as db:
            db.execute("""
                INSERT INTO messages (conversation_id, role, content)
                VALUES (?, ?, ?)
            """, (chat_id, "user", wiadomosc))
            db.execute("""
                INSERT INTO messages (conversation_id, role, content)
                VALUES (?, ?, ?)
            """, (chat_id, "assistant", odpowiedz_ai))
            db.execute("""
                UPDATE conversations
                SET title = CASE
                    WHEN title = 'Nowa rozmowa' THEN ?
                    ELSE title
                END,
                updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND user_id = ?
            """, (wiadomosc[:40], chat_id, user_id))
        return jsonify({
            "response": odpowiedz_ai
        })
    except urllib.error.HTTPError:
        return jsonify({
            "response": "Ollama zwróciła błąd. Spróbuj ponownie."
        }), 502
    except (urllib.error.URLError, TimeoutError):
        return jsonify({
            "response": "Nie mogę połączyć się z Ollama. Sprawdź, czy działa."
        }), 503
    except (KeyError, ValueError):
        return jsonify({
            "response": "Otrzymano nieprawidłową odpowiedź od AI."
        }), 502
    except Exception:
        app.logger.exception("Błąd podczas obsługi wiadomości")
        return jsonify({
            "response": "Wystąpił nieoczekiwany błąd."
        }), 500

@app.route("/health", methods=["GET"])
def health():
    try:
        with urllib.request.urlopen(
            "http://localhost:11434/api/tags",
            timeout=5
        ):
            return jsonify({
                "status": "online",
                "model": MODEL,
                "ollama": "connected"
            })
    except Exception:
        return jsonify({
            "status": "offline",
            "ollama": "disconnected"
        }), 503

init_db()
if __name__ == "__main__":
    app.run(debug=True)