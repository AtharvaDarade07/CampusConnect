# CampusConnect – Local Setup Guide (Windows 11 + Oracle 26ai Free)

## Prerequisites
- **Oracle AI Database 26ai Free** running on `localhost:1521/FREEPDB1`
- Schema user `CAMPUSCONNECT` created with `CONNECT, RESOURCE` (or equivalent tablespace quota)
- **Python 3.11+**

## 1. Install Python Dependencies
```powershell
cd "c:\Users\darad\OneDrive\Desktop\extra files\ALL Code and evrything\Edi\DBMS-cp"
pip install -r requirements.txt
```

## 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your `CAMPUSCONNECT` password and a random `FLASK_SECRET_KEY`:
```ini
ORACLE_USER=CAMPUSCONNECT
ORACLE_PASSWORD=your_campusconnect_password
ORACLE_DSN=localhost:1521/FREEPDB1
FLASK_SECRET_KEY=replace-with-random-secret
FLASK_ENV=development
```

## 3. Execute Oracle SQL Scripts (First-Time Setup Only)
Run the scripts in `sql/` in dependency order as `CAMPUSCONNECT`:
1. `01_create_tables.sql`
2. `02_constraints_indexes.sql`
3. `03_create_views.sql`
4. `04_procedures.sql`
5. `05_functions.sql`
6. `06_triggers.sql`
7. `07_sample_data.sql`
8. `08_report_queries.sql`
9. `09_test_cases.sql`
10. *(Optional after audit approval)* `10_audit_fk_migration.sql`

## 4. Run the Flask Application
```powershell
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## 5. Run Integration Tests
```powershell
python tests/test_campusconnect.py
```
