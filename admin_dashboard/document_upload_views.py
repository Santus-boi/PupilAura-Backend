
from django import forms
from django.contrib import messages
from django.shortcuts import redirect, render

from exam_prep.models import ExamSyllabus, ExamSubject
from learning.models import CurriculumMaterial, Term

from .admin_access import admin_required
from .forms import ExamSyllabusForm, CurriculumMaterialForm


class DocumentUploadForm(forms.Form):
    DOCUMENT_TYPES = [
        ("exam_syllabus", "Examination Syllabus"),
        ("school_scheme", "School Scheme of Work"),
    ]

    document_type = forms.ChoiceField(
        choices=DOCUMENT_TYPES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    exam_subject = forms.ModelChoiceField(
        queryset=ExamSubject.objects.none(),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    term = forms.ModelChoiceField(
        queryset=Term.objects.none(),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    title = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter document title",
        }),
    )

    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "placeholder": "Describe this document",
        }),
    )

    pdf_file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={
            "class": "form-control",
            "accept": ".pdf,application/pdf",
        }),
    )

    published = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={
            "class": "form-check-input",
        }),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Show every examination subject, including subjects
        # that already have a syllabus.
        self.fields["exam_subject"].queryset = (
            ExamSubject.objects.select_related(
                "exam",
            ).order_by(
                "exam__order",
                "exam__name",
                "order",
                "name",
            )
        )

        self.fields["exam_subject"].label_from_instance = (
            lambda subject: (
                f"{subject.exam.name} — {subject.name}"
            )
        )

        self.fields["term"].queryset = (
            Term.objects.select_related(
                "subject",
                "subject__school_class",
                "subject__school_class__education_level",
            ).order_by(
                "subject__school_class__education_level__order",
                "subject__school_class__order",
                "subject__name",
                "order",
            )
        )

        self.fields["term"].label_from_instance = (
            lambda term: (
                f"{term.subject.school_class.education_level.name} — "
                f"{term.subject.school_class.name} — "
                f"{term.subject.name} — "
                f"{term.term_type.capitalize()} Term"
            )
        )

    def clean_pdf_file(self):
        uploaded_file = self.cleaned_data.get("pdf_file")

        if not uploaded_file:
            return uploaded_file

        if uploaded_file.size > 20 * 1024 * 1024:
            raise forms.ValidationError(
                "The PDF must not exceed 20 MB."
            )

        if not uploaded_file.name.lower().endswith(".pdf"):
            raise forms.ValidationError(
                "Only PDF documents are allowed."
            )

        header = uploaded_file.read(5)
        uploaded_file.seek(0)

        if header != b"%PDF-":
            raise forms.ValidationError(
                "The uploaded file is not a valid PDF."
            )

        return uploaded_file

    def clean(self):
        cleaned_data = super().clean()
        document_type = cleaned_data.get("document_type")

        if document_type == "exam_syllabus":
            if not cleaned_data.get("exam_subject"):
                self.add_error(
                    "exam_subject",
                    "Select an examination subject.",
                )

        elif document_type == "school_scheme":
            if not cleaned_data.get("term"):
                self.add_error(
                    "term",
                    "Select the class, subject and term.",
                )

        return cleaned_data



@admin_required
def document_upload(request):
    if request.method == "POST":
        form = DocumentUploadForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            document_type = form.cleaned_data["document_type"]
            title = form.cleaned_data["title"]
            description = form.cleaned_data["description"]
            pdf_file = form.cleaned_data["pdf_file"]
            published = form.cleaned_data["published"]

            if document_type == "exam_syllabus":
                subject = form.cleaned_data["exam_subject"]

                existing_syllabus = ExamSyllabus.objects.filter(
                    subject=subject,
                ).first()

                version = (
                    existing_syllabus.version
                    if existing_syllabus
                    else "1.0"
                )

                syllabus_form = ExamSyllabusForm(
                    {
                        "subject": subject.pk,
                        "title": title,
                        "description": description,
                        "version": version,
                        "published": published,
                    },
                    {
                        "pdf_file": pdf_file,
                    },
                    instance=existing_syllabus,
                )

                if syllabus_form.is_valid():
                    saved_syllabus = syllabus_form.save()

                    # Reset processing information when the PDF changes.
                    saved_syllabus.processing_status = "not_processed"
                    saved_syllabus.extracted_text = ""
                    saved_syllabus.processing_error = ""
                    saved_syllabus.processed_at = None
                    saved_syllabus.save(
                        update_fields=[
                            "processing_status",
                            "extracted_text",
                            "processing_error",
                            "processed_at",
                            "updated_at",
                        ]
                    )

                    if existing_syllabus:
                        messages.success(
                            request,
                            "Examination syllabus updated successfully.",
                        )
                    else:
                        messages.success(
                            request,
                            "Examination syllabus uploaded successfully.",
                        )

                    return redirect(
                        "admin_dashboard:document_upload"
                    )

                for errors in syllabus_form.errors.values():
                    for error in errors:
                        form.add_error(None, error)

            elif document_type == "school_scheme":
                term = form.cleaned_data["term"]

                material = CurriculumMaterial.objects.filter(
                    term=term,
                ).first()

                if material is None:
                    material = CurriculumMaterial(term=term)

                material_form = CurriculumMaterialForm(
                    {
                        "title": title,
                        "description": description,
                        "published": published,
                    },
                    {
                        "file": pdf_file,
                    },
                    instance=material,
                )

                if material_form.is_valid():
                    saved_material = material_form.save(
                        commit=False
                    )
                    saved_material.term = term
                    saved_material.week = None
                    saved_material.save()

                    messages.success(
                        request,
                        "School scheme of work uploaded successfully.",
                    )

                    return redirect(
                        "admin_dashboard:document_upload"
                    )

                for errors in material_form.errors.values():
                    for error in errors:
                        form.add_error(None, error)

    else:
        form = DocumentUploadForm()

    syllabuses = (
        ExamSyllabus.objects
        .select_related(
            "subject",
            "subject__exam",
        )
        .order_by(
            "subject__exam__name",
            "subject__name",
        )
    )

    return render(
        request,
        "admin_dashboard/document_upload.html",
        {
            "form": form,
            "syllabuses": syllabuses,
            "page_title": "Document Upload Centre",
            "nav_active": "document_upload",
        },
    )
