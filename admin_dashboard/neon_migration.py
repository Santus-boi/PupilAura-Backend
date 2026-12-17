
from io import StringIO

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.management import call_command
from django.db import connections
from django.http import HttpResponse
from django.utils.html import escape
from django.views.decorators.http import require_http_methods
from django.middleware.csrf import get_token


@login_required
@require_http_methods(["GET", "POST"])
def run_neon_migrations(request):
    # Restrict access to staff and superuser accounts.
    if not (request.user.is_staff or request.user.is_superuser):
        return HttpResponse("Access denied.", status=403)

    # Confirm that the Neon database is configured.
    if "neon" not in settings.DATABASES:
        return HttpResponse(
            "Neon database is not configured. Check NEON_DATABASE_URL.",
            status=500,
        )

    if request.method == "GET":
        csrf_token = get_token(request)

        return HttpResponse(f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>PupilAura Neon Migration</title>
                <meta name="viewport" content="width=device-width, initial-scale=1">
            </head>
            <body style="font-family:Arial;padding:30px;max-width:600px;margin:auto;">
                <h2>PupilAura Database Migration</h2>
                <p>This will create the Django database tables in Neon.</p>
                <p><strong>No existing Render records will be copied or deleted.</strong></p>

                <form method="POST">
                    <input type="hidden" name="csrfmiddlewaretoken"
                           value="{escape(csrf_token)}">
                    <button type="submit"
                        style="padding:12px 20px;background:#1769aa;color:white;
                        border:0;border-radius:6px;">
                        Create Neon Tables
                    </button>
                </form>
            </body>
            </html>
        """)

    output = StringIO()

    try:
        # Test the connection from the deployed Django application.
        connections["neon"].ensure_connection()

        # Create all database tables using the project's migrations.
        call_command(
            "migrate",
            database="neon",
            interactive=False,
            verbosity=1,
            stdout=output,
        )

        result = escape(output.getvalue())

        return HttpResponse(f"""
            <html>
            <head><title>Neon Migration Result</title></head>
            <body style="font-family:Arial;padding:25px;">
                <h2>Neon migration completed</h2>
                <pre style="white-space:pre-wrap;">{result}</pre>
                <p>Check the Neon database before proceeding.</p>
            </body>
            </html>
        """)

    except Exception as error:
        result = escape(str(error))
        logs = escape(output.getvalue())

        return HttpResponse(f"""
            <html>
            <head><title>Neon Migration Error</title></head>
            <body style="font-family:Arial;padding:25px;">
                <h2>Migration failed</h2>
                <p><strong>Error:</strong> {result}</p>
                <pre style="white-space:pre-wrap;">{logs}</pre>
            </body>
            </html>
        """, status=500)
