
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import identify_hasher, make_password
from django.db import connections, transaction
from django.http import HttpResponse
from django.utils.html import escape
from django.views.decorators.http import require_POST


TABLES = [
    "accounts_user",
    "accounts_studentprofile",
    "accounts_teacherprofile",
    "accounts_parentprofile",
    "accounts_parentstudentlink",
    "accounts_studentparentinvitation",
    "accounts_phoneverificationchallenge",
    "account_emailaddress",
    "account_emailconfirmation",
    "enrollments_programmeenrollment",
    "payments_promotoken",
    "payments_purchase",
    "payments_webhookevent",
]


@login_required
@require_POST
def transfer_operational_data_to_neon(request):
    if not request.user.is_superuser:
        return HttpResponse("Access denied.", status=403)

    if "neon" not in settings.DATABASES:
        return HttpResponse("Neon is not configured.", status=500)

    source = connections["default"]
    target = connections["neon"]
    report = []

    try:
        source.ensure_connection()
        target.ensure_connection()

        source_rows = {}

        # Read and validate everything before writing anything.
        with source.cursor() as src, target.cursor() as dst:
            for table in TABLES:
                src.execute(
                    f'SELECT * FROM "{table}" ORDER BY id'
                )
                columns = [c[0] for c in src.description]
                source_rows[table] = [
                    dict(zip(columns, row))
                    for row in src.fetchall()
                ]

                dst.execute(
                    f'SELECT COUNT(*) FROM "{table}"'
                )
                existing = dst.fetchone()[0]

                if existing:
                    return HttpResponse(
                        f"Safety stop: {table} already contains "
                        f"{existing} records in Neon. Nothing copied.",
                        status=409,
                    )

        # All Neon inserts happen in one transaction.
        with transaction.atomic(using="neon"):
            with target.cursor() as dst:
                for table in TABLES:
                    rows = source_rows[table]

                    if not rows:
                        report.append(f"{table}: 0 records")
                        continue

                    if table == "accounts_studentprofile":
                        for row in rows:
                            row["curriculum_level_id"] = None
                            row["school_class_id"] = None

                    if table == "payments_webhookevent":
                        for row in rows:
                            row["payload"] = {}

                    if table == "accounts_user":
                        for row in rows:
                            password = row.get("password") or ""

                            try:
                                identify_hasher(password)
                            except Exception:
                                row["password"] = make_password(None)

                    columns = list(rows[0].keys())

                    quoted = ", ".join(
                        target.ops.quote_name(c)
                        for c in columns
                    )

                    placeholders = ", ".join(
                        ["%s"] * len(columns)
                    )

                    sql = (
                        f"INSERT INTO "
                        f"{target.ops.quote_name(table)} "
                        f"({quoted}) VALUES ({placeholders})"
                    )

                    dst.executemany(
                        sql,
                        [
                            [row.get(c) for c in columns]
                            for row in rows
                        ],
                    )

                    # Restore ID sequences.
                    if "id" in columns:
                        dst.execute(
                            "SELECT setval("
                            "pg_get_serial_sequence(%s, 'id'), "
                            f"COALESCE((SELECT MAX(id) FROM "
                            f"{target.ops.quote_name(table)}), 1), "
                            f"EXISTS(SELECT 1 FROM "
                            f"{target.ops.quote_name(table)})"
                            ")",
                            [table],
                        )

                    report.append(
                        f"{table}: {len(rows)} records"
                    )

        return HttpResponse(
            "<h2>Transfer completed</h2>"
            "<pre>" + escape("\n".join(report)) + "</pre>"
            "<p>Plaintext-password accounts require password resets. "
            "Webhook payloads were redacted. Educational content "
            "was not copied.</p>"
        )

    except Exception as error:
        return HttpResponse(
            "<h2>Transfer failed</h2><pre>"
            + escape(str(error))
            + "</pre><p>Neon transaction rolled back. "
            "Render source unchanged.</p>",
            status=500,
        )
