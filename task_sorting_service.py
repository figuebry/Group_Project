from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/sort", methods=["POST"])
def sort_tasks():
    data = request.get_json()
    tasks = data.get("tasks", [])
    sort_by = data.get("sort_by", "due_date")

    if sort_by == "due_date":
        tasks.sort(
            key=lambda task: task.get("due_date") or "9999-12-31"
        )

    elif sort_by == "priority":
        priority_order = {
            "High": 0,
            "Medium": 1,
            "Low": 2
        }

        tasks.sort(
            key=lambda task: priority_order.get(
                task.get("priority"), 3
            )
        )

    else:
        return jsonify({"error": "Invalid sorting option"}), 400

    return jsonify({"tasks": tasks})


if __name__ == "__main__":
    app.run(port=5007)