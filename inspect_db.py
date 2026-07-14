import sqlite3
from pathlib import Path
base = Path(__file__).resolve().parent
db = base / 'db.sqlite3'
print('DB exists:', db.exists())
if not db.exists():
    raise SystemExit(0)
conn = sqlite3.connect(db)
cur = conn.cursor()
print('tables:')
for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(row[0])
print('\napplied migrations:')
try:
    for row in cur.execute('SELECT app, name FROM django_migrations ORDER BY app, name'):
        print(row)
except sqlite3.OperationalError as e:
    print('django_migrations table error:', e)
print('\naccounts_user exists?')
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='accounts_user'")
print(cur.fetchone())
conn.close()
