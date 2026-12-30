import openpyxl
from openpyxl import Workbook
import random
from datetime import date, timedelta

wb = Workbook()
ws = wb.active
ws.title = "Students"

# Headers
headers = ['username', 'first_name', 'last_name', 'email', 'phone', 
           'admission_number', 'roll_number', 'class_name', 'section_name', 
           'date_of_birth', 'gender']
ws.append(headers)

# Sample data
first_names = ['Rahul', 'Priya', 'Amit', 'Neha', 'Vikram', 'Anjali', 'Rohan', 'Sneha', 
               'Arjun', 'Kavya', 'Suresh', 'Pooja', 'Karan', 'Divya', 'Manish', 'Ritu']
last_names = ['Sharma', 'Singh', 'Kumar', 'Patel', 'Gupta', 'Verma', 'Yadav', 'Jain',
              'Mishra', 'Reddy', 'Nair', 'Das', 'Chopra', 'Malhotra', 'Bansal']
classes = ['Class 1', 'Class 2', 'Class 3', 'Class 4', 'Class 5', 
           'Class 6', 'Class 7', 'Class 8', 'Class 9', 'Class 10']
sections = ['A', 'B']
genders = ['male', 'female']

for i in range(1, 151):  # 150 students
    fname = random.choice(first_names)
    lname = random.choice(last_names)
    username = f"{fname.lower()}{i:03d}"
    email = f"{username}@school.com"
    phone = f"98{random.randint(10000000, 99999999)}"
    adm_no = f"ADM{i:04d}"
    roll = str(random.randint(1, 40))
    cls = random.choice(classes)
    sec = random.choice(sections)
    # Random DOB between 2010-2018
    dob = date(2010, 1, 1) + timedelta(days=random.randint(0, 2500))
    gender = random.choice(genders)
    
    ws.append([username, fname, lname, email, phone, adm_no, roll, cls, sec, 
            dob.strftime('%Y-%m-%d'), gender])

wb.save('students_import.xlsx')
print("File created: students_import.xlsx")