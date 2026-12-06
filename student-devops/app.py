import os
import mysql.connector
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)


def connect():
    return mysql.connector.connect(
        host='db', user='student', password=os.environ['DB_PASSWORD'],
        database='students'
    )


@app.route('/', methods=['GET', 'POST'])
def home():
    db = connect()
    cursor = db.cursor()
    if request.method == 'POST':
        cursor.execute('INSERT INTO records (name, reg) VALUES (%s, %s)',
                       (request.form['name'], request.form['reg']))
        db.commit()
        cursor.close()
        db.close()
        return redirect('/')
    cursor.execute('SELECT name, reg FROM records ORDER BY id DESC')
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template_string('''
    <title>Student Management</title>
    <h1>Student Record Management</h1>
    <form method="post">
    <input name="name" placeholder="Name" required>
    <input name="reg" placeholder="Registration" required>
    <button type="submit">Add Student</button></form>
    <h2>Student Records</h2><table border="1">
    <tr><th>Name</th><th>Registration</th></tr>
    {% for name, reg in rows %}<tr><td>{{ name }}</td>
    <td>{{ reg }}</td></tr>{% endfor %}</table>
    ''', rows=rows)
