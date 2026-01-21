from django.db import migrations
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from infrastructure.apps.accounts.models import ORMUser


def create_groups(apps, schema_editor):
    # Get the permission objects
    # 1. Get the content type for your user model
    # Use apps.get_model to be safe, though importing ORMUser is often fine here
    db_alias = schema_editor.connection.alias

    # We must explicitly look up the ContentType.
    # Note: ContentType usually exists, but just in case, we fetch it safely.
    content_type = ContentType.objects.get_for_model(ORMUser)

    # 2. HELPER: Safe permission fetcher
    # Since permissions are usually created POST-migrate, we must create them manually here
    # to ensure they exist during this migration script.
    def get_or_create_perm(codename, name):
        perm, _ = Permission.objects.using(db_alias).get_or_create(
            codename=codename, content_type=content_type, defaults={"name": name}
        )
        return perm

    # 3. Get or Create the Permissions
    add_user = get_or_create_perm("add_ormuser", "Can add user")
    change_user = get_or_create_perm("change_ormuser", "Can change user")
    delete_user = get_or_create_perm("delete_ormuser", "Can delete user")

    # This was the specific line causing your crash:
    can_register_staff = get_or_create_perm("can_register_staff", "Can register staff")

    # 4. Create Groups and Assign Permissions

    # Admin group
    admin_group, _ = Group.objects.using(db_alias).get_or_create(name="Admins")
    admin_group.permissions.set(
        [add_user, change_user, delete_user, can_register_staff]
    )

    # Manager group
    manager_group, _ = Group.objects.using(db_alias).get_or_create(name="Managers")
    manager_group.permissions.set([add_user, change_user, can_register_staff])

    # Employee group
    employee_group, _ = Group.objects.using(db_alias).get_or_create(name="Employees")
    employee_group.permissions.set([change_user])


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
    ]
    operations = [migrations.RunPython(create_groups)]
