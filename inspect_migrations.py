import os
from pathlib import Path
import django
from django.conf import settings
from django.db.migrations.loader import MigrationLoader

BASE = Path(__file__).resolve().parent
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_assistant.settings')
import django

django.setup()
from django.db import connections
connection = connections['default']
loader = MigrationLoader(connection, ignore_no_migrations=True)
print('Migration graph keys:', sorted(loader.graph.nodes))
print('\nAccounts 0001 deps:', loader.graph.nodes[('accounts','0001_initial')].dependencies)
print('Admin 0001 deps:', loader.graph.nodes[('admin','0001_initial')].dependencies)
print('Auth 0012 deps:', loader.graph.nodes[('auth','0012_alter_user_first_name_max_length')].dependencies)
print('Admin 0001 reverse deps:', loader.graph.graph['admin.0001_initial'] if 'admin.0001_initial' in loader.graph.graph else 'no graph entry')
