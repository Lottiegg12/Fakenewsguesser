##Import statements
from flask import Flask, render_template, request, url_for, flash, redirect, jsonify, session
from flask_login import LoginManager, UserMixin, login_required, login_user, logout_user, current_user
from flask_bcrypt import Bcrypt
import sqlite3

##Initialisations
app = Flask(__name__)
app.secret_key = 'FakeNews'
login_manager = LoginManager(app)
login_manager.login_view = 'login'
bcrypt = Bcrypt(app)

##classes

class User(UserMixin):
    def __init__(self, id, email, password):
        self.id = id
        self.email = email
        self.password = password
        self.authenticated = False

        def is_active(self):
            return False

        def is_anonymous(self):
            return False

        def is_authenticated(self):
            return self.authenticated

        def get_id(self):
            return self.id

##functions

def db_con():
    con = sqlite3.connect("fakeNewsUpdated.db")
    con.row_factory = sqlite3.Row
    return con


@login_manager.user_loader
def load_user(user_id):
    con = db_con()
    cur = con.cursor()
    cur.execute("SELECT * from users WHERE id = (?)", [user_id])
    liuser = cur.fetchone()
    if liuser is None:
        return None
    else:
        return User(int(liuser[0]), liuser[1], liuser[2])

##app routes

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/game', methods=['GET', 'POST'])
@login_required
def game():
    con = db_con()
    cur = con.cursor()
    article = cur.execute("SELECT * FROM fakenews ORDER BY RANDOM() LIMIT 1")
    row = cur.fetchone()
    session['content'] = row['content']
    session['answer'] = row['realorfake']

    if "score" not in session:
        session['score'] = 0

    if request.method == "POST":
        session['guess'] = request.form['guess']

        if session['guess'] == session['answer']:
            session['score'] = session['score'] + 1
            flash("You are correct")
            return render_template('game.html', article=session['content'], score=session['score'])
        else:
            session['score'] = 0
            flash("You are not correct")
            return render_template('game.html', article=session['content'], score=session['score'])

    return render_template('game.html', article=session['content'], score=session['score'])


@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login_post():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    with sqlite3.connect("fakeNewsUpdated.db") as con:
        cur = con.cursor()
        email = request.form['email']
        cur.execute("SELECT * FROM users WHERE email = (?)", [email])
        row = cur.fetchone()

        if row == None:
            flash("Please try logging in again.")
            return render_template('login.html')

        user = list(row)
        liuser = User(int(user[0]), user[1],user[2])

        password = request.form['password']
        match = bcrypt.check_password_hash(liuser.password, password)

        if match and email == liuser.email:
            login_user(liuser, remember=request.form.get('remember'))
            redirect(url_for('home'))
        else:
            flash("Please try logging in again.")
        return render_template('login.html')


@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register_post():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    con = db_con()
    cur = con.cursor()

    email = request.form['email']
    password = request.form['password']
    hashed_pass = bcrypt.generate_password_hash(password)

    con.execute("INSERT INTO users (email,password) VALUES (?,?)", [email,hashed_pass])
    con.commit()
    con.close()
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

##run

app.run(debug=True)