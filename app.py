
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from environment variables.")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database", "mindmaze.db")

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

if not ADMIN_USERNAME or not ADMIN_PASSWORD:
    raise RuntimeError("Admin credentials are missing.")

cases_data = [
    {
        "id": 1,
        "title": "The Haunted Mansion",
        "difficulty": "Easy",
        "icon": "🏚️",
        "description": "A mysterious mansion hides a secret.",
        "story": "You enter an abandoned mansion. A note says: I have hands but cannot clap. What am I?",
        "clue": "Think about something that shows time.",
        "question": "I have hands but cannot clap. What am I?",
        "answer": "clock"
    },
    {
        "id": 2,
        "title": "The Missing Diamond",
        "difficulty": "Medium",
        "icon": "💎",
        "description": "A diamond disappeared from a locked room.",
        "story": "A diamond disappeared from a locked room. The detective finds a message: The more you take, the more you leave behind. What are they?",
        "clue": "Think about walking.",
        "question": "The more you take, the more you leave behind. What are they?",
        "answer": "footsteps"
    },
    {
        "id": 3,
        "title": "The Last Train",
        "difficulty": "Hard",
        "icon": "🚂",
        "description": "Solve the mystery of the midnight train.",
        "story": "I have cities but no houses, forests but no trees, and rivers but no water. What am I?",
        "clue": "You use it to find places.",
        "question": "What am I?",
        "answer": "map"
    },
    {
        "id": 4,
        "title": "The Silent Witness",
        "difficulty": "Easy",
        "icon": "🔊",
        "description": "A strange sound is heard in an empty cave.",
        "story": "A detective shouts inside a cave. A voice repeats exactly what he says. What is it?",
        "clue": "It repeats your voice.",
        "question": "What repeats your voice?",
        "answer": "echo"
    },
    {
        "id": 5,
        "title": "The Broken Clock",
        "difficulty": "Easy",
        "icon": "⏰",
        "description": "A clock has stopped, but something continues.",
        "story": "You cannot see me, touch me, or stop me. I move forward every second. What am I?",
        "clue": "You measure me using a clock.",
        "question": "What moves forward every second?",
        "answer": "time"
    },
    {
        "id": 6,
        "title": "The Secret Shadow",
        "difficulty": "Medium",
        "icon": "🌑",
        "description": "A mysterious figure follows the detective.",
        "story": "I follow you in the light but disappear in complete darkness. What am I?",
        "clue": "Look at the ground when sunlight shines.",
        "question": "What follows you in the light?",
        "answer": "shadow"
    },
    {
        "id": 7,
        "title": "The Empty Room",
        "difficulty": "Medium",
        "icon": "🍄",
        "description": "Something strange grows after the rain.",
        "story": "I grow in dark and damp places. I have a cap but never wear clothes. What am I?",
        "clue": "You may find me growing in a forest.",
        "question": "What has a cap but never wears clothes?",
        "answer": "mushroom"
    },
    {
        "id": 8,
        "title": "The Midnight Mystery",
        "difficulty": "Medium",
        "icon": "🕯️",
        "description": "A mysterious light appears in a dark room.",
        "story": "I become shorter as I give light. I disappear when I am completely used. What am I?",
        "clue": "You light me during a power cut.",
        "question": "What gives light and becomes shorter?",
        "answer": "candle"
    },
    {
        "id": 9,
        "title": "The Hidden Treasure",
        "difficulty": "Hard",
        "icon": "🗝️",
        "description": "A treasure chest cannot be opened.",
        "story": "I have teeth but cannot eat. I open doors but have no hands. What am I?",
        "clue": "You use me to unlock a door.",
        "question": "What has teeth and opens doors?",
        "answer": "key"
    },
    {
        "id": 10,
        "title": "The Detective's Challenge",
        "difficulty": "Hard",
        "icon": "🕵️",
        "description": "Solve the final detective challenge.",
        "story": "I show countries, cities, and oceans, but I am not the real world. What am I?",
        "clue": "You can use me for navigation.",
        "question": "What shows countries, cities, and oceans?",
        "answer": "map"
    }

    ,
    {
        "id": 11,
        "title": "The Forgotten Piano",
        "difficulty": "Easy",
        "icon": "🎹",
        "description": "A strange instrument holds a secret.",
        "story": "A detective finds an instrument with many keys, but none of them can open a door. What is it?",
        "clue": "You can play music on it.",
        "question": "What has many keys but cannot open locks?",
        "answer": "piano"
    },
    {
        "id": 12,
        "title": "The Disappearing Towel",
        "difficulty": "Easy",
        "icon": "🧺",
        "description": "A strange object becomes wetter while doing its job.",
        "story": "In a mysterious hotel, the detective finds an object that becomes wetter the more it dries something. What is it?",
        "clue": "You use it after taking a bath.",
        "question": "What gets wetter as it dries?",
        "answer": "towel"
    },
    {
        "id": 13,
        "title": "The One-Eyed Mystery",
        "difficulty": "Medium",
        "icon": "🪡",
        "description": "Find the object with an eye that cannot see.",
        "story": "A detective discovers a tiny object with one eye, but it cannot see anything. What is it?",
        "clue": "It is used for sewing clothes.",
        "question": "What has one eye but cannot see?",
        "answer": "needle"
    },
    {
        "id": 14,
        "title": "The Traveling Stamp",
        "difficulty": "Medium",
        "icon": "📮",
        "description": "A tiny object travels around the world.",
        "story": "A mysterious object travels around the world while staying in one corner. What is it?",
        "clue": "You put it on an envelope.",
        "question": "What travels around the world while staying in a corner?",
        "answer": "stamp"
    },
    {
        "id": 15,
        "title": "The Silent Library",
        "difficulty": "Easy",
        "icon": "📚",
        "description": "Discover the secret of a silent storyteller.",
        "story": "A detective enters a library. Thousands of stories are waiting, but none of them speak. What contains these stories?",
        "clue": "You read it.",
        "question": "What has words but never speaks?",
        "answer": "book"
    },
    {
        "id": 16,
        "title": "The Headless Bottle",
        "difficulty": "Medium",
        "icon": "🍾",
        "description": "An unusual object has a neck but no head.",
        "story": "Inside a mysterious room, the detective finds something with a neck but no head. What is it?",
        "clue": "You can fill it with water.",
        "question": "What has a neck but no head?",
        "answer": "bottle"
    },
    {
        "id": 17,
        "title": "The Secret Identity",
        "difficulty": "Medium",
        "icon": "🪪",
        "description": "Solve the mystery of a personal identity.",
        "story": "A detective discovers something that belongs to you, but other people use it more often than you do. What is it?",
        "clue": "People use it when calling you.",
        "question": "What belongs to you but others use more?",
        "answer": "name"
    },
    {
        "id": 18,
        "title": "The Hungry Comb",
        "difficulty": "Hard",
        "icon": "💇",
        "description": "An object has many teeth but never eats.",
        "story": "A mysterious object has many teeth, but it never bites or eats. What is it?",
        "clue": "You use it to arrange your hair.",
        "question": "What has many teeth but cannot bite?",
        "answer": "comb"
    },
    {
        "id": 19,
        "title": "The Invisible Guest",
        "difficulty": "Hard",
        "icon": "💡",
        "description": "Something fills a room without taking space.",
        "story": "A detective enters a dark room. Suddenly, the room becomes bright. Something fills the entire room but takes no physical space. What is it?",
        "clue": "You switch it on to see in darkness.",
        "question": "What can fill a room but takes no space?",
        "answer": "light"
    },
    {
        "id": 20,
        "title": "The Final Word Puzzle",
        "difficulty": "Hard",
        "icon": "🧩",
        "description": "Solve the final mystery of the detective's journey.",
        "story": "A detective receives a message: I have cities but no people, roads but no cars, and rivers but no water. What am I?",
        "clue": "You use it for navigation.",
        "question": "What has cities, roads and rivers but no real people, cars or water?",
        "answer": "map"
    }

]


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']

        if not username or not email or len(password) < 6:
            flash("Enter valid details. Password needs 6 characters.")
            return redirect(url_for('register'))

        conn = get_db()

        try:
            hashed_password = generate_password_hash(password)

            conn.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, hashed_password)
            )

            conn.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            flash("Email already registered!")

        finally:
            conn.close()

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user['password'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['score'] = user['score']
            session['solved'] = []

            return redirect(url_for('dashboard'))

        flash("Invalid email or password!")

    return render_template('login.html')



@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    solved_ids = session.get('solved', [])

    total_cases = len(cases_data)
    solved_count = len(set(solved_ids))
    remaining = max(total_cases - solved_count, 0)

    difficulty_stats = {
        'Easy': 0,
        'Medium': 0,
        'Hard': 0
    }

    for case in cases_data:
        if case['id'] in solved_ids:
            difficulty_stats[case['difficulty']] += 1

    return render_template(
        'dashboard.html',
        total_cases=total_cases,
        solved_count=solved_count,
        remaining=remaining,
        percentage=round((solved_count / total_cases) * 100) if total_cases else 0,
        difficulty_stats=difficulty_stats
    )



@app.route('/cases')
def cases():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template(
        'cases.html',
        cases=cases_data,
        solved=session.get('solved', [])
    )


@app.route('/game/<int:case_id>', methods=['GET', 'POST'])
def game(case_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    case = next((c for c in cases_data if c['id'] == case_id), None)

    if case is None:
        return "Case not found", 404

    solved = session.get('solved', [])
    message = None

    if request.method == 'POST':
        answer = request.form.get('answer', '').strip().lower()

        if case_id in solved:
            message = "You have already solved this case!"

        elif answer == case['answer']:
            solved.append(case_id)
            session['solved'] = solved

            conn = get_db()

            conn.execute(
                "UPDATE users SET score = score + 100 WHERE id = ?",
                (session['user_id'],)
            )

            user = conn.execute(
                "SELECT score FROM users WHERE id = ?",
                (session['user_id'],)
            ).fetchone()

            conn.commit()
            conn.close()

            session['score'] = user['score']

            message = "Correct! You solved the mystery. +100 points!"

        else:
            message = "Incorrect answer! Investigate the clues again."

    return render_template(
        'game.html',
        case=case,
        message=message,
        solved=case_id in session.get('solved', [])
    )


@app.route('/leaderboard')
def leaderboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    users = conn.execute("""
        SELECT username, score FROM users
        ORDER BY score DESC, username ASC
    """).fetchall()

    conn.close()

    return render_template('leaderboard.html', users=users)


@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session.clear()
            session['is_admin'] = True
            return redirect(url_for('admin_dashboard'))

        flash("Invalid admin username or password!")

    return render_template('admin.html')


@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect(url_for('admin'))

    conn = get_db()

    total_users = conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    total_score = conn.execute(
        "SELECT COALESCE(SUM(score), 0) FROM users"
    ).fetchone()[0]

    top_players = conn.execute("""
        SELECT username, email, score
        FROM users
        ORDER BY score DESC
    """).fetchall()

    conn.close()

    return render_template(
        'admin.html',
        dashboard=True,
        total_users=total_users,
        total_cases=len(cases_data),
        total_score=total_score,
        top_players=top_players
    )


@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect(url_for('home'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


if __name__ == '__main__':
    create_table()
    app.run(
        debug=os.getenv("FLASK_DEBUG") == "1",
        host="127.0.0.1",
        port=5000
    )