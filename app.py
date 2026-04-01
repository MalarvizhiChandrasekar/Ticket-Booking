from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_file
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from pymongo import MongoClient
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Replace with a strong secret key
CORS(app)

# MongoDB configuration
client = MongoClient("mongodb://localhost:27017")
db = client["movie_booking"]
users_collection = db["users"]

# Dummy movie list
movies = [
    {"id": i, "title": title} for i, title in enumerate([
        "Vaaranam Aayiram", "Dragon", "Good Bad Ugly", "Conjuring Kannappan", "Amaran", "Joe",
        "Kumki", "Sita Raman", "Remo", "Thiruchitrambalam", "Vidaamuyarchi", "Vikram", "Action",
        "War", "Pisaasu", "Demonte Colony", "Iruttu", "Maya", "Bayama Irukku", "The Lion King",
        "Secret of the Wings", "The Golden Compass", "Frazon", "Harry Potter"
    ], start=1)
]

# Dummy occupied seats
occupied_seats = ["A3", "B5", "C7", "D2", "E10"]

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Home route
@app.route('/')
@login_required
def home():
    return render_template('index.html', movies=movies)

# Booking page
@app.route('/booking')
@login_required
def booking():
    return render_template('booking.html')

# Login page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = users_collection.find_one({'email': email})
        if not user or not check_password_hash(user['password'], password):
            return render_template('login.html', error="Invalid email or password")

        session['user'] = email
        return redirect(url_for('home'))

    return render_template('login.html')

# Signup page
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        if not name or not email or not password:
            return render_template('signup.html', error="All fields are required.")

        if users_collection.find_one({'email': email}):
            return render_template('signup.html', error="Email already registered.")

        hashed_password = generate_password_hash(password)
        users_collection.insert_one({
            'name': name,
            'email': email,
            'password': hashed_password
        })

        return redirect(url_for('login'))

    return render_template('signup.html')

# Logout route
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# API Routes
@app.route('/api/signup', methods=['POST'])
def api_signup():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not name or not email or not password:
        return jsonify({'message': 'All fields are required.'}), 400

    if users_collection.find_one({'email': email}):
        return jsonify({'message': 'Email already registered.'}), 400

    hashed_password = generate_password_hash(password)
    users_collection.insert_one({
        'name': name,
        'email': email,
        'password': hashed_password
    })

    return jsonify({'message': 'Signup successful'}), 200

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    user = users_collection.find_one({'email': email})
    if not user or not check_password_hash(user['password'], password):
        return jsonify({'message': 'Invalid email or password'}), 401

    session['user'] = email
    return jsonify({'message': 'Login successful'}), 200

@app.route('/api/movies')
@login_required
def get_movies():
    return jsonify(movies)

@app.route('/api/seats')
@login_required
def get_seats():
    return jsonify({'occupied': occupied_seats})

# Ticket Download
@app.route('/download_ticket', methods=['POST'])
@login_required
def download_ticket():
    name = request.form['name']
    email = request.form['email']
    movie = request.form['movie']
    date = request.form['date']
    time = request.form['time']
    seats = request.form['selectedSeats']
    price = request.form['totalPrice']

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, 750, "🎟 Movie Ticket Confirmation 🎟")
    c.setFont("Helvetica", 12)
    c.drawString(100, 720, f"Name: {name}")
    c.drawString(100, 700, f"Email: {email}")
    c.drawString(100, 680, f"Movie: {movie}")
    c.drawString(100, 660, f"Date: {date}")
    c.drawString(100, 640, f"Time: {time}")
    c.drawString(100, 620, f"Seats: {seats}")
    c.drawString(100, 600, f"Total Price: ₹{price}")
    c.drawString(100, 580, "Enjoy your movie! 🍿")
    c.showPage()
    c.save()
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name='ticket.pdf', mimetype='application/pdf')

@app.route('/aboutus')
def aboutus():
    return render_template('aboutus.html')

@app.route('/action movies')
def action_movies():
    return render_template('action movies.html')

@app.route('/comedy movies')
def comedy_movies():
    return render_template('comedy movies.html')

@app.route('/contact')
def contactus():
    return render_template('contactus.html')

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    return render_template('success.html')

@app.route('/cookies')
def cookie():
    return render_template('cookie.html')   

@app.route('/refund')
def refund():
    return render_template('refund.html')

@app.route('/english movies')
def english_movies():
    return render_template('english movies.html')

@app.route('/help')
def help():
    return render_template('help.html')

@app.route('/hindi movies')
def hindi_movies():
    return render_template('hindi movies.html')

@app.route('/horror movies')
def horror_movies():
    return render_template('horror movies.html')

@app.route('/index')
def index():
    return render_template('index.html')

@app.route('/love movies')
def love_movies():
    return render_template('love movies.html')

@app.route('/malayalam movies')
def malayalam_movies():
    return render_template('malayalam movies.html')

@app.route('/privacy policy')
def privacy_policy():
    return render_template('privacy policy.html')

@app.route('/setting')
def setting():
    return render_template('setting.html')

@app.route('/tamil movies')
def tamil_movies():
    return render_template('tamil movies.html')

@app.route('/terms and service')
def terms_and_service():
    return render_template('terms and service.html')

@app.route('/theaters listing')
def theaters_movies():
    return render_template('theaters listing.html')

@app.route('/theaters')
def theaters():
    return render_template('theaters.html')

@app.route('/top trending')
def top_trending():
    return render_template('top trending.html')

if __name__ == '__main__':
    app.run(debug=True)
