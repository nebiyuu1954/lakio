"""Save the actor's email on audit events and fill readable names into older events.

Older events stored only internal ids. Where the person or key still exists, the
backfill copies their email or name into the event so the dashboard can name them.
"""

from typing import Any

from django.db import migrations, models

# For each action: metadata key holding a user id -> metadata key to fill with that user's email.
_USER_EMAIL_FIELDS: dict[str, tuple[tuple[str, str], ...]] = {
    "workspace.ownership_transferred": (("from_user_id", "from_email"), ("to_user_id", "to_email")),
    "member.role_updated": (("user_id", "email"),),
    "member.removed": (("removed_user_id", "email"),),
}


def backfill_readable_names(apps: Any, schema_editor: Any) -> None:
    AuditEvent = apps.get_model("accounts", "AuditEvent")
    User = apps.get_model("accounts", "User")
    ApiKey = apps.get_model("accounts", "ApiKey")
    emails = {str(pk): email for pk, email in User.objects.values_list("id", "email")}

    for event in AuditEvent.objects.select_related("actor").iterator():
        metadata = dict(event.metadata or {})
        changed: list[str] = []

        if not event.actor_email:
            if event.actor is not None:
                event.actor_email = event.actor.email
                changed.append("actor_email")
            elif event.action == "invitation.accepted" and metadata.get("email"):
                # The person who accepts an invitation is the one who acted.
                event.actor_email = metadata["email"]
                changed.append("actor_email")

        for id_key, email_key in _USER_EMAIL_FIELDS.get(event.action, ()):
            user_email = emails.get(str(metadata.get(id_key)))
            if not metadata.get(email_key) and user_email:
                metadata[email_key] = user_email

        if event.action in ("api_key.created", "api_key.revoked") and not metadata.get("name"):
            key_name = (
                ApiKey.objects.filter(workspace_id=event.workspace_id, id=event.target_id)
                .values_list("name", flat=True)
                .first()
            )
            if key_name:
                metadata["name"] = key_name

        if metadata != (event.metadata or {}):
            event.metadata = metadata
            changed.append("metadata")
        if changed:
            event.save(update_fields=changed)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="auditevent",
            name="actor_email",
            field=models.EmailField(blank=True, default="", max_length=254),
        ),
        migrations.RunPython(backfill_readable_names, migrations.RunPython.noop),
    ]
