from django.db import migrations
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from infrastructure.apps.accounts.models import ORMUser


def create_groups(apps, schema_editor):
    # Get the permission objects
    content_type = ContentType.objects.get_for_model(ORMUser)
    add_user = Permission.objects.get(codename="add_ormuser", content_type=content_type)
    change_user = Permission.objects.get(
        codename="change_ormuser", content_type=content_type
    )
    delete_user = Permission.objects.get(
        codename="delete_ormuser", content_type=content_type
    )
    can_register_staff = Permission.objects.get(
        codename="can_register_staff", content_type=content_type
    )
    # Admin group
    admin_group, _ = Group.objects.get_or_create(name="Admins")
    admin_group.permissions.set(
        [add_user, change_user, delete_user, can_register_staff]
    )
    # Manager group
    manager_group, _ = Group.objects.get_or_create(name="Managers")
    manager_group.permissions.set([add_user, change_user, can_register_staff])
    # Employee group (read‑only for users)
    employee_group, _ = Group.objects.get_or_create(name="Employees")
    employee_group.permissions.set([change_user])
    # No group for customers – they never log into admin


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
    ]
    operations = [migrations.RunPython(create_groups)]
