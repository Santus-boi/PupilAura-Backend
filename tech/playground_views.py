
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .learning_models import TechStudentProject


def _is_tech_student(user):
    return (
        user.is_authenticated
        and getattr(user, "role", None) == "student"
    )


@login_required
def code_playground(request):
    if not _is_tech_student(request.user):
        return redirect("student_dashboard")

    projects = TechStudentProject.objects.filter(
        student=request.user
    ).order_by("-updated_at")

    selected_project = None

    if request.method == "POST":
        action = request.POST.get("action", "save")

        if action == "delete":
            project_id = request.POST.get("project_id")

            project = get_object_or_404(
                TechStudentProject,
                id=project_id,
                student=request.user,
            )

            project.delete()
            messages.success(request, "Project deleted successfully.")
            return redirect("tech:tech_playground")

        title = request.POST.get(
            "title",
            "Untitled Project",
        ).strip()[:200]

        if not title:
            title = "Untitled Project"

        editor_data = {
            "html": request.POST.get("html_code", ""),
            "css": request.POST.get("css_code", ""),
            "javascript": request.POST.get("javascript_code", ""),
        }

        project_id = request.POST.get("project_id")

        if project_id:
            project = get_object_or_404(
                TechStudentProject,
                id=project_id,
                student=request.user,
            )

            project.title = title
            project.language = "html"
            project.code = json.dumps(editor_data)
            project.description = "HTML, CSS and JavaScript playground project."
            project.save()

            messages.success(request, "Project updated successfully.")

        else:
            project = TechStudentProject.objects.create(
                student=request.user,
                title=title,
                language="html",
                code=json.dumps(editor_data),
                description="HTML, CSS and JavaScript playground project.",
            )

            messages.success(request, "Project saved successfully.")

        return redirect(
            "tech:tech_playground"
        )

    project_id = request.GET.get("project")

    if project_id:
        selected_project = get_object_or_404(
            TechStudentProject,
            id=project_id,
            student=request.user,
        )

    editor_data = {
        "html": '<!DOCTYPE html>\n<html>\n<head>\n    <title>My Project</title>\n</head>\n<body>\n    <h1>Hello, world!</h1>\n    <p>Start building something amazing.</p>\n</body>\n</html>',
        "css": "body {\n    font-family: Arial, sans-serif;\n    padding: 30px;\n}\n\nh1 {\n    color: #2563eb;\n}",
        "javascript": 'console.log("Hello from JavaScript!");',
    }

    if selected_project:
        try:
            saved_data = json.loads(selected_project.code or "{}")

            if isinstance(saved_data, dict):
                editor_data.update({
                    key: saved_data.get(key, editor_data[key])
                    for key in editor_data
                })

        except (json.JSONDecodeError, TypeError):
            # Support older projects that stored plain code.
            editor_data["javascript"] = selected_project.code or ""

    context = {
        "projects": projects,
        "selected_project": selected_project,
        "editor_data": editor_data,
    }

    return render(
        request,
        "tech/playground.html",
        context,
    )
