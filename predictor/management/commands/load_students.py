import csv
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from predictor.forms import GuardianForm
from predictor.models import Guardian


def samples():
    first = "Aditi Neel Riya Arjun Tisha Kabir Ishita Rohan Sneha Aditya Maya Ravi Naina Dev Diya Aarav Sara Ayush Priya Ayan Isha Kunal Anya Raj".split()
    for i, student in enumerate(first, 1):
        surname = "Sen Das Bose Dutta Ghosh Pal Saha Giri".split()[i % 8]
        father = "Amit Rajesh Sanjay Pranab".split()[i % 4] + " " + surname
        mother = "Mita Anjali Reena Smita".split()[i % 4] + " " + surname
        yield dict(student_id=f"DEMO-{i:03}", student=f"{student} {surname}",
                   student_address=f"{i} Sample Lane, Demo Township",
                   residence="hostel" if i%2 else "day",
                   hostel_address=f"Demo Hall A, Room {100+i}, Sample Campus" if i%2 else "",
                   father=father, mother=mother, siblings=i%4, income=200000+i*17500,
                   name=mother if i%3 else father, relationship="Mother" if i%3 else "Father",
                   phone=f"+120255501{i:02}", address=f"{i} Sample Lane, Demo Township",
                   contact_allowed=False)


class Command(BaseCommand):
    help = "Load sample records or import an authorised UTF-8 CSV. Never overwrites existing contacts."

    def add_arguments(self, parser):
        mode = parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--demo", action="store_true")
        mode.add_argument("--csv")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["demo"]:
            rows = samples()
        else:
            with open(options["csv"], encoding="utf-8-sig", newline="") as source:
                rows = list(csv.DictReader(source))
        count = 0
        for number, row in enumerate(rows, 2):
            if options["demo"] and Guardian.objects.filter(student_id=row["student_id"]).exists():
                continue
            if not options["demo"] and row.get("student_id","").strip().upper().startswith("DEMO-"):
                raise CommandError("DEMO- IDs are reserved.")
            row["contact_allowed"] = str(row.get("contact_allowed","")).lower() in ("yes","1","true")
            form = GuardianForm(row)
            if not form.is_valid():
                raise CommandError(f"Row {number}: {form.errors.as_text()}")
            obj = form.save(commit=False)
            obj.demo = options["demo"]
            obj.save()
            count += 1
        self.stdout.write(f"Added {count} students.")

