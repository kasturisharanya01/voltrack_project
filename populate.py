import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'volt_track_project.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import MasterAppliance

def populate():
    # Create superuser if it doesn't exist
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Superuser created: admin / admin123")

    # Master appliances
    appliances = [
        {'category_name': 'Fan', 'min_watts': 50, 'max_watts': 100},
        {'category_name': 'AC', 'min_watts': 1000, 'max_watts': 2500},
        {'category_name': 'TV', 'min_watts': 50, 'max_watts': 150},
        {'category_name': 'Fridge', 'min_watts': 100, 'max_watts': 400},
        {'category_name': 'Cooler', 'min_watts': 150, 'max_watts': 300},
        {'category_name': 'Water Motor', 'min_watts': 500, 'max_watts': 1500},
    ]

    for app in appliances:
        obj, created = MasterAppliance.objects.get_or_create(
            category_name=app['category_name'],
            defaults={'min_watts': app['min_watts'], 'max_watts': app['max_watts']}
        )
        if created:
            print(f"Added Master Appliance: {app['category_name']}")
        else:
            print(f"Already exists: {app['category_name']}")

if __name__ == '__main__':
    populate()
