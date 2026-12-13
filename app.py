
from flask import Flask, render_template, request, jsonify
import urllib.request
import urllib.error
import json

app = Flask(__name__)

historia = []

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    global historia

    data = request.get_json(silent=True) or {}
    wiadomosc = data.get("message", "").strip()

    if not wiadomosc:
        return jsonify({
            "response": "Napisz wiadomość, zanim wyślesz."
        }), 400

    historia.append({
        "role": "user",
        "content": wiadomosc
    })

    dane = {
        "model": "qwen2.5:3b",
        "messages": [
            {
                "role": "system",
                "content": (
                    "Jesteś AI Travel Assistant – inteligentnym "
                    "asystentem podróży. Pomagasz użytkownikom "
                    "planować wycieczki i wakacje. "
                    "Odpowiadasz zawsze po polsku. "
                    "Proponujesz atrakcje turystyczne, restauracje, "
                    "hotele i plany zwiedzania. "
                    "Uwzględniasz budżet, liczbę dni, termin podróży "
                    "i zainteresowania użytkownika. "
                    "Dzielisz plany podróży na poszczególne dni. "
                    "Odpowiadasz przejrzyście i konkretnie. "
                    "Nie wymyślaj nieistniejących miejsc ani faktów. "
                    "Jeżeli nie znasz odpowiedzi, poinformuj o tym."
                )
            }
        ] + historia,
        "stream": False
    }

    zapytanie = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(dane).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(zapytanie, timeout=180) as odpowiedz:
            wynik = json.loads(odpowiedz.read().decode("utf-8"))

        odpowiedz_ai = wynik["message"]["content"]

        historia.append({
            "role": "assistant",
            "content": odpowiedz_ai
        })

        return jsonify({
            "response": odpowiedz_ai
        })

    except urllib.error.URLError:
        historia.pop()

        return jsonify({
            "response": "Nie mogę połączyć się z Ollama. Sprawdź, czy program jest uruchomiony."
        }), 503

    except Exception:
        historia.pop()

        return jsonify({
            "response": "Wystąpił błąd podczas generowania odpowiedzi."
        }), 500


@app.route("/reset", methods=["POST"])
def reset():
    global historia
    historia = []

    return jsonify({
        "response": "Historia rozmowy została wyczyszczona."
    })


if __name__ == "__main__":
    app.run(debug=True)
