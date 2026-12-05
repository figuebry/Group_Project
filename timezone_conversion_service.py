
from flask import Flask, request, jsonify
from datetime import datetime
from zoneinfo import ZoneInfo

app = Flask(__name__)


@app.route("/convert_timezone", methods=["POST"])
def convert_timezone():

    data = request.get_json()

    try:
        date_time = datetime.strptime(
            data["date_time"], "%Y-%m-%d %H:%M"
        )

        from_timezone = ZoneInfo(data["from_timezone"])
        to_timezone = ZoneInfo(data["to_timezone"])

        original_time = date_time.replace(tzinfo=from_timezone)
        converted_time = original_time.astimezone(to_timezone)

        return jsonify({
            "original_time": original_time.strftime("%Y-%m-%d %H:%M"),
            "converted_time": converted_time.strftime("%Y-%m-%d %H:%M"),
            "from_timezone": data["from_timezone"],
            "to_timezone": data["to_timezone"]
        }), 200

    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Invalid date or timezone input."}), 400

    except Exception:
        return jsonify({"error": "Unable to convert timezone."}), 400


if __name__ == "__main__":
    app.run(port=5004)