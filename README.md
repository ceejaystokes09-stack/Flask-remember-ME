# Flask Remember Me Authentication

A lightweight Flask application demonstrating persistent "Remember Me" user sessions using `Flask-Login`.

## Overview

By default, Flask user sessions expire when the user closes their browser. This project uses `Flask-Login` to issue a secure, long-lived cookie (`remember_token`) when a user selects the "Remember Me" option during login, keeping them authenticated across browser restarts.

## Features

* User login and logout functionality.
* Configurable cookie duration, domain, and security flags (`HttpOnly`, `Secure`, `SameSite`).
* Automatic session restoration upon returning to the application.

## Prerequisites

* Python 3.8 or higher
* `pip` (Python package installer)

## Installation and Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd flask-remember-me
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

3. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Start the Flask development server:

```bash
flask run
```

Open your browser and navigate to `http://127.0.0.1:5000`.

## Security Notes

* **Use HTTPS in Production:** Ensure `REMEMBER_COOKIE_SECURE` is enabled in production so the persistent cookie is only transmitted over encrypted connections.
* **Keep `HttpOnly` Enabled:** Keep `REMEMBER_COOKIE_HTTPONLY` enabled to prevent client-side scripts from accessing the cookie.
* **Token Invalidation:** Rotate user session tokens or alternative IDs upon password changes to invalidate existing remember-me cookies.
