from flask_sqlalchemy import SQLAlchemy
from flask import Flask, render_template, request
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user
)
import pandas as pd
import joblib

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = 'login'
class URLHistory(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    url = db.Column(db.String(500))

    result = db.Column(db.String(100))



# ADD THIS BELOW ↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        unique=True
    )

    password = db.Column(
        db.String(100)
    )
@login_manager.user_loader
def load_user(user_id):

    return User.query.get(int(user_id))

# Load trained model
model = joblib.load('model.pkl')


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():

    try:

        # Get URL from input box
        url = request.form['url']

        # Feature extraction from URL
        data = {

            'having_IPhaving_IP_Address': [
                -1 if "@" in url else 1
            ],

            'URLURL_Length': [
                1 if len(url) < 54 else -1
            ],

            'Shortining_Service': [
                -1 if "bit.ly" in url else 1
            ],

            'having_At_Symbol': [
                -1 if "@" in url else 1
            ],

            'double_slash_redirecting': [
                -1 if "//" in url[8:] else 1
            ],

            'Prefix_Suffix': [
                -1 if "-" in url else 1
            ],

            'having_Sub_Domain': [
                1
            ],

            'SSLfinal_State': [
                1 if url.startswith("https") else -1
            ],

            'Domain_registeration_length': [
                1
            ],

            'Favicon': [
                1
            ]
        }

        # Convert to DataFrame
        features = pd.DataFrame(data)

        # Prediction
        prediction = model.predict(features)

                # Result
        if prediction[0] == 1:
            result = "✅ Legitimate Website"
        else:
            result = "🚨 Phishing Website"

        # Save history in database
        history = URLHistory(
            url=url,
            result=result
        )

        db.session.add(history)

        db.session.commit()

        return render_template(
            'index.html',
            prediction_text=result
        )

    except Exception as e:

        return render_template(
            'index.html',
            prediction_text=f'Error: {str(e)}'
        )


@app.route('/history')
def history():

    all_history = URLHistory.query.all()

    return render_template(
        'history.html',
        history=all_history
    )
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        user = User(
            username=username,
            password=password
        )

        db.session.add(user)

        db.session.commit()

        return "User Registered Successfully"

    return render_template('register.html')
if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)