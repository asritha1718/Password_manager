from flask import Flask, render_template, request, redirect, url_for, flash
import os
import json
from cryptography.fernet import Fernet

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a secure random key for production

# Key handling
def load_key():
    if not os.path.exists("key.key"):
        key = Fernet.generate_key()
        with open("key.key", "wb") as key_file:
            key_file.write(key)
    else:
        with open("key.key", "rb") as key_file:
            key = key_file.read()
    return key

key = load_key()
cipher = Fernet(key)

# Save password
def save_password(service, password):
    encrypted_password = cipher.encrypt(password.encode())
    if not os.path.exists("passwords.json"):
        data = {}
    else:
        with open("passwords.json", "r") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = {}
    data[service] = encrypted_password.decode()
    with open("passwords.json", "w") as f:
        json.dump(data, f, indent=4)

# Load password
def load_password(service):
    if not os.path.exists("passwords.json"):
        return None
    with open("passwords.json", "r") as f:
        data = json.load(f)
    if service not in data:
        return None
    encrypted_password = data[service].encode()
    return cipher.decrypt(encrypted_password).decode()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/save', methods=['POST'])
def save():
    service = request.form.get('service')
    password = request.form.get('password')
    if not service or not password:
        flash('Please provide both service name and password.')
        return redirect(url_for('home'))
    save_password(service, password)
    flash(f'Password saved for {service}.')
    return redirect(url_for('home'))

@app.route('/load', methods=['POST'])
def load():
    service = request.form.get('service')
    if not service:
        flash('Please provide a service name.')
        return redirect(url_for('home'))
    password = load_password(service)
    if password is None:
        flash('Service not found or no passwords saved yet.')
    else:
        flash(f'Password for {service}: {password}')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
