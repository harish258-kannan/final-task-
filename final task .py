import mysql.connector
from abc import ABC, abstractmethod
from functools import reduce
from datetime import datetime

# ---------------- DATABASE CONNECTION ----------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="your_password",
    database="expense_db"
)

cursor = conn.cursor()

# ---------------- ABSTRACT CLASS ----------------
class BaseManager(ABC):

    @abstractmethod
    def show_menu(self):
        pass


# ---------------- USER CLASS ----------------
class User(BaseManager):

    def __init__(self, name):
        self.__name = name   # Encapsulation

    def add_user(self):
        query = "INSERT INTO users (name) VALUES (%s)"
        cursor.execute(query, (self.__name,))
        conn.commit()
        print(f"User '{self.__name}' added successfully!")

    def get_user_id(self):
        query = "SELECT user_id FROM users WHERE name=%s"
        cursor.execute(query, (self.__name,))
        return cursor.fetchone()[0]

    def show_menu(self):
        print("User Menu Loaded")


# ---------------- EXPENSE CLASS ----------------
class Expense(User):

    def __init__(self, name):
        super().__init__(name)   # super() usage

    # ---------------- ADD EXPENSE ----------------
    def add_expense(self, amount, category, desc, date):
        user_id = self.get_user_id()

        query = """
        INSERT INTO expenses (user_id, amount, category, description, date)
        VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (user_id, amount, category, desc, date))
        conn.commit()

        print("Expense Added Successfully!")

    # ---------------- VIEW EXPENSE ----------------
    def view_expenses(self):
        user_id = self.get_user_id()

        query = """
        SELECT u.name, e.amount, e.category, e.description, e.date
        FROM users u
        JOIN expenses e ON u.user_id = e.user_id
        WHERE u.user_id = %s
        """
        cursor.execute(query, (user_id,))
        data = cursor.fetchall()

        for row in data:
            print(row)

        return data

    # ---------------- FILTER EXPENSE ----------------
    def filter_by_category(self, category):
        data = self.view_expenses()

        filtered = list(filter(lambda x: x[2] == category, data))
        print("Filtered by category:", filtered)

    def filter_by_date(self, date):
        data = self.view_expenses()

        filtered = [x for x in data if str(x[4]) == date]
        print("Filtered by date:", filtered)

    # ---------------- TOTAL EXPENSE ----------------
    def total_expense(self):
        data = self.view_expenses()

        amounts = list(map(lambda x: x[1], data))
        total = reduce(lambda a, b: a + b, amounts, 0)

        print("Total Expense:", total)

    # ---------------- CATEGORY WISE ----------------
    def category_wise(self):
        data = self.view_expenses()

        result = {
            cat: sum(x[1] for x in data if x[2] == cat)
            for cat in set(x[2] for x in data)
        }

        print("Category Wise Spending:", result)

    # ---------------- DELETE ----------------
    def delete_expense(self, exp_id):
        query = "DELETE FROM expenses WHERE exp_id=%s"
        cursor.execute(query, (exp_id,))
        conn.commit()
        print("Deleted successfully!")

    # ---------------- UPDATE ----------------
    def update_expense(self, exp_id, amount):
        query = "UPDATE expenses SET amount=%s WHERE exp_id=%s"
        cursor.execute(query, (amount, exp_id))
        conn.commit()
        print("Updated successfully!")

    # ---------------- MONTHLY REPORT ----------------
    def monthly_report(self):
        data = self.view_expenses()

        report = {}

        for row in data:
            month = row[4].strftime("%Y-%m")
            report[month] = report.get(month, 0) + row[1]

        print("Monthly Report:", report)

    # ---------------- HIGHEST EXPENSE ----------------
    def highest_expense(self):
        data = self.view_expenses()

        highest = reduce(lambda a, b: a if a[1] > b[1] else b, data)
        print("Highest Expense:", highest)

    # ---------------- SMART INSIGHT ----------------
    def smart_insight(self):
        data = self.view_expenses()

        category_totals = {}

        for row in data:
            category_totals[row[2]] = category_totals.get(row[2], 0) + row[1]

        highest_category = max(category_totals, key=category_totals.get)

        print(f"⚠️ You are spending too much on {highest_category}!")


# ---------------- RUN PROGRAM ----------------
name = input("Enter your name: ")

user = Expense(name)

while True:
    print("\n1.Add User\n2.Add Expense\n3.View\n4.Filter Cat\n5.Filter Date\n6.Total\n7.Category Wise\n8.Delete\n9.Update\n10.Monthly\n11.Highest\n12.Insight\n13.Exit")

    choice = input("Enter choice: ")

    if choice == "1":
        user.add_user()

    elif choice == "2":
        amt = float(input("Amount: "))
        cat = input("Category: ")
        desc = input("Description: ")
        date = input("Date (YYYY-MM-DD): ")

        user.add_expense(amt, cat, desc, date)

    elif choice == "3":
        user.view_expenses()

    elif choice == "4":
        cat = input("Category: ")
        user.filter_by_category(cat)

    elif choice == "5":
        date = input("Date: ")
        user.filter_by_date(date)

    elif choice == "6":
        user.total_expense()

    elif choice == "7":
        user.category_wise()

    elif choice == "8":
        eid = int(input("Expense ID: "))
        user.delete_expense(eid)

    elif choice == "9":
        eid = int(input("Expense ID: "))
        amt = float(input("New Amount: "))
        user.update_expense(eid, amt)

    elif choice == "10":
        user.monthly_report()

    elif choice == "11":
        user.highest_expense()

    elif choice == "12":
        user.smart_insight()

    elif choice == "13":
        break