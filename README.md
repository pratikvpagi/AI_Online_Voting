
# 🗳️ Blockchain-Based Secure Online Voting System

A secure, transparent online voting system combining **Flask**, **Node.js**, **SQLAlchemy**, and **blockchain technology** to ensure vote integrity, voter authentication, and real-time security monitoring.

---

## 🔒 Key Features

* ✅ **Blockchain-backed vote storage** for immutability and transparency
* 🗂️ **Multi-constituency support** with real-time vote statistics
* 🔐 **Two-step voter verification** before vote casting
* 📊 **Admin dashboard** with blockchain explorer and analytics
* 🛡️ **Security**: XSS, SQL Injection, Brute Force protection, and live alerts
* 👥 **Dual screen setup**: Separate interfaces for Admin and Voter
* 🧾 **Blockchain explorer** to verify and audit all stored votes

---

## 🏛️ System Architecture

The system is split into two major components:

1. **Node.js Frontend Server**

   * Handles login and UI
   * Communicates with the backend via REST APIs

2. **Flask Backend Server**

   * Handles core voting logic
   * Stores votes in SQLite + Blockchain
   * Detects and alerts suspicious activities

---

## ⚙️ Installation Requirements

* Python 3.7+
* Node.js 14+
* SQLite (included with Python)
* `pip` and `npm` (Python & Node.js package managers)

---

## 🚀 Setup Instructions

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/gagan1j/online-voting-system.git
cd blockchain-voting-system
git checkout -b 3.0.0 origin/3.0.0
```

---

### 2️⃣ Flask Backend Setup

```bash
# Create and activate virtual environment
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

# Install Python dependencies
pip install flask flask-sqlalchemy

# Initialize DB with sample data
python initialize_db.py

```

---

### 3️⃣ Node.js Frontend Setup

```bash
# Install Node.js dependencies
npm install express multer cors
```

---

### 4️⃣ Run Servers

```bash
# Terminal 1 - Flask Backend
python app.py

# Terminal 2 - Node.js Frontend
node server.js
```

---

## 🌐 Accessing the App

Open a browser and go to:

```
http://localhost:3000
```

Login to the system and proceed based on role.

---

## 🧑‍💼 Admin Usage

1. **Login** using default credentials

   * Username: `admin`
   * Password: `admin123` (⚠️ Change for production)
2. Access the **dashboard**, verify voters, and track stats
3. Use the **Blockchain Explorer** to verify integrity
4. View **alerts** for suspicious activities

---

## 🗳️ Voting Process

1. Admin verifies the voter's ID
2. If valid and unvoted, the voter screen is enabled
3. Voter selects candidate and submits the vote
4. Vote is securely recorded in both DB and Blockchain
5. Screen returns to Admin Dashboard

---

## 🧠 Blockchain Implementation

* SHA-256 Hashing
* Proof-of-Work (configurable difficulty)
* Block contains multiple votes
* Tamper detection via chain verification
* Votes stored to a `blockchain_data.json` file
* Blockchain integrity check in Admin panel

---

## 🛡️ Security Measures

* ✅ Content Security Policy (CSP) headers
* 🛑 XSS protection and attack detection
* 🔐 SQL Injection filtering with real-time alerts
* 🧠 Brute-force attack detection and lockout
* 📧 Email notifications for all suspicious activities
* 📈 Network IDS (`nids_sniffer.py`) monitoring TCP traffic

**Examples:**

* SQLi Attempt:
  `http://localhost:5000/search?query=' OR 1=1 --`
  *Triggers email alert with query and timestamp*

* XSS Attempt:
  `http://127.0.0.1:5000/search?query=<script>alert(1)</script>`
  *Logs and alerts via email*

---

## 🔧 Troubleshooting

| Issue                   | Solution                                                     |
| ----------------------- | ------------------------------------------------------------ |
| DB not initialized      | Run `python initialize_db.py`                                |
| Node server fails       | Run `npm install`                                            |
| Admin login fails       | Ensure credentials are correct and session is active         |
| Blockchain not updating | Ensure correct hash/linking and check `blockchain_data.json` |

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).

---

## 👥 Contributors

* Gagan J ([gagan1j](https://github.com/gagan1j))
* Thanmayee ([thanmayees](https://github.com/thanmayees))
* Shankar ([shankars2002](https://github.com/shankars2002))

🎉 Contributions are welcome! Feel free to submit pull requests.

---
