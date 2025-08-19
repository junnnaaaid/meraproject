import json

USERS_FILE = "users.json"

def load_users():
    try:
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "Junnnaaaid": {"password": "Junaid@123", "role": "Admin"}
        }

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def create_user(username, password, role):
    users = load_users()
    users[username] = {"password": password, "role": role}
    save_users(users)

def change_password(username, new_password):
    users = load_users()
    if username in users:
        users[username]["password"] = new_password
        save_users(users)
