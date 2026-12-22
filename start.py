"""Local Windows startup. Production uses eduguard.wsgi directly."""
import os
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "eduguard.settings")
import django
django.setup()
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command

if not settings.DEBUG:
    sys.exit("Use the configured WSGI server for production.")
print("Database:", settings.DATABASES["default"]["NAME"])
call_command("migrate", interactive=False, verbosity=0)
admins = get_user_model().objects.filter(is_staff=True, is_active=True, is_superuser=True)
if admins.exists():
    print("Local administrator usernames:", ", ".join(admins.values_list("username", flat=True)))
else:
    print("First setup: create a local administrator.")
    call_command("createsuperuser")
if "--reset" in sys.argv:
    call_command("changepassword", input("Local username to reset: ").strip())
elif "--check" not in sys.argv:
    print("Open http://127.0.0.1:8000/admin/login/?next=/dashboard/")
    call_command("runserver", "127.0.0.1:8000", use_reloader=False)
