import os
import django
import json
from django.test import RequestFactory

# Setup Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "infrastructure.config.settings")
django.setup()

from infrastructure.apps.customers.views import CustomerListApiView
from infrastructure.apps.accounts.models import ORMUser


def verify_pagination():
    factory = RequestFactory()

    # Simulate a request from an authenticated user
    user = ORMUser.objects.first()
    if not user:
        print("No users found in database. Please run fixtures first.")
        return

    view = CustomerListApiView.as_view()

    print("Testing Page 1 (limit 7)...")
    request = factory.get(
        "/api/customers/", {"page": "1", "limit": "7"}, HTTP_HOST="localhost"
    )
    request.user = user
    response = view(request)

    if response.status_code == 200:
        data = json.loads(response.content)
        print(f"Total Count: {data.get('count')}")
        print(f"Items in Page 1: {len(data.get('results', []))}")
        print(f"Next Page: {data.get('next')}")
        print(f"Prev Page: {data.get('previous')}")

        if len(data.get("results", [])) == 7:
            print("SUCCESS: Exactly 7 items returned.")
        else:
            print(f"FAILURE: Returned {len(data.get('results', []))} items.")
    else:
        print(f"FAILURE: Status code {response.status_code}")
        print(response.content)


if __name__ == "__main__":
    verify_pagination()
