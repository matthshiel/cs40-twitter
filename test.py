'''
This is a "hello world" flask webpage.
During the last 2 weeks of class,
we will be modifying this file to demonstrate all of flask's capabilities.
This file will also serve as "starter code" for your Project 5 Twitter webpage.

NOTE:
the module flask is not built-in to python,
so you must run pip install in order to get it.
After doing do, this file should "just work".
'''
import translation
import sqlite3
import re
import html
from flask import Flask, render_template, request, url_for, make_response, redirect
app = Flask(__name__)

@app.template_filter('linkify_mentions')
def linkify_mentions(text):
    def replace_mention(match):
        username = match.group(1)
        return f'<a href="/profile/{db_check_username(username)}">@{username}</a>'

    return re.sub(r'@([a-zA-Z0-9_]+)', replace_mention, text)

# Utility function to sanitize HTML in messages
def sanitize_html(text):
    return html.escape(text)

# Anything that starts with a @ is called a "decorator" in python.
# Decorators modify the functions that follow them.
# The flask library uses decorators to convert functions into *routes*.
# A route is a *path* that is visible in the web server.
@app.route('/')
def root():
    user_id = None
    language = request.cookies.get('language', 'en')
    username = request.cookies.get('username')
    print('username=', username)
    password = request.cookies.get('password')
    print('password=', password)

    is_logged_in = db_check_username_password(username, password)
    print('is_logged_in=', is_logged_in)
    if is_logged_in: 
        user_id = db_check_username(username)
    page = int(request.args.get('page', 1))  # Get the current page number, default to 1
    messages_per_page = 50
    offset = (page - 1) * messages_per_page

    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()
    sql = """
    SELECT messages.text, messages.timestamp, users.username, users.age, messages.id
    FROM messages
    JOIN users ON messages.username = users.username
    ORDER BY messages.timestamp DESC
    LIMIT ? OFFSET ?;
    """
    cur.execute(sql, (messages_per_page, offset))
    messages = [
        {
            'text': linkify_mentions(sanitize_html(row[0])),  # Sanitize and then apply linkify_mentions
            'timestamp': row[1],
            'username': row[2],
            'age': row[3],
            'id': row[4]
        }
        for row in cur.fetchall()
    ]
    con.close()

    next_page = page + 1
    prev_page = page - 1 if page > 1 else None

    return render_template(
        'index.html', 
        messages=messages, 
        image_url=url_for('static', filename='image.jpg'),
        is_logged_in=is_logged_in,
        username=username,
        user_id=user_id,
        next_page=next_page,
        prev_page=prev_page,
        translation=translation.sentences,
        language=language
    )

#THIS IS WHAT COPILOT CAME UP WITH FOR TASK 10
@app.route('/messages_json', methods=['GET'])
def messages_json():
    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()
    sql = """
    SELECT messages.text, messages.timestamp, users.username, users.age, messages.id
    FROM messages
    JOIN users ON messages.username = users.username
    ORDER BY messages.timestamp DESC;
    """
    cur.execute(sql)
    messages = [
        {
            'text': row[0],
            'timestamp': row[1],
            'username': row[2],
            'age': row[3],
            'id': row[4]
        }
        for row in cur.fetchall()
    ]
    con.close()
    return {'messages': messages}
#THIS IS WHAT COPILOT CAME UP FOR TASK 4 (8points)
@app.route('/search_messages', methods=['GET'])
def search_messages():
    user_id = None
    language = request.cookies.get('language', 'en')
    username, password, is_logged_in = check()
    if is_logged_in: 
        user_id = db_check_username(username)
    query = request.args.get('query', '')
    if not query:
        return render_template('query.html', username=username, is_logged_in=is_logged_in, user_id=user_id, translation=translation.sentences,
        language=language)
    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()

    sql = """
    SELECT messages.text, messages.timestamp, users.username, users.age, messages.id
    FROM messages
    JOIN users ON messages.username = users.username
    WHERE messages.text LIKE ?
    ORDER BY messages.timestamp DESC;
    """
    cur.execute(sql, [f'%{query}%'])
    messages = [
        {
            'text': row[0],
            'timestamp': row[1],
            'username': row[2],
            'age': row[3],
            'id': row[4]
        }
        for row in cur.fetchall()
    ]
    con.close()
    return render_template('results.html', messages=messages, username=username, is_logged_in=is_logged_in, linkify_mentions=linkify_mentions, user_id=user_id, translation=translation.sentences,
        language=language)

def verify_login_info():
    '''
    Return True if the user is correctly logged in.
    '''
    # Do the username/password checks.
    # request.args.get is tfor the GET method
    #request.form.get is for the POST method
    username = request.form.get('username')
    print('username=', username)
    password = request.form.get('password')
    print('password=', password)

    login_successful = db_check_username_password(username, password)

    return username, password, login_successful

def check():
    '''
    Return True if the user is correctly logged in.
    '''
    # Do the username/password checks.
    # request.args.get is tfor the GET method
    #request.form.get is for the POST method
    username = request.cookies.get('username')
    print('username=', username)
    password = request.cookies.get('password')
    print('password=', password)

    login_successful = db_check_username_password(username, password)

    return username, password, login_successful


def db_check_username(username):
    '''
    Check if the username exists in the database.
    '''
    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()
    sql = """
    SELECT id FROM users WHERE username=?;
    """
    cur.execute(sql, [username])
    for row in cur.fetchall():
        print('row[0]=', row[0])
        return row[0]
    return None

def db_check_username_password(username, password):
    login_successful = False
    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()
    sql = """
    SELECT password, id FROM users WHERE username=?;
    """
    cur.execute(sql, [username])
    for row in cur.fetchall():
        print('row[0]=', row[0])
        if password == row[0]:
            login_successful = True
            print('login_successful = True')
    return login_successful

@app.route('/login', methods=['GET', 'POST'])
def login():
    language = request.cookies.get('language', 'en')
    # the request.args.get will give us the query parameters
    # NOTE:
    # request (singular) use in flask to process the query args
    # requests (plural) download from the internet
    if request.method == 'POST':
        username, password, login_successful = verify_login_info()
        if login_successful:
            # set a cookie when you return from a route
            response = make_response(redirect('/'))
            response.set_cookie('username', username)
            response.set_cookie('password', password)
            return response
            
    else:
        username, password, login_successful = check()

    if username is None and password is None:
        tried_to_login = False
    else:
        tried_to_login = True
    #set a cookie when you return from a route
    template_string =  render_template(
        'login.html', 
        login_successful=login_successful,
        tried_to_login=tried_to_login,
        username = username if login_successful else None,
        is_logged_in=login_successful,
        translation=translation.sentences,
        language=language
        )
    response = make_response(template_string)
    
    #Don't let anyone set their username/password to "no_user" or "no_password"
    return response


@app.route('/logout')
def logout():
    response = make_response(redirect('/'))
    response.set_cookie('username', '', expires =0)
    response.set_cookie('password', '', expires =0)
    return response


# urls have the form of scheme://hostname/route
# scheme = http
# hostname = 127.0.0.1:5000
# route = /example
@app.route('/example')
def example():
    text = 'example'
    return text

@app.route('/message/<int:message_id>', methods = ['POST'])
def delete_message(message_id):
    language = request.cookies.get('language', 'en')
    username, password, is_logged_in = check()
    if not is_logged_in:
        return translation.sentences[language]["must_be_logged_in_to_delete_message"]

    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()

    # Check if the current user owns the message
    sql_check_owner = """
    SELECT username FROM messages WHERE id=?;
    """
    cur.execute(sql_check_owner, [message_id])
    result = cur.fetchone()

    if result is None:
        con.close()
        return translation.sentences[language]["message_not_found"]

    message_owner = result[0]
    if message_owner != username:
        con.close()
        return translation.sentences[language]["no_permission_to_delete_message"]

    # Proceed to delete the message
    sql_delete = """
    DELETE FROM messages WHERE id=?;
    """
    cur.execute(sql_delete, [message_id])
    con.commit()
    con.close()
    return redirect('/')

@app.route('/create_message', methods=['GET', 'POST'])
def create_message():
    user_id = None
    language = request.cookies.get('language', 'en')
    username, password, is_logged_in = check()
    if is_logged_in: 
        user_id = db_check_username(username)

    if request.method == 'POST':
        if not is_logged_in:
            return translation.sentences[language]["must_be_logged_in_to_create_message"]
        # Logic to handle message creation
        user_id = db_check_username(username)
        text = request.form.get('text')
        con = sqlite3.connect('twitter_clone.db')
        cur = con.cursor()
        sql = """
        INSERT INTO messages (username, text, user_id, timestamp) VALUES (?, ?, ?, datetime('now'));
        """
        cur.execute(sql, [username, text, user_id])
        con.commit()
        con.close()
        return redirect('/')
    return render_template('create_message.html', username=username, is_logged_in=is_logged_in, user_id=user_id, translation=translation.sentences,
        language=language)

@app.route('/delete_user', methods=['GET', 'POST'])
def delete_user():
    user_id = None
    language = request.cookies.get('language', 'en')
    username, password, is_logged_in = check()
    if not is_logged_in:
        return translation.sentences[language]["you_must_be_logged_in_to_delete_a_user"]
    if is_logged_in: 
        user_id = db_check_username(username)
    if request.method == 'POST':
        # Logic to handle user deletion
        con = sqlite3.connect('twitter_clone.db')
        cur = con.cursor()
        sql = """
        DELETE FROM users WHERE username=?;
        """
        cur.execute(sql, [username])
        con.commit()
        con.close()
        response = make_response(redirect('/'))
        response.set_cookie('username', '', expires=0)
        response.set_cookie('password', '', expires=0)
        return response

    return render_template('delete_user.html', username=username, is_logged_in=is_logged_in, user_id=user_id, translation=translation.sentences,
        language=language)

@app.route('/create_user', methods=['GET', 'POST'])
def create_user():
    user_id = None
    language = request.cookies.get('language', 'en')
    username, password, is_logged_in = check()
    if is_logged_in:
        return translation.sentences[language]["you_are_already_logged_in"]

    if request.method == 'POST':
        # Logic to handle user creation
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        age = request.form.get('age')

        if password != confirm_password:
            return translation.sentences[language]["passwords_do_not_match"]

        already_exists = db_check_username(username)
        if already_exists:
            return translation.sentences[language]["username_already_exists"]

        con = sqlite3.connect('twitter_clone.db')
        cur = con.cursor()
        sql = """
        INSERT INTO users (username, password, age) VALUES (?, ?, ?);
        """
        cur.execute(sql, [username, password, age])
        con.commit()
        con.close()
        response = make_response(redirect('/'))
        response.set_cookie('username', username)
        response.set_cookie('password', password)
        return response

    return render_template('create_user.html', translation=translation.sentences,
        language=language)

@app.route('/profile/<int:profile_id>', methods=['GET', 'POST'])
def profile(profile_id):
    user_id = None
    language = request.cookies.get('language', 'en')
    username, password, is_logged_in = check()
    if not is_logged_in:
        return translation.sentences[language]["must_be_logged_in_to_view_profile"]
    if is_logged_in:
        user_id = db_check_username(username)
    if request.method == 'POST':
        if profile_id != db_check_username(username):
            return translation.sentences[language]["can_only_update_own_profile"]
        # Logic to handle profile update
        new_description = request.form.get('description')
        con = sqlite3.connect('twitter_clone.db')
        cur = con.cursor()
        sql = """
        UPDATE users SET description=? WHERE id=?;
        """
        cur.execute(sql, [new_description, profile_id])
        con.commit()
        con.close()
        return redirect(url_for('profile', user_id=profile_id))

    con = sqlite3.connect('twitter_clone.db')
    cur = con.cursor()
    sql_user = """
    SELECT username, age, description FROM users WHERE id=?;
    """
    cur.execute(sql_user, [profile_id])
    user_info = cur.fetchone()

    if user_info is None:
        con.close()
        return translation.sentences[language]["user_not_found"]

    user_username, user_age, user_description = user_info

    sql_messages = """
    SELECT text, timestamp FROM messages WHERE user_id=? ORDER BY timestamp DESC LIMIT 10;
    """
    cur.execute(sql_messages, [profile_id])
    recent_messages = [
        {
            'text': linkify_mentions(sanitize_html(row[0])),  # Sanitize and then apply linkify_mentions
            'timestamp': row[1]
        }
        for row in cur.fetchall()
    ]
    con.close()

    return render_template('profile.html', user_username=user_username, age=user_age, description=user_description, 
                           username=username, user_id=user_id, is_logged_in=is_logged_in, 
                           recent_messages=recent_messages, linkify_mentions=linkify_mentions,
                           profile_id=profile_id, translation=translation.sentences,
        language=language)

@app.route('/change_password', methods=['GET', 'POST'])
def change_password():
    user_id = None
    language = request.cookies.get('language', 'en')
    username, password, is_logged_in = check()
    if not is_logged_in:
        return translation.sentences[language]["must_be_logged_in_to_change_password"]
    if is_logged_in: 
        user_id = db_check_username(username)
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if current_password != password:
            return render_template('change_password.html', error_message="Current password is incorrect.", username=username, is_logged_in=is_logged_in, user_id=user_id, translation=translation.sentences,
        language=language)

        if new_password != confirm_password:
            return render_template('change_password.html', error_message="New passwords do not match.", username=username, is_logged_in=is_logged_in, user_id=user_id, translation=translation.sentences,
        language=language)

        con = sqlite3.connect('twitter_clone.db')
        cur = con.cursor()
        sql = """
        UPDATE users SET password=? WHERE username=?;
        """
        cur.execute(sql, [new_password, username])
        con.commit()
        con.close()

        return redirect('/')

    return render_template('change_password.html', username=username, is_logged_in=is_logged_in, user_id=user_id, translation=translation.sentences,
        language=language)

@app.route('/switch_language', methods=['POST'])
def switch_language():
    language = request.form.get('language', 'en')
    response = make_response(redirect('/'))
    response.set_cookie('language', language)
    return response

app.run()

#our next and last task :
#session "persistence"
#website knows who you are once you login in until end of session
#we do this using cookies
#cookies is information stores in the web browser
#we will store the username/password inside the web browser
