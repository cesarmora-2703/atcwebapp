from django.contrib import admin
from infrastructure.apps.accounts.models import ORMUser

# Register your models here.
admin.site.register(ORMUser)
