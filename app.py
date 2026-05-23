from flask import Flask, render_template, request, redirect, session
from datetime import datetime
import mysql.connector


# =========================
# FLASK APP CONFIGURATION
# =========================

app = Flask(__name__)

app.secret_key = "food_secret"


# =========================
# DATABASE CONNECTION
# =========================

db = mysql.connector.connect(

    host="localhost",

    user="root",

    password="20July2005#",

    database="food_donation"
)

cursor = db.cursor()


# =========================
# HOME PAGE
# =========================

@app.route('/')
def home():

    return render_template('index.html')


# =========================
# DONOR HOME PAGE
# =========================

@app.route('/donor')
def donor():

    if 'hotel' not in session:

        return redirect('/hotel_login')

    return render_template('donor_home.html')


# =========================
# NGO HOME PAGE
# =========================

@app.route('/ngo_home')
def ngo_home():

    if 'ngo' not in session:

        return redirect('/ngo_login')

    return render_template('ngo_home.html')


# =========================
# HOTEL REGISTER
# =========================

@app.route('/hotel_register', methods=['GET', 'POST'])
def hotel_register():

    if request.method == 'POST':

        hotel_name = request.form['hotel_name']

        address = request.form['address']

        contact = request.form['contact']

        username = request.form['username']

        # CHECK EXISTING USERNAME

        check_query = """
        SELECT * FROM hotels
        WHERE username = %s
        """

        cursor.execute(check_query, (username,))

        existing_user = cursor.fetchone()

        if existing_user:

            return """
            <center>
                <h2>Username Already Exists</h2>
            </center>
            """

        password = request.form['password']

        query = """
        INSERT INTO hotels
        (
            hotel_name,
            address,
            contact,
            username,
            password
        )

        VALUES (%s, %s, %s, %s, %s)
        """

        values = (

            hotel_name,

            address,

            contact,

            username,

            password
        )

        cursor.execute(query, values)

        db.commit()

        return redirect('/hotel_login')

    return render_template('hotel_register.html')


# =========================
# HOTEL LOGIN
# =========================

@app.route('/hotel_login', methods=['GET', 'POST'])
def hotel_login():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        query = """
        SELECT * FROM hotels
        WHERE username = %s
        AND password = %s
        """

        values = (

            username,

            password
        )

        cursor.execute(query, values)

        hotel = cursor.fetchone()

        if hotel:

            session['hotel'] = hotel[1]

            session['address'] = hotel[2]

            session['contact'] = hotel[3]

            return redirect('/donor')

        else:

            return """
            <center>
                <h2>Invalid Hotel Login</h2>
            </center>
            """

    return render_template('hotel_login.html')


# =========================
# NGO REGISTER
# =========================

@app.route('/ngo_register', methods=['GET', 'POST'])
def ngo_register():

    if request.method == 'POST':

        ngo_name = request.form['ngo_name']

        address = request.form['address']

        contact = request.form['contact']

        username = request.form['username']

        # CHECK EXISTING USERNAME

        check_query = """
        SELECT * FROM ngos
        WHERE username = %s
        """

        cursor.execute(check_query, (username,))

        existing_user = cursor.fetchone()

        if existing_user:

            return """
            <center>
                <h2>Username Already Exists</h2>
            </center>
            """

        password = request.form['password']

        query = """
        INSERT INTO ngos
        (
            ngo_name,
            address,
            contact,
            username,
            password
        )

        VALUES (%s, %s, %s, %s, %s)
        """

        values = (

            ngo_name,

            address,

            contact,

            username,

            password
        )

        cursor.execute(query, values)

        db.commit()

        return redirect('/ngo_login')

    return render_template('ngo_register.html')


# =========================
# NGO LOGIN
# =========================

@app.route('/ngo_login', methods=['GET', 'POST'])
def ngo_login():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        query = """
        SELECT * FROM ngos
        WHERE username = %s
        AND password = %s
        """

        values = (

            username,

            password
        )

        cursor.execute(query, values)

        ngo = cursor.fetchone()

        if ngo:

            session['ngo'] = ngo[1]

            session['ngo_address'] = ngo[2]

            session['ngo_contact'] = ngo[3]

            return redirect('/ngo_home')

        else:

            return """
            <center>
                <h2>Invalid NGO Login</h2>
            </center>
            """

    return render_template('ngo_login.html')


# =========================
# DONATE FOOD PAGE
# =========================

@app.route('/donate', methods=['GET', 'POST'])
def donate():

    if 'hotel' not in session:

        return redirect('/hotel_login')

    if request.method == 'POST':

        food_details = request.form['food_details']

        quantity = request.form['quantity']

        place_name = session['hotel']

        address = session['address']

        pickup_time = request.form['pickup_time']

        posted_time = datetime.now().strftime(
            "%d-%m-%Y %I:%M %p"
        )

        contact = session['contact']

        status = "Available"

        created_at = datetime.now()

        query = """
        INSERT INTO donations
        (
            food_details,
            quantity,
            place_name,
            address,
            pickup_time,
            posted_time,
            contact,
            status,
            created_at
        )

        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (

            food_details,

            quantity,

            place_name,

            address,

            pickup_time,

            posted_time,

            contact,

            status,

            created_at
        )

        cursor.execute(query, values)

        db.commit()

        return render_template(

            'success.html',

            place_name=place_name
        )

    return render_template('donate.html')


# =========================
# VIEW ALL DONATIONS
# =========================

@app.route('/view_donations')
def view_donations():

    if 'ngo' not in session:

        return redirect('/ngo_login')

    search = request.args.get('search')

    # DELETE OLD AVAILABLE DONATIONS

    delete_query = """
    DELETE FROM donations
    WHERE status = 'Available'
    AND created_at < NOW() - INTERVAL 1 DAY
    """

    cursor.execute(delete_query)

    db.commit()

    unavailable_query = """
    UPDATE donations
    SET status = 'Unavailable'
    WHERE status = 'Available'
    AND pickup_time < CURTIME()
    """

    cursor.execute(unavailable_query)

    db.commit()

    # SEARCH FUNCTIONALITY

    if search:

        query = """
        SELECT * FROM donations
        WHERE place_name LIKE %s
        OR address LIKE %s
        ORDER BY id DESC
        """

        values = (

            "%" + search + "%",

            "%" + search + "%"
        )

        cursor.execute(query, values)

    else:

        cursor.execute("""
        SELECT * FROM donations
        ORDER BY id DESC
        """)

    donations = cursor.fetchall()

    # DASHBOARD COUNTS

    cursor.execute("""
    SELECT COUNT(*) FROM donations
    """)

    total = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*) FROM donations
    WHERE status = 'Available'
    """)

    available = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*) FROM donations
    WHERE status = 'Collected'
    """)

    collected = cursor.fetchone()[0]

    return render_template(

        'view.html',

        donations=donations,

        total=total,

        available=available,

        collected=collected
    )


# =========================
# VIEW MY DONATIONS
# =========================

@app.route('/my_donations/<place>')
def my_donations(place):

    if 'hotel' not in session:

        return redirect('/hotel_login')
    

    query = """
    SELECT * FROM donations
    WHERE place_name = %s
    ORDER BY id DESC
    """

    cursor.execute(query, (place,))

    donations = cursor.fetchall()

    return render_template(

        'my_donations.html',

        donations=donations
    )


# =========================
# MARK AS BOOKED
# =========================

@app.route('/book/<int:id>', methods=['POST'])
def book(id):

    if 'ngo' not in session:

        return redirect('/ngo_login')

    ngo_name = session['ngo']

    query = """
    UPDATE donations
    SET status = 'Booked',
        booked_by = %s
    WHERE id = %s
    """

    cursor.execute(query, (ngo_name, id))

    db.commit()

    # GET HOTEL NAME

    cursor.execute("""
    SELECT place_name
    FROM donations
    WHERE id = %s
    """, (id,))

    hotel_name = cursor.fetchone()[0]


    # INSERT NOTIFICATION FOR HOTEL

    notification = """
    INSERT INTO notifications
    (username, message)

    VALUES (%s, %s)
    """

    message = f"{session['ngo']} booked your donation."

    cursor.execute(
        notification,
        (hotel_name, message)
    )

    db.commit()

    return redirect('/view_donations')

# =========================
# MARK AS COLLECTED
# =========================

@app.route('/collect/<int:id>', methods=['POST'])
def collect(id):

    if 'ngo' in session:

        # UPDATE STATUS

        query = """
        UPDATE donations
        SET status = 'Collected'
        WHERE id = %s
        """

        cursor.execute(query, (id,))

        db.commit()


        # GET HOTEL NAME

        cursor.execute("""
        SELECT place_name
        FROM donations
        WHERE id = %s
        """, (id,))

        hotel_name = cursor.fetchone()[0]


        # INSERT NOTIFICATION

        notification = """
        INSERT INTO notifications
        (username, message)

        VALUES (%s, %s)
        """

        message = (
            f"{session['ngo']} collected your donation."
        )

        cursor.execute(
            notification,
            (hotel_name, message)
        )

        db.commit()

    return redirect('/view_donations')
# =========================
# DONATION HISTORY
# =========================

@app.route('/history')
def history():

    if 'ngo' not in session:

        return redirect('/ngo_login')

    query = """
    SELECT * FROM donations
    WHERE status = 'Collected'
    ORDER BY id DESC
    """

    cursor.execute(query)

    donations = cursor.fetchall()

    return render_template(

        'history.html',

        donations=donations
    )

@app.route('/accept/<int:id>', methods=['POST'])
def accept(id):

    if 'hotel' not in session:

        return redirect('/hotel_login')

    query = """
    UPDATE donations
    SET status = 'Accepted'
    WHERE id = %s
    """

    cursor.execute(query, (id,))

    db.commit()

    # GET NGO NAME

    cursor.execute("""
    SELECT booked_by
    FROM donations
    WHERE id = %s
    """, (id,))

    ngo_name = cursor.fetchone()[0]


    # INSERT NGO NOTIFICATION

    notification = """
    INSERT INTO notifications
    (username, message)

    VALUES (%s, %s)
    """

    message = f"{session['hotel']} accepted your booking."

    cursor.execute(
        notification,
        (ngo_name, message)
    )

    db.commit()

    return redirect(
        f"/my_donations/{session['hotel']}"
    )

@app.route('/notifications')
def notifications():

    if 'hotel' in session:

        username = session['hotel']

    elif 'ngo' in session:

        username = session['ngo']

    else:

        return redirect('/')

    query = """
    SELECT * FROM notifications
    WHERE username = %s
    ORDER BY id DESC
    """

    cursor.execute(query, (username,))

    notifications = cursor.fetchall()

    return render_template(

        'notifications.html',

        notifications=notifications
    )

# =========================
# LOGOUT
# =========================

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')


# =========================
# RUN FLASK APP
# =========================

if __name__ == '__main__':

    app.run(debug=True)