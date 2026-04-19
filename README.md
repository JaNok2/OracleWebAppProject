# Restaurant Reservation App

Web app for managing restaurant reservations. Built with Flask and Oracle Database.
Also generates PDF reports (plain list, grouped by date, and a monthly chart).

## What it does

- Add, edit, delete reservations
- Search by customer name or phone
- Generate PDF reports with ReportLab + matplotlib
- Stores data in Oracle DB (customers + reservations with foreign keys)

## Stack

- Python 3.10+, Flask 3
- Oracle Database (via `oracledb`)
- ReportLab + matplotlib for PDFs
- Jinja2 templates

## How to run

### 1. Install

```bash
git clone https://github.com/JaNok2/OracleWebAppProject.git
cd OracleWebAppProject

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Set up Oracle

Create a user and run the schema:

```sql
CREATE USER restaurant_user IDENTIFIED BY your_password;
GRANT CONNECT, RESOURCE, CREATE SESSION TO restaurant_user;
ALTER USER restaurant_user QUOTA UNLIMITED ON USERS;
```

Then as that user:

```bash
sqlplus restaurant_user/your_password@//localhost:1521/ORCLPDB1 @schema.sql
```

`schema.sql` creates the tables and adds a few sample reservations.

### 3. Configure

```bash
cp .env.example .env
```

Open `.env` and fill in your DB password and Flask secret.

### 4. Start

```bash
python app.py
```

Open http://127.0.0.1:5000.

## Routes

| Path                          | What it does                          |
| ----------------------------- | ------------------------------------- |
| `/`                           | List all reservations                 |
| `/manager`                    | Add / delete / update / search        |
| `/edit_reservation`           | Edit one reservation                  |
| `/choose_report`              | Pick which PDF report to generate     |
| `/pdf_report/1`               | Download: full reservation list       |
| `/pdf_report/2`               | Download: grouped by date             |
| `/pdf_report/3`               | Download: monthly chart               |

## Notes

- DB password and Flask secret live in `.env` (not committed)
- All SQL uses bound parameters — no string concatenation
