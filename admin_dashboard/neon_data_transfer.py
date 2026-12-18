
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import identify_hasher, make_password
from django.db import connections, transaction
from django.http import HttpResponse
from django.utils.html import escape
from django.middleware.csrf import get_token
from django.views.decorators.http import require_http_methods
from psycopg2.extras import Json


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
@require_http_methods(["GET", "POST"])
def transfer_operational_data_to_neon(request):
    if not request.user.is_superuser:
        return HttpResponse("Access denied.", status=403)

    if "neon" not in settings.DATABASES:
        return HttpResponse("Neon is not configured.", status=500)

    if request.method == "GET":
        token = escape(get_token(request))
        return HttpResponse(
            "<h2>Transfer essential PupilAura data to Neon</h2>"
            "<p>This copies accounts, profiles, programme enrolments "
            "and payment records. Educational content is excluded.</p>"
            "<p>Plaintext passwords will be disabled and webhook "
            "payloads redacted.</p>"
            "<form method='post'>"
            f"<input type='hidden' name='csrfmiddlewaretoken' value='{token}'>"
            "<button type='submit'>Start transfer</button>"
            "</form>"
        )

    source = connections["default"]
    target = connections["neon"]
    report = []

    try:
        source.ensure_connection()
        target.ensure_connection()

        source_rows = {}

        # Read source data and check that Neon is empty.
        with source.cursor() as src, target.cursor() as dst:
            for table in TABLES:
                src.execute(f'SELECT * FROM "{table}" ORDER BY id')
                columns = [column[0] for column in src.description]

                source_rows[table] = [
                    dict(zip(columns, row))
                    for row in src.fetchall()
                ]

                dst.execute(f'SELECT COUNT(*) FROM "{table}"')
                existing = dst.fetchone()[0]

                if existing:
                    return HttpResponse(
                        f"Safety stop: {table} already has "
                        f"{existing} Neon records. Nothing copied.",
                        status=409,
                    )

        # Copy all selected records in one Neon transaction.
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
                            row["payload"] = Json({})

                    if table == "accounts_user":
                        for row in rows:
                            password = row.get("password") or ""

                            try:
                                identify_hasher(password)
                            except Exception:
                                row["password"] = make_password(None)

                    columns = list(rows[0].keys())

                    quoted_columns = ", ".join(
                        target.ops.quote_name(column)
                        for column in columns
                    )

                    placeholders = ", ".join(
                        ["%s"] * len(columns)
                    )

                    sql = (
                        f"INSERT INTO "
                        f"{target.ops.quote_name(table)} "
                        f"({quoted_columns}) "
                        f"VALUES ({placeholders})"
                    )

                    dst.executemany(
                        sql,
                        [
                            [row.get(column) for column in columns]
                            for row in rows
                        ],
                    )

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
            "<h2>Transfer completed</h2><pre>"
            + escape("\n".join(report))
            + "</pre><p>Render source database was not modified. "
            "Educational content was not copied. Accounts with "
            "disabled passwords require password resets.</p>"
        )

    except Exception as error:
        return HttpResponse(
            "<h2>Transfer failed</h2><pre>"
            + escape(str(error))
            + "</pre><p>The Neon transaction was rolled back. "
            "The Render source was not modified.</p>",
            status=500,
        )
