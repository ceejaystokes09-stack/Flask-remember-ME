from datetime import timedelta
from flask import (
    Flask,
    flash,
    make_response,
    redirect,
    render_template_string,
    request,
    session,
    url_for,
)
from flask_sqlalchemy import SQLAlchemy
from itsdangerous import URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "replace-this-with-a-secure-random-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
serializer = URLSafeTimedSerializer(app.secret_key)


# Database Model
class User(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  email = db.Column(db.String(120), unique=True, nullable=False)
  password_hash = db.Column(db.String(200), nullable=False)


# Create the database tables within application context
with app.app_context():
  db.create_all()


@app.before_request
def check_remember_me_cookie():
  """Checks if the user has a valid 'remember_me' cookie when not logged in."""
  if "user_id" not in session:
    cookie_token = request.cookies.get("remember_token")
    if cookie_token:
      try:
        # Verify the token and ensure it's not older than 30 days
        user_email = serializer.loads(cookie_token, max_age=30 * 86400)
        user = User.query.filter_by(email=user_email).first()
        if user:
          session["user_id"] = user.email
      except Exception:
        pass


@app.route("/")
def index():
  if "user_id" not in session:
    return redirect(url_for("login"))
  return render_template_string(
      """
        <h2>Welcome back, {{ user_email }}!</h2>
        <p>You are successfully logged in using SQLite database storage.</p>
        <a href="{{ url_for('logout') }}">Logout</a>
    """,
      user_email=session["user_id"],
  )


@app.route("/register", methods=["GET", "POST"])
def register():
  if request.method == "POST":
    email = request.form.get("email")
    password = request.form.get("password")

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
      flash("Email address already registered.")
    else:
      try:
        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        print("User successfully added to database!")  # Debug print
        flash("Registration successful! Please log in.")
        return redirect(url_for("login"))
      except Exception as e:
        db.session.rollback()
        print(f"Database error: {e}")  # Prints exact error in terminal
        flash("An error occurred during registration. Please try again.")

  return render_template_string(
      """
        <h2>Register</h2>
        {% with messages = get_flashed_messages() %}
          {% if messages %}
            <ul>
              {% for message in messages %}
                <li style="color: red;">{{ message }}</li>
              {% endfor %}
            </ul>
          {% endif %}
        {% endwith %}
        <form method="POST">
            <label>Email: <input type="email" name="email" required></label><br><br>
            <label>Password: <input type="password" name="password" required></label><br><br>
            <button type="submit">Register</button>
        </form>
        <p><a href="{{ url_for('login') }}">Already have an account? Log in</a></p>
    """
  )


@app.route("/login", methods=["GET", "POST"])
def login():
  if request.method == "POST":
    email = request.form.get("email")
    password = request.form.get("password")
    remember_me = True if request.form.get("remember_me") == "on" else False

    user = User.query.filter_by(email=email).first()
    if user and check_password_hash(user.password_hash, password):
      session["user_id"] = user.email

      resp = make_response(redirect(url_for("index")))

      if remember_me:
        token = serializer.dumps(email)
        resp.set_cookie("remember_token", token, max_age=30 * 86400, httponly=True)
      else:
        resp.delete_cookie("remember_token")

      return resp
    else:
      flash("Invalid email or password.")

  return render_template_string(
      """
        <h2>Login</h2>
        {% with messages = get_flashed_messages() %}
          {% if messages %}
            <ul>
              {% for message in messages %}
                <li style="color: red;">{{ message }}</li>
              {% endfor %}
            </ul>
          {% endif %}
        {% endwith %}
        <form method="POST">
            <label>Email: <input type="email" name="email" required></label><br><br>
            <label>Password: <input type="password" name="password" required></label><br><br>
            <label>
                <input type="checkbox" name="remember_me"> Remember Me for 30 Days
            </label><br><br>
            <button type="submit">Log In</button>
        </form>
        <p><a href="{{ url_for('register') }}">Need an account? Register</a></p>
    """
  )


@app.route("/logout")
def logout():
  session.pop("user_id", None)
  resp = make_response(redirect(url_for("login")))
  resp.delete_cookie("remember_token")
  return resp


if __name__ == "__main__":
  app.run(debug=True)