import openpyxl
from openpyxl import Workbook
import random
from datetime import date, timedelta

wb = Workbook()
ws = wb.active
ws.title = "Teachers"

headers = ['username', 'first_name', 'last_name', 'email', 'phone', 
           'employee_id', 'qualification', 'joining_date']
ws.append(headers)

first_names = ['Rajesh', 'Sunita', 'Anil', 'Meena', 'Vijay', 'Kavita', 'Sanjay', 'Rekha',
               'Deepak', 'Anita', 'Manoj', 'Seema', 'Rakesh', 'Poonam', 'Ashok']
last_names = ['Sharma', 'Gupta', 'Singh', 'Verma', 'Yadav', 'Patel', 'Kumar', 'Jain']
qualifications = ['B.Ed', 'M.Ed', 'M.Sc', 'M.A', 'B.Sc', 'Ph.D']

for i in range(1, 31):  # 30 teachers
    fname = random.choice(first_names)
    lname = random.choice(last_names)
    username = f"teacher{i:02d}"
    email = f"{username}@school.com"
    phone = f"99{random.randint(10000000, 99999999)}"
    emp_id = f"EMP{i:04d}"
    qual = random.choice(qualifications)
    join_date = date(2020, 1, 1) + timedelta(days=random.randint(0, 1500))
    
    ws.append([username, fname, lname, email, phone, emp_id, qual, 
            join_date.strftime('%Y-%m-%d')])

wb.save('teachers_import.xlsx')
print("Created: teachers_import.xlsx")