from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import os
from datetime import datetime, date
from functools import wraps

app = Flask(__name__)
app.secret_key = 'city_police_secret_key_2024'

# Simple test route
@app.route('/')
def index():
    return """
    <h1>City Police System - Test Server</h1>
    <p>Server is working correctly!</p>
    <a href="/login">Go to Login</a>
    """

@app.route('/login')
def login():
    return """
    <h1>Login Page</h1>
    <p>This is a test login page</p>
    <form method="post">
        <input type="text" name="username" placeholder="Username"><br><br>
        <input type="password" name="password" placeholder="Password"><br><br>
        <button type="submit">Login</button>
    </form>
    """

if __name__ == "__main__":
    print("Starting simple test server...")
    print("Access at: http://localhost:8080")
    try:
        app.run(debug=True, host='127.0.0.1', port=8080)  # localhost only
    except Exception as e:
        print(f"Error: {e}")
        try:
            app.run(debug=True, host='127.0.0.1', port=5000)  # try port 5000
        except Exception as e2:
            print(f"Error on port 5000: {e2}")
            app.run(debug=True, host='127.0.0.1', port=3000)  # try port 3000
