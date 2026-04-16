# 🎓 College Attendance System Using Barcode

A **Smart Attendance Management System** built using **Python Flask** that allows students to mark attendance by scanning their **barcode / QR code** using a camera.  
The system also provides an **Admin Dashboard** for managing students and attendance records.

This project helps automate attendance in colleges and reduces manual work.

---

## 🚀 Features

- 📷 **Barcode / QR Code Scanning**
  - Students can mark attendance by scanning their barcode.

- 🔐 **Admin Authentication**
  - Secure admin login to manage the system.

- 📊 **Admin Dashboard**
  - View attendance records.
  - Manage students.

- ➕ **Add Students**
  - Admin can register new students in the system.

- 📝 **Manual Attendance**
  - Admin can manually mark attendance if scanning fails.

- 📁 **CSV Data Storage**
  - Student and attendance data stored in CSV files.

- 🎨 **Modern UI**
  - Clean and responsive interface built with HTML and CSS.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|--------|
| Python | Backend Programming |
| Flask | Web Framework |
| HTML5 | Frontend Structure |
| CSS3 | UI Styling |
| JavaScript | QR/Barcode Scanner |
| Pandas | Data Handling |
| CSV | Data Storage |

---

## 📂 Project Structure
Attendance-System-Using-Barcode
│
├── app.py
├── requirements.txt
├── students.csv
├── attendance.csv
│
├── templates
│ ├── index.html
│ ├── login.html
│ ├── dashboard.html
│ ├── scan.html
│ ├── add_student.html
│ └── manual_attendance.html
│
├── static
│
└── README.md


2️⃣ Install Required Libraries
pip install -r requirements.txt

3️⃣ Run the Application
python app.py

4️⃣ Open in Browser
http://127.0.0.1:5000

🔑 Default Admin Credentials
Username: admin
Password: 0001
