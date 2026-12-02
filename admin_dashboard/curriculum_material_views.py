
from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from learning.models import (
    CurriculumMaterial,
    Term,
    Week,
)

from .admin_access import admin_required
from .forms import CurriculumMaterialForm


# ============================================================
# CURRICULUM MATERIALS — WEEK / TERM PDF MANAGEMENT
# ============================================================

@admin_required
def curriculum_material_manage(request, level, object_id):
    if level == "week":
        parent = get_object_or_404(
            Week,
            pk=object_id,
        )

        material = CurriculumMaterial.objects.filter(
            week=parent
        ).first()

        parent_label = f"Week {parent.number} — {parent.title}"

        if material is None:
            material = CurriculumMaterial(week=parent)

        redirect_name = "admin_dashboard:week_detail"
        redirect_kwargs = {
            "week_id": parent.pk,
        }

    elif level == "term":
        parent = get_object_or_404(
            Term,
            pk=object_id,
        )

        material = CurriculumMaterial.objects.filter(
            term=parent
        ).first()

        parent_label = parent.name

        if material is None:
            material = CurriculumMaterial(term=parent)

        redirect_name = "admin_dashboard:term_detail"
        redirect_kwargs = {
            "term_id": parent.pk,
        }

    else:
        raise Http404("Invalid curriculum material type.")

    if request.method == "POST":
        form = CurriculumMaterialForm(
            request.POST,
            request.FILES,
            instance=material,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Study material saved successfully.",
            )

            return redirect(
                redirect_name,
                **redirect_kwargs,
            )

    else:
        form = CurriculumMaterialForm(
            instance=material,
        )

    return render(
        request,
        "admin_dashboard/curriculum_material_form.html",
        {
            "form": form,
            "parent": parent,
            "parent_label": parent_label,
            "parent_type": level,
            "material": material,
            "edit_mode": material.pk is not None,
        },
    )


@admin_required
def curriculum_material_delete(request, level, object_id):
    if request.method != "POST":
        raise Http404("Invalid request method.")

    if level == "week":
        parent = get_object_or_404(
            Week,
            pk=object_id,
        )

        material = CurriculumMaterial.objects.filter(
            week=parent
        ).first()

        redirect_name = "admin_dashboard:week_detail"
        redirect_kwargs = {
            "week_id": parent.pk,
        }

    elif level == "term":
        parent = get_object_or_404(
            Term,
            pk=object_id,
        )

        material = CurriculumMaterial.objects.filter(
            term=parent
        ).first()

        redirect_name = "admin_dashboard:term_detail"
        redirect_kwargs = {
            "term_id": parent.pk,
        }

    else:
        raise Http404("Invalid curriculum material type.")

    if material:
        if material.file:
            material.file.delete(save=False)

        material.delete()

        messages.success(
            request,
            "Study material deleted successfully.",
        )

    else:
        messages.warning(
            request,
            "No study material was found to delete.",
        )

    return redirect(
        redirect_name,
        **redirect_kwargs,
    )
