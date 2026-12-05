
from flask import Flask, request, jsonify
import secrets
import string

app = Flask(__name__)


@app.route("/generate_password", methods=["POST"])
def generate_password():

    data = request.get_json()

    try:
        length = int(data["length"])

        if length < 1 or length > 16:
            return jsonify({"error": "Password length must be between 1 and 16."}), 400

        characters = ""

        if data.get("uppercase"):
            characters += string.ascii_uppercase

        if data.get("lowercase"):
            characters += string.ascii_lowercase

        if data.get("special"):
            characters += string.punctuation

        if not characters:
            return jsonify({"error": "Select at least one character type."}), 400

        password = "".join(
            secrets.choice(characters) for _ in range(length)
        )

        return jsonify({
            "password": password,
            "length": length
        }), 200

    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Invalid password settings."}), 400


if __name__ == "__main__":
    app.run(port=5005)
