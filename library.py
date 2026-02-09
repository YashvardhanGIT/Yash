import mysql.connector
from datetime import date

mydb = mysql.connector.connect(
    user="root",
    host="localhost",
    password="root@jnv",
    database="library"
)

cursor = mydb.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100),
    issued_books VARCHAR(100)
    )""")

cursor.execute("""CREATE TABLE IF NOT EXISTS books (
    book_id INT PRIMARY KEY,
    title VARCHAR(200),
    author VARCHAR(200),
    status VARCHAR(20),
    student_id VARCHAR(10),
    issue_date DATE,
    return_date DATE
)""")

def print_table(data):
    print("\n{:<8} {:<20} {:<18} {:<12} {:<12} {:<12} {:<12}".format(
        "ID", "Title", "Author", "Status",
        "StudentID", "IssueDate", "ReturnDate"
    ))
    print("-" * 95)

    for row in data:
        print("{:<8} {:<20} {:<18} {:<12} {:<12} {:<12} {:<12}".format(
            row[0], row[1], row[2], row[3],
            row[4] if row[4] else "-",
            str(row[5]) if row[5] else "-",
            str(row[6]) if row[6] else "-"
        ))

def add_book():
    try:
        bid = int(input("Enter Book ID: "))
        title = input("Enter Book Title: ")
        author = input("Enter Author Name: ")

        sql = """INSERT INTO books
                 VALUES (%s,%s,%s,'Available',NULL,NULL,NULL)"""

        cursor.execute(sql, (bid, title, author))
        mydb.commit()

        print("Book added successfully!")

    except:
        print("Error! Book ID already exists.")

def display_books():
    cursor.execute("SELECT * FROM books")
    data = cursor.fetchall()

    if data:
        print_table(data)
    else:
        print("No books found.")

def display_available_books():
    cursor.execute("SELECT * FROM books WHERE status='Available'")
    data = cursor.fetchall()

    if data:
        print_table(data)
    else:
        print("No available books.")

def search_by_title():
    title = input("Enter title to search: ")
    cursor.execute("SELECT * FROM books WHERE title=%s", (title,))
    data = cursor.fetchall()

    if data:
        print_table(data)
    else:
        print("Book not found.")

def search_by_author():
    author = input("Enter author name: ")
    cursor.execute("SELECT * FROM books WHERE author=%s", (author,))
    data = cursor.fetchall()

    if data:
        print_table(data)
    else:
        print("No books by this author.")

def issue_book():
    bid = int(input("Enter Book ID to issue: "))
    student = input("Enter Student ID: ")

    cursor.execute("SELECT status FROM books WHERE book_id=%s", (bid,))
    result = cursor.fetchone()

    if result is None:
        print("Book does not exist.")
        return

    if result[0] == "Issued":
        print("Book already issued.")
        return

    # check student exists
    cursor.execute("SELECT issued_books FROM students WHERE student_id=%s", (student,))
    stu = cursor.fetchone()

    if stu is None:
        print("Student does not exist.")
        return

    cursor.execute(
        "SELECT COUNT(*) FROM books WHERE student_id=%s AND status='Issued'",
        (student,)
    )
    count = cursor.fetchone()[0]

    if count >= 2:
        print("Student already has 2 issued books.")
        return

    today = date.today()

    # update books table
    cursor.execute("""
        UPDATE books
        SET status='Issued',
            student_id=%s,
            issue_date=%s,
            return_date=NULL
        WHERE book_id=%s
    """, (student, today, bid))

    # update students table
    issued = stu[0]
    if issued:
        new_books = issued + "," + str(bid)
    else:
        new_books = str(bid)

    cursor.execute(
        "UPDATE students SET issued_books=%s WHERE student_id=%s",
        (new_books, student)
    )

    mydb.commit()
    print("Book issued successfully.")


def return_book():
    bid = int(input("Enter Book ID to return: "))

    cursor.execute("SELECT status FROM books WHERE book_id=%s", (bid,))
    result = cursor.fetchone()

    if result is None:
        print("Book does not exist.")
        return

    today = date.today()

    cursor.execute("""
        UPDATE books
        SET status='Available',
            student_id=NULL,
            return_date=%s
        WHERE book_id=%s
    """, (today, bid))

    mydb.commit()
    print("Book returned successfully.")


def update_book_title():
    bid = int(input("Enter Book ID: "))
    new_title = input("Enter new title: ")

    cursor.execute(
        "UPDATE books SET title=%s WHERE book_id=%s",
        (new_title, bid)
    )
    mydb.commit()

    print("Book title updated.")
def add_student():
    sid = input("Enter Student ID: ")
    name = input("Enter Student Name: ")

    cursor.execute(
        "INSERT INTO students VALUES (%s,%s,NULL)",
        (sid, name)
    )
    mydb.commit()

    print("Student added successfully.")

def display_students():
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()

    print("\n{:<12} {:<20} {:<20}".format(
        "StudentID", "Name", "Issued Books"))
    print("-"*55)

    for row in data:
        print("{:<12} {:<20} {:<20}".format(
            row[0], row[1], row[2] if row[2] else "-"
        ))

def delete_book():
    bid = int(input("Enter Book ID to delete: "))

    cursor.execute("DELETE FROM books WHERE book_id=%s", (bid,))
    mydb.commit()

    print("Book deleted successfully.")

def total_books():
    cursor.execute("SELECT COUNT(*) FROM books")
    count = cursor.fetchone()

    print("Total number of books:", count[0])

while True:
    print("\n========== Library Management System ==========")
    print("1. Add Book")
    print("2. Display All Books")
    print("3. Display Available Books")
    print("4. Search Book by Title")
    print("5. Search Book by Author")
    print("6. Issue Book")
    print("7. Return Book")
    print("8. Add Student")
    print("9. Display Students Data")
    print("10. Update Book Title")
    print("11. Delete Book")
    print("12. Total Number of Books")
    print("13. Exit")
    print("==============================================")

    try:
        choice = int(input("Enter your choice: "))
    except:
        print("Please enter a valid number.")
        continue

    if choice == 1:
        add_book()
    elif choice == 2:
        display_books()
    elif choice == 3:
        display_available_books()
    elif choice == 4:
        search_by_title()
    elif choice == 5:
        search_by_author()
    elif choice == 6:
        issue_book()
    elif choice == 7:
        return_book()
    elif choice == 8:
        add_student()
    elif choice == 9:
        display_students()
    elif choice == 10:
        update_book_title()
    elif choice == 11:
        delete_book()
    elif choice == 12:
        total_books()
    elif choice == 13:
        print("Thank you for using Library Management System!")
        break
    else:
        print("Invalid choice! Try again.")
