# Calling all microservices via REST API endpoints
# Description: This is a simple notepad application that allows users to create, open, edit, and save text files. 
# It also provides additional features such as sending notifications, converting currency, calculating days remaining until a deadline, 
# searching and filtering document text, and converting timezones. The application interacts with various microservices via 
# REST API endpoints to perform these tasks.


import requests

current_file = None
text = ""
tasks = []  # List to hold tasks for sorting

# -------------------------
# Notepad Functions
# -------------------------

def new_file():
    global current_file, text

    text = ""
    current_file = None

    current_file = input("Enter filename for new document: ")
    print("New document created.")


def open_file():
    global current_file, text

    current_file = input("Enter filename to open: ")

    with open(current_file, "r") as file:
        text = file.read()

    print("File opened successfully.")
    print(text)


def save_file():
    if current_file is None:
        save_as()
        return

    with open(current_file, "w") as file:
        file.write(text)

    print("File saved successfully.")


def save_as():
    global current_file

    current_file = input("Enter filename: ")
    save_file()


def edit_text():
    global text

    print("Enter your text (type SAVE on a new line to finish):")

    lines = []

    while True:
        line = input()

        if line == "SAVE":
            break

        lines.append(line)

    text = "\n".join(lines)


# -------------------------
# Search and Filter API
# -------------------------


SEARCH_URL = "http://127.0.0.1:5003/search_filter"


def call_search_service(records, query="", search_fields=None, filters=None):

    data = {
        "records": records,
        "query": query,
        "filters": filters or {}
    }

    if search_fields is not None:
        data["search_fields"] = search_fields

    response = requests.post(
        SEARCH_URL,
        json=data,
        timeout=5
    )

    response.raise_for_status()

    return response.json()["results"]

def search_document():

    if not text:
        print("There is no document text to search.")
        return

    records = [{"text": line} for line in text.splitlines()]

    query = input("Enter search term: ")

    try:
        results = call_search_service(
            records,
            query=query,
            search_fields=["text"]
        )

        print(f"\nFound {len(results)} matching lines:")

        for result in results:
            print(result["text"])

    except requests.exceptions.RequestException as error:
        print("Unable to connect to search service.")
        print(error)

def filter_document():

    if not text:
        print("There is no document text to filter.")
        return

    records = [{"text": line} for line in text.splitlines()]

    query = input("Enter the exact text of the line to find: ")

    try:
        results = call_search_service(
            records,
            filters={"text": query}
        )

        print(f"\nFound {len(results)} matching lines:")

        for result in results:
            print(result["text"])

    except requests.exceptions.RequestException as error:
        print("Unable to connect to search service.")
        print(error)


# -------------------------
# Notification API
# -------------------------

def api_request_notification():

    notification_type = input("Enter notification type: ")
    recipient = input("Enter recipient: ")
    message = input("Enter message: ")

    data = {
        "notification_type": notification_type,
        "recipient": recipient,
        "message": message
    }

    try:
        response = requests.post(
            "http://localhost:5001/send_notification",
            json=data,
            timeout=5
        )

        api_response(response)

    except requests.exceptions.RequestException as error:
        print("Unable to connect to notification service.")
        print(error)


def api_response(response):

    result = response.json()

    if response.status_code == 200:
        print("\nNotification sent successfully!")
        print(result["notification"])

    else:
        print("\nNotification error:")
        print(result["message"])


# -------------------------
# Currency API
# -------------------------

def currency_request():

    amount = float(input("Enter amount: "))
    from_currency = input("Convert from: ").upper()
    to_currency = input("Convert to: ").upper()

    data = {
        "amount": amount,
        "from_currency": from_currency,
        "to_currency": to_currency
    }

    try:
        response = requests.post(
            "http://localhost:5002/convert",
            json=data,
            timeout=5
        )

        currency_response(response)

    except requests.exceptions.RequestException as error:
        print("Unable to connect to currency service.")
        print(error)

    except ValueError:
        print("Please enter a valid amount.")


def currency_response(response):

    result = response.json()

    if response.status_code == 200:
        print("\nCurrency conversion successful!")
        print(
            f'{result["original_amount"]} '
            f'{result["from_currency"]} = '
            f'{result["converted_amount"]} '
            f'{result["to_currency"]}'
        )

    else:
        print("\nCurrency conversion error:")
        print(result["message"])

# -------------------------
# Deadline API
# -------------------------

def deadline_request():

    deadline = input("Enter deadline (YYYY-MM-DD): ")

    data = {
        "deadline": deadline
    }

    try:
        response = requests.post(
            "http://localhost:5000/calculate",
            json=data,
            timeout=5
        )

        deadline_response(response)

    except requests.exceptions.RequestException as error:
        print("Unable to connect to deadline service.")
        print(error)


def deadline_response(response):

    result = response.json()

    if response.status_code == 200:
        print("\nDeadline calculation successful!")
        print(f'Deadline: {result["deadline"]}')
        print(f'Days remaining: {result["days_remaining"]}')
        print(f'Status: {result["status"]}')

    else:
        print("\nDeadline calculation error:")
        print(result["error"])



# -------------------------
# Timezone API
# -------------------------

def timezone_request():

    date_time = input("Enter date and time (YYYY-MM-DD HH:MM): ")
    from_timezone = input("Convert from timezone: ")
    to_timezone = input("Convert to timezone: ")

    data = {
        "date_time": date_time,
        "from_timezone": from_timezone,
        "to_timezone": to_timezone
    }

    try:
        response = requests.post(
            "http://localhost:5004/convert_timezone",
            json=data,
            timeout=5
        )

        result = response.json()

        if response.status_code == 200:
            print("\nTimezone conversion successful!")
            print(f'Original: {result["original_time"]} ({result["from_timezone"]})')
            print(f'Converted: {result["converted_time"]} ({result["to_timezone"]})')

        else:
            print("\nTimezone conversion error:")
            print(result["error"])

    except requests.exceptions.RequestException as error:
        print("Unable to connect to timezone service.")
        print(error)



# -------------------------
# Password Generator API
# -------------------------

def password_request():

    try:
        length = int(input("Enter password length (1-16): "))

        uppercase = input("Include uppercase? (y/n): ").lower() == "y"
        lowercase = input("Include lowercase? (y/n): ").lower() == "y"
        special = input("Include special characters? (y/n): ").lower() == "y"

        data = {
            "length": length,
            "uppercase": uppercase,
            "lowercase": lowercase,
            "special": special
        }

        response = requests.post(
            "http://localhost:5005/generate_password",
            json=data,
            timeout=5
        )

        result = response.json()

        if response.status_code == 200:
            print("\nPassword generated successfully!")
            print(f'Password: {result["password"]}')
            print(f'Length: {result["length"]}')

        else:
            print("\nPassword generation error:")
            print(result["error"])

    except ValueError:
        print("Please enter a valid password length.")

    except requests.exceptions.RequestException as error:
        print("Unable to connect to password service.")
        print(error)



# -------------------------
# Task Manager
# -------------------------

def add_task():

    name = input("Enter task name: ")
    due_date = input("Enter due date (YYYY-MM-DD): ")
    priority = input("Enter priority (High, Medium, Low): ")

    task = {
        "name": name,
        "due_date": due_date,
        "priority": priority.capitalize()
    }

    tasks.append(task)

    print("Task added successfully!")


def view_tasks():

    if not tasks:
        print("No tasks found.")
        return

    for number, task in enumerate(tasks, start=1):
        print(f"\n{number}. {task['name']}")
        print(f"Due Date: {task['due_date']}")
        print(f"Priority: {task['priority']}")


def sort_tasks():

    if not tasks:
        print("No tasks to sort.")
        return

    sort_by = input("Sort by (due_date or priority): ").lower()

    data = {
        "tasks": tasks,
        "sort_by": sort_by
    }

    try:
        response = requests.post(
            "http://localhost:5007/sort",
            json=data,
            timeout=5
        )

        result = response.json()

        if response.status_code == 200:
            tasks[:] = result["tasks"]
            print("\nTasks sorted successfully!")
            view_tasks()
        else:
            print(result["error"])

    except requests.exceptions.RequestException:
        print("Unable to connect to Task Sorting service.")



# -------------------------
# Main Application
# -------------------------

def main():
    while True:
        print("\n--- My Notepad ---")
        print("1. New")
        print("2. Open")
        print("3. Edit")
        print("4. Save")
        print("5. Save As")
        print("6. Send Notification")
        print("7. Convert Currency")
        print("8. Calculate Days Remaining")
        print("9. Search Document")
        print("10. Filter Document")
        print("11. Convert Timezone")
        print("12. Generate Password")
        print("13. Add Task")
        print("14. View Tasks")
        print("15. Sort Tasks")
        print("16. Exit")

        choice = input("Select an option: ")

        if choice == "1":
            new_file()
        elif choice == "2":
            open_file()
        elif choice == "3":
            edit_text()
        elif choice == "4":
            save_file()
        elif choice == "5":
            save_as()
        elif choice == "6":
            api_request_notification()
        elif choice == "7":
            currency_request()
        elif choice == "8":
            deadline_request()
        elif choice == "9":
            search_document()
        elif choice == "10":
            filter_document()
        elif choice == "11":
            timezone_request()
        elif choice == "12":
            password_request()
        elif choice == "13":
            add_task()
        elif choice == "14":
            view_tasks()
        elif choice == "15":
            sort_tasks()
        elif choice == "16":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()
