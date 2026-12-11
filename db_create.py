import sqlite3
import random

def create_database():
    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()

    # Create users table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        age INTEGER NOT NULL,
        description TEXT
        
    );
    ''')

    # Create messages table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        text TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        user_id INTEGER NOT NULL,
        FOREIGN KEY (username) REFERENCES users (username),
        FOREIGN KEY (user_id) REFERENCES users (id)
        
    );
    ''')

    con.commit()
    con.close()

def generate_random_username():
    adjectives = ["Quick", "Lazy", "Happy", "Sad", "Angry", "Bright", "Dark", "Clever", "Silly", "Brave"]
    nouns = ["Fox", "Dog", "Cat", "Mouse", "Bear", "Lion", "Tiger", "Wolf", "Eagle", "Shark"]
    return random.choice(adjectives) + random.choice(nouns) + str(random.randint(1, 1000))

def generate_random_message():
    verbs = ["jumps", "runs", "flies", "eats", "sleeps", "writes", "reads", "sings", "dances", "thinks"]
    objects = ["a book", "a song", "a meal", "a story", "a joke", "a game", "a movie", "a puzzle", "a picture", "a dream"]
    return f"The {random.choice(objects)} {random.choice(verbs)}."

def seed_database():
    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()

    # Generate 200 users
    users = []
    for i in range(200):
        username = generate_random_username()
        password = f"password{i+1}"
        age = random.randint(18, 60)
        users.append((username, password, age))

    cur.executemany('INSERT OR IGNORE INTO users (username, password, age) VALUES (?, ?, ?);', users)

    # Generate 200 messages for each user
    user_ids = cur.execute('SELECT id FROM users').fetchall()
    messages = []
    for user_id in user_ids:
        for _ in range(200):
            username = cur.execute('SELECT username FROM users WHERE id=?', (user_id[0],)).fetchone()[0]
            text = generate_random_message()
            messages.append((username, text, user_id[0]))

    cur.executemany('INSERT INTO messages (username, text, user_id) VALUES (?, ?, ?);', messages)

    con.commit()
    con.close()

if __name__ == '__main__':
    create_database()
    seed_database()
    print("Database, tables, and sample data created successfully.")