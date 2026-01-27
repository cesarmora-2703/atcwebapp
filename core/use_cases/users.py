from core.domain.entities import User
from core.interfaces.repositories import UserRepository
from core.interfaces.permissions import PermissionService
from dataclasses import replace
import uuid


class UpdateUserUseCase:
    def __init__(
        self, user_repo: UserRepository, permission_service: PermissionService
    ):
        self.user_repo = user_repo
        self.permission_service = permission_service

    def execute(self, actor: User, target_user_id: uuid.UUID, data: dict) -> User:
        """
        Updates a user profile. Checks permissions for sensitive fields.
        :param actor: The user performing the action.
        :param target_user_id: The ID of the user to be updated.
        :param data: Dictionary with fields to update.
        """
        target_user = self.user_repo.get_by_id(target_user_id)
        if not target_user:
            raise ValueError(f"User with ID {target_user_id} not found")

        # Rules:
        # 1. Users can edit their own profile.
        # 2. Staff can edit any profile (depending on policy, we assume full edit for now for simplicity, or restricted)
        # 3. Sensitive fields (role, is_active) only editable by Staff/Admin permission.

        is_self_update = actor.id == target_user.id
        can_manage_users = self.permission_service.can_manage_customers(
            actor
        )  # Using this as a proxy for "Staff" for now

        if not is_self_update and not can_manage_users:
            raise ValueError("Unauthorized: You can only edit your own profile.")

        # Update Non-Sensitive Fields (Profile Data)
        # Using replace for immutable dataclass field (profile)

        new_profile_data = {}
        if "first_name" in data:
            new_profile_data["first_name"] = data[
                "first_name"
            ]  # Assuming profile fields map here?
        # Wait, UserProfile doesn't have first_name/last_name.
        # User entity doesn't have first_name/last_name fields directly either,
        # those are on Customer or we need to check UserProfile struct again.

        # Checking UserProfile in value_objects.py:
        # position, language, timezone, notifications_enabled, rh_grupo, rh_tipo, phone, contact_person...

        # Checking input data structure expected:
        # data might contain "profile": { ... } keys.

        profile_input = data.get("profile", {})

        current_profile = target_user.profile
        new_profile = replace(
            current_profile,
            position=profile_input.get("position", current_profile.position),
            language=profile_input.get("language", current_profile.language),
            timezone=profile_input.get("timezone", current_profile.timezone),
            notifications_enabled=profile_input.get(
                "notifications_enabled", current_profile.notifications_enabled
            ),
            rh_grupo=profile_input.get("rh_grupo", current_profile.rh_grupo),
            rh_tipo=profile_input.get("rh_tipo", current_profile.rh_tipo),
            phone=profile_input.get("phone", current_profile.phone),
            contact_person=profile_input.get(
                "contact_person", current_profile.contact_person
            ),
            phone_contact=profile_input.get(
                "phone_contact", current_profile.phone_contact
            ),
            email_contact=profile_input.get(
                "email_contact", current_profile.email_contact
            ),
        )
        target_user.profile = new_profile

        # Update Sensitive Fields (Only if Authorized)
        if can_manage_users:
            if "is_active" in data:
                target_user.is_active = data["is_active"]
            # If we wanted to allow role updates:
            # if "role" in data: target_user.role = UserRole(data["role"])

        # Update Email (Sensitive but allowed for self if unique?)
        # For now, let's allow email update but strict validation should be in place (unique check)
        if "email" in data and data["email"] != target_user.email:
            # Check uniqueness
            existing = self.user_repo.get_by_email(data["email"])
            if existing:
                raise ValueError("Email already in use")
            target_user.email = data["email"]

        return self.user_repo.save(target_user)
