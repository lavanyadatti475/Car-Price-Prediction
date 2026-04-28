from flask import Flask, render_template, request, session, redirect, url_for
import pickle
import pandas as pd
from flask_sqlalchemy import SQLAlchemy  

app = Flask(__name__)
app.secret_key = "secret123"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    
# Load model
model = pickle.load(open('model.pkl', 'rb'))
columns = pickle.load(open('columns.pkl', 'rb'))

# Temporary user storage
users = {}

# ---------------- HOME ----------------
@app.route('/')
def home():
    if 'user' in session:
        return render_template('home.html', user=session['user'])
    return render_template('home.html', user=None)

# ---------------- SIGNUP ----------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        users[username] = password
        return redirect(url_for('login'))

    return render_template('signup.html')


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:
            session['user'] = username
            return redirect(url_for('home'))
        else:
            return "❌ Invalid Credentials"

    # ✅ MUST render login page
    return render_template('login.html')
# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))
# ---------------- PREDICTION PAGE ----------------
@app.route('/predict_page')
def predict_page():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')


# ---------------- PREDICT ----------------
@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect(url_for('login'))

    vehicle_age = int(request.form['vehicle_age'])
    km_driven = int(request.form['km_driven'])
    mileage = float(request.form['mileage'])
    engine = int(request.form['engine'])
    max_power = float(request.form['max_power'])
    seats = int(request.form['seats'])

    fuel = request.form['fuel_type']
    seller = request.form['seller_type']
    transmission = request.form['transmission_type']

    input_dict = {
        'vehicle_age': vehicle_age,
        'km_driven': km_driven,
        'mileage': mileage,
        'engine': engine,
        'max_power': max_power,
        'seats': seats,
        'fuel_type_Diesel': 1 if fuel == 'Diesel' else 0,
        'fuel_type_Petrol': 1 if fuel == 'Petrol' else 0,
        'seller_type_Individual': 1 if seller == 'Individual' else 0,
        'transmission_type_Manual': 1 if transmission == 'Manual' else 0
    }

    input_df = pd.DataFrame([input_dict])

    for col in columns:
        if col not in input_df:
            input_df[col] = 0

    input_df = input_df[columns]

    # 🔥 Prediction
    prediction = model.predict(input_df)[0]

    # 💰 Convert to Lakhs
    prediction = prediction / 100000

    # 🔥 Limit range
    prediction = max(0.5, min(prediction, 25))

    price = round(prediction, 2)

    return render_template('result.html', price=f"{price}")


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)