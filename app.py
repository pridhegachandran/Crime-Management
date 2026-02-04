from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Crime@2025",
    database="crime_project"
)

cursor = db.cursor()

# Home Page
@app.route('/')
def home():
    return render_template('home.html')

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        if user:
            return redirect('/')
        else:
            return "Invalid Credentials"
    return render_template('login.html')

# Signup Page
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        db.commit()
        return redirect('/login')
    return render_template('signup.html')

# Crimes Page
@app.route('/crimes')
def crimes():
    cursor.execute("SELECT * FROM crimes")
    crimes = cursor.fetchall()
    return render_template('crimes.html', crimes=crimes)

@app.route('/add_crime', methods=['POST'])
def add_crime():
    crime_type = request.form['crime_type']
    description = request.form['description']
    date = request.form['date']
    cursor.execute("INSERT INTO crimes (crime_type, description, date) VALUES (%s, %s, %s)", (crime_type, description, date))
    db.commit()
    return redirect('/crimes')

@app.route('/delete_crime/<int:id>')
def delete_crime(id):
    cursor.execute("DELETE FROM criminals WHERE crime_id = %s", (id,))
    db.commit()
    cursor.execute("DELETE FROM crimes WHERE id = %s", (id,))
    db.commit()
    return redirect('/crimes')

# Criminals Page
@app.route('/criminals')
def criminals():
    cursor.execute("SELECT criminals.id, criminals.name, crimes.crime_type FROM criminals JOIN crimes ON criminals.crime_id = crimes.id")
    criminals = cursor.fetchall()
    cursor.execute("SELECT id, crime_type FROM crimes")
    crimes = cursor.fetchall()
    return render_template('criminals.html', criminals=criminals, crimes=crimes)

@app.route('/add_criminal', methods=['POST'])
def add_criminal():
    name = request.form.get('name')
    crime_id = request.form.get('crime_id')

    if not name or not crime_id:
        cursor.execute("SELECT criminals.id, criminals.name, crimes.crime_type FROM criminals JOIN crimes ON criminals.crime_id = crimes.id")
        criminals = cursor.fetchall()
        cursor.execute("SELECT id, crime_type FROM crimes")
        crimes = cursor.fetchall()
        return render_template('criminals.html', criminals=criminals, crimes=crimes, error="Missing name or crime ID")

    try:
        cursor.execute("INSERT INTO criminals (name, crime_id) VALUES (%s, %s)", (name, crime_id))
        db.commit()
    except Exception as e:
        return f"Error adding criminal: {str(e)}", 500

    return redirect('/criminals')

@app.route('/delete_criminal/<int:id>')
def delete_criminal(id):
    try:
        cursor.execute("SELECT * FROM cases WHERE criminal_id = %s", (id,))
        if cursor.fetchone():
            return "Cannot delete: Criminal is linked to existing case(s).", 400

        cursor.execute("DELETE FROM criminals WHERE id = %s", (id,))
        db.commit()
    except Exception as e:
        return f"Error deleting criminal: {str(e)}", 500
    return redirect('/criminals')

# Officers Page
@app.route('/officers')
def officers():
    cursor.execute("SELECT * FROM officers")
    officers = cursor.fetchall()
    return render_template('officers.html', officers=officers)

@app.route('/add_officer', methods=['POST'])
def add_officer():
    name = request.form['name']
    rank = request.form['rank']
    cursor.execute("INSERT INTO officers (name, `rank`) VALUES (%s, %s)", (name, rank))
    db.commit()
    return redirect('/officers')

@app.route('/delete_officer/<int:id>')
def delete_officer(id):
    cursor.execute("DELETE FROM officers WHERE id = %s", (id,))
    db.commit()
    return redirect('/officers')

# Cases Page
@app.route('/cases')
def cases():
    cursor.execute("""
        SELECT cases.id, cases.title, officers.name, criminals.name, cases.status
        FROM cases 
        JOIN officers ON cases.officer_id = officers.id 
        JOIN criminals ON cases.criminal_id = criminals.id
    """)
    cases = cursor.fetchall()

    cursor.execute("SELECT id, name FROM officers")
    officers = cursor.fetchall()
    cursor.execute("SELECT id, name FROM criminals")
    criminals = cursor.fetchall()
    return render_template('cases.html', cases=cases, officers=officers, criminals=criminals)

@app.route('/add_case', methods=['POST'])
def add_case():
    title = request.form['title']
    officer_id = request.form['officer_id']
    criminal_id = request.form['criminal_id']
    status = request.form['status']
    cursor.execute("INSERT INTO cases (title, officer_id, criminal_id, status) VALUES (%s, %s, %s, %s)", (title, officer_id, criminal_id, status))
    db.commit()
    return redirect('/cases')

@app.route('/delete_case/<int:id>')
def delete_case(id):
    cursor.execute("DELETE FROM cases WHERE id = %s", (id,))
    db.commit()
    return redirect('/cases')

if __name__ == '__main__':
    app.run(debug=True)
