
from django import forms
from django.db.models import Q

from tech.models import (
    TechCategory,
    TechCourse,
    TechModule,
    TechLesson,
    TechLessonVideo,
    TechLessonImage,
    TechLessonResource,
)

from exam_prep.models import (
    Exam,
    ExamSubject,
    ExamYear,
    ExamYearSubject,
    ExamSyllabus,
    SyllabusTopic,
    TopicLesson,
    ExamResource,
    ExamQuestion,
    ExamChoice,
)

from learning.models import (
    Course,
    EducationLevel,
    Lesson,
    LessonImage,
    LessonResource,
    CurriculumMaterial,
    LessonVideo,
    SchoolClass,
    Subject,
    Term,
    Week,
)

from play_learn.models import (
    PlayGame,
    Story,
    StoryChapter,
)


# =============================================================
# TECH CATEGORY
# =============================================================

class TechCategoryForm(forms.ModelForm):
    class Meta:
        model = TechCategory
        fields = ["name", "description", "order", "published"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter tech category name"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Describe this tech category..."}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class TechCourseForm(forms.ModelForm):
    class Meta:
        model = TechCourse
        fields = ["category", "title", "description", "thumbnail", "price", "published"]
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter course title"}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Describe what students will learn in this course", "rows": 6}),
            "thumbnail": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


class TechModuleForm(forms.ModelForm):
    class Meta:
        model = TechModule
        fields = ["course", "title", "description", "price", "order", "published"]
        widgets = {
            "course": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter module title"}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Describe what students will learn in this module", "rows": 5}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


class TechLessonForm(forms.ModelForm):
    class Meta:
        model = TechLesson
        fields = ["module", "title", "description", "content", "practical", "project", "price", "order", "published"]
        widgets = {
            "module": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter lesson title"}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Briefly describe this lesson", "rows": 4}),
            "content": forms.Textarea(attrs={"class": "form-control", "placeholder": "Enter the lesson content", "rows": 10}),
            "practical": forms.Textarea(attrs={"class": "form-control", "placeholder": "Enter practical exercises or activities", "rows": 8}),
            "project": forms.Textarea(attrs={"class": "form-control", "placeholder": "Describe the project for this lesson", "rows": 8}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


# =============================================================
# TECH LESSON MEDIA
# =============================================================

class TechLessonVideoForm(forms.ModelForm):
    class Meta:
        model = TechLessonVideo
        fields = ["title", "video_url", "description", "order", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter video title"}),
            "video_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Describe this video..."}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class TechLessonImageForm(forms.ModelForm):
    class Meta:
        model = TechLessonImage
        fields = ["title", "image", "caption", "order", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter image title"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "caption": forms.Textarea(attrs={"class": "form-control", "placeholder": "Describe this image", "rows": 4}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class TechLessonResourceForm(forms.ModelForm):
    class Meta:
        model = TechLessonResource
        fields = ["title", "file", "description", "price", "order", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter resource title"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Describe this resource", "rows": 4}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


# =============================================================
# EDUCATION LEVEL
# =============================================================

class EducationLevelForm(forms.ModelForm):
    class Meta:
        model = EducationLevel
        fields = ["name", "level_type", "order"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter education level name"}),
            "level_type": forms.Select(attrs={"class": "form-select"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
        }


class SchoolClassForm(forms.ModelForm):
    class Meta:
        model = SchoolClass
        fields = ["name", "education_level", "order", "price"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter class name"}),
            "education_level": forms.Select(attrs={"class": "form-select"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["education_level"].queryset = EducationLevel.objects.order_by("order", "name")
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "school_class", "price"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter subject name"}),
            "school_class": forms.Select(attrs={"class": "form-select"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["school_class"].queryset = SchoolClass.objects.select_related("education_level").order_by("education_level__order", "order", "name")
        self.fields["school_class"].label_from_instance = lambda obj: f"{obj.education_level.name} - {obj.name}"
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


class TermForm(forms.ModelForm):
    class Meta:
        model = Term
        fields = ["name", "term_type", "subject", "order"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter term name"}),
            "term_type": forms.Select(attrs={"class": "form-select"}),
            "subject": forms.Select(attrs={"class": "form-select"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["subject"].queryset = Subject.objects.select_related("school_class", "school_class__education_level").order_by("school_class__education_level__order", "school_class__order", "name")
        self.fields["subject"].label_from_instance = lambda obj: (
            f"{obj.school_class.education_level.name} - {obj.school_class.name} - {obj.name}"
            if obj.school_class else obj.name
        )


class WeekForm(forms.ModelForm):
    class Meta:
        model = Week
        fields = ["term", "number", "title", "overview", "activities"]
        widgets = {
            "term": forms.Select(attrs={"class": "form-select"}),
            "number": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Optional week title"}),
            "overview": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Enter the general overview for this week..."}),
            "activities": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Enter activities for this week..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["term"].queryset = Term.objects.select_related("subject", "subject__school_class", "subject__school_class__education_level").order_by("subject__school_class__education_level__order", "subject__school_class__order", "subject__name", "order")
        self.fields["term"].label_from_instance = lambda obj: (
            f"{obj.subject.school_class.education_level.name} - {obj.subject.school_class.name} - {obj.subject.name} - {obj.name}"
            if obj.subject.school_class else f"{obj.subject.name} - {obj.name}"
        )


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["week", "title", "description", "objectives", "content", "examples", "key_points", "activity", "practical", "order", "published"]
        widgets = {
            "week": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter lesson title"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "objectives": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "What should students be able to do after this lesson?"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 10, "placeholder": "Enter the main teaching content..."}),
            "examples": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "key_points": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "activity": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "practical": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["week"].queryset = Week.objects.select_related("term", "term__subject", "term__subject__school_class", "term__subject__school_class__education_level").order_by("term__subject__school_class__education_level__order", "term__subject__school_class__order", "term__subject__name", "term__order", "number")
        self.fields["week"].label_from_instance = lambda obj: (
            f"{obj.term.subject.school_class.education_level.name} - {obj.term.subject.school_class.name} - {obj.term.subject.name} - {obj.term.name} - Week {obj.number}"
            if obj.term.subject.school_class else f"{obj.term.subject.name} - {obj.term.name} - Week {obj.number}"
        )


class LessonVideoForm(forms.ModelForm):
    class Meta:
        model = LessonVideo
        fields = ["title", "video_url", "description", "order", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter video title"}),
            "video_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Describe this video..."}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class LessonImageForm(forms.ModelForm):
    class Meta:
        model = LessonImage
        fields = ["title", "image", "caption", "order", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter image or diagram title"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "caption": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Optional image caption..."}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class LessonResourceForm(forms.ModelForm):
    class Meta:
        model = LessonResource
        fields = ["title", "file", "resource_type", "description", "order", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter resource title"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "resource_type": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Describe this resource..."}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "description", "category", "education_level", "subject", "thumbnail", "price", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter course title"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 7, "placeholder": "Describe the course..."}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "education_level": forms.Select(attrs={"class": "form-select"}),
            "subject": forms.Select(attrs={"class": "form-select"}),
            "thumbnail": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "education_level" in self.fields:
            self.fields["education_level"].queryset = EducationLevel.objects.order_by("order", "name")
        if "subject" in self.fields:
            self.fields["subject"].queryset = Subject.objects.select_related("school_class", "school_class__education_level").order_by("school_class__education_level__order", "school_class__order", "name")
            self.fields["subject"].label_from_instance = lambda obj: (
                f"{obj.school_class.education_level.name} - {obj.school_class.name} - {obj.name}"
                if obj.school_class else obj.name
            )


# =============================================================
# EXAMINATION FORMS
# =============================================================

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ["name", "slug", "description", "price", "published", "order"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter examination name"}),
            "slug": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. waec, jamb, neco"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Describe this examination..."}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


class ExamSubjectForm(forms.ModelForm):
    class Meta:
        model = ExamSubject
        fields = ["exam", "name", "code", "price", "published", "order"]
        widgets = {
            "exam": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter subject name"}),
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. ENG, MATH, PHY"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Leave blank if free", "min": "0", "step": "0.01"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["price"].required = False

    def clean_price(self):
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price


class ExamYearForm(forms.ModelForm):
    class Meta:
        model = ExamYear
        fields = ["exam", "year", "published", "order"]
        widgets = {
            "exam": forms.Select(attrs={"class": "form-select"}),
            "year": forms.NumberInput(attrs={"class": "form-control", "min": "1900", "max": "2100", "placeholder": "e.g. 2025"}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
        }


# =============================================================
# EXAM SYLLABUS — SYLLABUS FORM
# =============================================================


class ExamSyllabusForm(forms.ModelForm):
    class Meta:
        model = ExamSyllabus
        fields = [
            "subject",
            "title",
            "description",
            "version",
            "pdf_file",
            "published",
        ]

        widgets = {
            "subject": forms.Select(attrs={
                "class": "form-select",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. JAMB Mathematics Syllabus",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Describe the scope of this syllabus...",
            }),
            "version": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. 1.0",
            }),
            "pdf_file": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": ".pdf,application/pdf",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["pdf_file"].required = False
        self.fields["pdf_file"].label = "Syllabus PDF"
        self.fields["pdf_file"].help_text = (
            "Upload a PDF document. Maximum file size: 20 MB."
        )

        current_subject_id = (
            self.instance.subject_id
            if self.instance and self.instance.pk
            else None
        )

        available_subjects = ExamSubject.objects.filter(
            Q(syllabus__isnull=True)
            | Q(pk=current_subject_id)
        ).select_related(
            "exam",
        ).order_by(
            "exam__order",
            "exam__name",
            "order",
            "name",
        )

        self.fields["subject"].queryset = available_subjects
        self.fields["subject"].label_from_instance = (
            lambda obj: f"{obj.exam.name} → {obj.name}"
        )

    def clean_pdf_file(self):
        uploaded_file = self.cleaned_data.get("pdf_file")

        if not uploaded_file or not hasattr(uploaded_file, "read"):
            return uploaded_file

        if uploaded_file.size > 20 * 1024 * 1024:
            raise forms.ValidationError(
                "The PDF file must not exceed 20 MB."
            )

        if not uploaded_file.name.lower().endswith(".pdf"):
            raise forms.ValidationError(
                "Only PDF documents are allowed."
            )

        file_header = uploaded_file.read(5)
        uploaded_file.seek(0)

        if file_header != b"%PDF-":
            raise forms.ValidationError(
                "The uploaded file is not a valid PDF document."
            )

        return uploaded_file
 #=============================================================
# EXAM SYLLABUS — TOPIC FORM
# =============================================================

class SyllabusTopicForm(forms.ModelForm):
    class Meta:
        model = SyllabusTopic
        fields = [
            "title",
            "description",
            "learning_objectives",
            "order",
            "published",
        ]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter syllabus topic title",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Describe what this topic covers...",
            }),
            "learning_objectives": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 6,
                "placeholder": "Enter the learning objectives for this topic...",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }


# =============================================================
# EXAM SYLLABUS — TOPIC LESSON FORM
# =============================================================

class TopicLessonForm(forms.ModelForm):
    structured_content = forms.JSONField(
        required=False,
        initial=dict,
        label="Structured Lesson Content (JSON)",
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 12,
            "placeholder": (
                '{\n'
                '  "sections": [\n'
                '    {\n'
                '      "heading": "Introduction",\n'
                '      "content": "Write lesson content here."\n'
                '    }\n'
                '  ]\n'
                '}'
            ),
        }),
        help_text=(
            "Enter valid JSON. Use this field for structured lesson sections. "
            "Leave it empty if you are using the normal lesson content field."
        ),
    )

    class Meta:
        model = TopicLesson
        fields = [
            "title",
            "introduction",
            "content",
            "structured_content",
            "video_url",
            "file",
            "duration_minutes",
            "order",
            "published",
        ]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter lesson title",
            }),
            "introduction": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Write a short introduction to this lesson...",
            }),
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 12,
                "placeholder": "Write the complete lesson content...",
            }),
            "video_url": forms.URLInput(attrs={
                "class": "form-control",
                "placeholder": "https://...",
            }),
            "file": forms.ClearableFileInput(attrs={
                "class": "form-control",
            }),
            "duration_minutes": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
                "placeholder": "Estimated lesson duration in minutes",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def clean_structured_content(self):
        structured_content = self.cleaned_data.get("structured_content")

        if structured_content in (None, ""):
            return {}

        if not isinstance(structured_content, dict):
            raise forms.ValidationError(
                "Structured content must be a valid JSON object."
            )

        return structured_content

    def clean_duration_minutes(self):
        duration = self.cleaned_data.get("duration_minutes")

        if duration is not None and duration < 0:
            raise forms.ValidationError(
                "Duration cannot be negative."
            )

        return duration


# =============================================================
# EXAM RESOURCE — COMMON INFORMATION
# =============================================================


class ExamResourceForm(forms.ModelForm):
    class Meta:
        model = ExamResource
        fields = [
            "exam",
            "subject",
            "year",
            "resource_type",
            "title",
            "description",
            "price",
            "content",
            "file",
            "video_url",
            "published",
            "order",
        ]

        widgets = {
            "exam": forms.Select(attrs={"class": "form-select"}),
            "subject": forms.Select(attrs={"class": "form-select"}),
            "year": forms.Select(attrs={"class": "form-select"}),
            "resource_type": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter resource title",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Describe this exam resource...",
            }),
            "price": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Leave blank if free",
                "min": "0",
                "step": "0.01",
            }),
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 8,
                "placeholder": "Optional general resource content...",
            }),
            "file": forms.ClearableFileInput(attrs={
                "class": "form-control",
            }),
            "video_url": forms.URLInput(attrs={
                "class": "form-control",
                "placeholder": "https://...",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["exam"].queryset = (
            Exam.objects.order_by("order", "name")
        )

        self.fields["subject"].queryset = (
            ExamSubject.objects
            .select_related("exam")
            .order_by(
                "exam__order",
                "exam__name",
                "order",
                "name",
            )
        )

        self.fields["year"].queryset = (
            ExamYear.objects
            .select_related("exam")
            .order_by("-year")
        )

        self.fields["year"].required = False
        self.fields["price"].required = False

        self.fields["year"].help_text = (
            "Required only for Past Questions."
        )

    def clean(self):
        cleaned_data = super().clean()

        exam = cleaned_data.get("exam")
        subject = cleaned_data.get("subject")
        year = cleaned_data.get("year")
        resource_type = cleaned_data.get("resource_type")

        if exam and subject and subject.exam_id != exam.id:
            self.add_error(
                "subject",
                "Select a subject belonging to the chosen examination.",
            )

        if resource_type == "past_questions" and not year:
            self.add_error(
                "year",
                "An examination year is required for Past Questions.",
            )

        if resource_type != "past_questions" and year:
            self.add_error(
                "year",
                "Only Past Questions can have an examination year.",
            )

        if exam and year and year.exam_id != exam.id:
            self.add_error(
                "year",
                "Select a year belonging to the chosen examination.",
            )

        return cleaned_data

    def clean_price(self):
        price = self.cleaned_data.get("price")

        if price is not None and price < 0:
            raise forms.ValidationError(
                "Price cannot be negative."
            )

        return price

# =============================================================
# EXAM RESOURCE — STRUCTURED CONTENT
# =============================================================

class ExamLessonContentForm(forms.Form):
    objectives = forms.CharField(required=False, label="Learning Objectives", widget=forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "What should students learn from this lesson?"}))
    definitions = forms.CharField(required=False, label="Important Definitions", widget=forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Enter important terms and their meanings..."}))
    content = forms.CharField(required=False, label="Lesson Content", widget=forms.Textarea(attrs={"class": "form-control", "rows": 12, "placeholder": "Write the complete lesson..."}))
    examples = forms.CharField(required=False, label="Examples", widget=forms.Textarea(attrs={"class": "form-control", "rows": 7, "placeholder": "Provide worked examples..."}))
    key_points = forms.CharField(required=False, label="Key Points", widget=forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "List the important points students should remember..."}))
    activity = forms.CharField(required=False, label="Student Activities", widget=forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "Add exercises or activities..."}))


class ExamPracticalContentForm(forms.Form):
    objectives = forms.CharField(required=False, label="Practical Objectives", widget=forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "What should students achieve?"}))
    materials = forms.CharField(required=False, label="Materials and Equipment", widget=forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "List the required materials and equipment..."}))
    procedures = forms.CharField(required=False, label="Procedure", widget=forms.Textarea(attrs={"class": "form-control", "rows": 10, "placeholder": "Describe the practical procedure step by step..."}))
    activities = forms.CharField(required=False, label="Practical Activities", widget=forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "Enter practical tasks for students..."}))
    expected_results = forms.CharField(required=False, label="Expected Results", widget=forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "Describe the expected observations or results..."}))
    safety_notes = forms.CharField(required=False, label="Safety Notes", widget=forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Include relevant safety precautions..."}))


class ExamRevisionContentForm(forms.Form):
    topic = forms.CharField(required=False, label="Revision Topic", max_length=255, widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter the topic..."}))
    summary = forms.CharField(required=False, label="Topic Summary", widget=forms.Textarea(attrs={"class": "form-control", "rows": 8, "placeholder": "Write a concise revision summary..."}))
    key_points = forms.CharField(required=False, label="Important Points", widget=forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "List essential facts, formulas and concepts..."}))
    formulas = forms.CharField(required=False, label="Formulas and Rules", widget=forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Enter relevant formulas, rules or principles..."}))
    revision_exercises = forms.CharField(required=False, label="Revision Exercises", widget=forms.Textarea(attrs={"class": "form-control", "rows": 8, "placeholder": "Add practice exercises..."}))


class ExamMockExamContentForm(forms.Form):
    instructions = forms.CharField(required=False, label="Examination Instructions", widget=forms.Textarea(attrs={"class": "form-control", "rows": 7, "placeholder": "Enter instructions candidates should read before starting..."}))
    duration_minutes = forms.IntegerField(required=False, min_value=1, label="Duration (minutes)", widget=forms.NumberInput(attrs={"class": "form-control", "min": "1", "placeholder": "e.g. 60"}))
    total_marks = forms.IntegerField(required=False, min_value=1, label="Total Marks", widget=forms.NumberInput(attrs={"class": "form-control", "min": "1", "placeholder": "Enter total marks..."}))


# =============================================================
# EXAM PRACTICE — QUESTION FORM
# =============================================================


class ExamQuestionForm(forms.ModelForm):
    QUESTION_RESOURCE_TYPES = {
        "past_questions",
        "solutions",
        "topic_exercise",
        "mock_exam",
        "practical",
        "revision",
    }

    class Meta:
        model = ExamQuestion
        fields = [
            "resource",
            "source_question",
            "question_number",
            "question_type",
            "question_text",
            "correct_answer",
            "solution",
            "explanation",
            "marks",
            "image",
            "published",
            "order",
        ]

        widgets = {
            "resource": forms.Select(attrs={"class": "form-select"}),
            "source_question": forms.Select(attrs={"class": "form-select"}),
            "question_number": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "1",
            }),
            "question_type": forms.Select(attrs={"class": "form-select"}),
            "question_text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 6,
                "placeholder": "Enter the question...",
            }),
            "correct_answer": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Enter the correct answer...",
            }),
            "solution": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 8,
                "placeholder": "Enter the detailed solution or workings...",
            }),
            "explanation": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Add an additional explanation if needed...",
            }),
            "marks": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "1",
            }),
            "image": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
        }

    RESOURCE_GUIDANCE = {
        "past_questions": {
            "question_text": (
                "Past Question",
                "Enter the original examination question.",
            ),
            "correct_answer": (
                "Correct Answer",
                "Enter the officially correct answer.",
            ),
            "solution": (
                "Worked Solution",
                "Show calculations or the steps needed to reach the answer.",
            ),
            "explanation": (
                "Explanation",
                "Explain why the answer is correct.",
            ),
        },
        "solutions": {
            "question_text": (
                "Question to Solve",
                "Enter a question to explain. You may write an independent question or link an existing Past Question.",
            ),
            "correct_answer": (
                "Correct Answer",
                "Enter the final correct answer.",
            ),
            "solution": (
                "Step-by-Step Solution",
                "Show the complete reasoning, calculations or working.",
            ),
            "explanation": (
                "Explanation",
                "Clarify the concept behind the answer.",
            ),
        },
        "topic_exercise": {
            "question_text": (
                "Exercise Question",
                "Enter the question students should practise.",
            ),
            "correct_answer": (
                "Expected Answer",
                "Enter the expected answer.",
            ),
            "solution": (
                "Worked Answer",
                "Provide the working or method where necessary.",
            ),
            "explanation": (
                "Teaching Explanation",
                "Explain the answer to help students learn.",
            ),
        },
        "mock_exam": {
            "question_text": (
                "Mock Examination Question",
                "Enter the examination question.",
            ),
            "correct_answer": (
                "Correct Answer",
                "Enter the correct answer used for marking.",
            ),
            "solution": (
                "Solution",
                "Provide the solution if students will be allowed to review it.",
            ),
            "explanation": (
                "Explanation",
                "Add an explanation where appropriate.",
            ),
        },
        "practical": {
            "question_text": (
                "Practical Task or Question",
                "Describe the practical task, observation or problem.",
            ),
            "correct_answer": (
                "Expected Result or Answer",
                "Enter the expected result or answer.",
            ),
            "solution": (
                "Procedure / Worked Answer",
                "Describe the procedure or working.",
            ),
            "explanation": (
                "Explanation",
                "Explain the expected result or underlying principle.",
            ),
        },
        "revision": {
            "question_text": (
                "Revision Question",
                "Enter a question testing an important revision topic.",
            ),
            "correct_answer": (
                "Correct Answer",
                "Enter the correct answer.",
            ),
            "solution": (
                "Worked Answer",
                "Provide calculations or steps where necessary.",
            ),
            "explanation": (
                "Revision Explanation",
                "Explain the key concept students should remember.",
            ),
        },
    }

    @staticmethod
    def source_question_label(obj):
        resource = obj.resource

        exam_name = resource.exam.name
        subject_name = (
            resource.subject.name
            if resource.subject_id
            else "No subject"
        )
        year_name = (
            resource.year.year
            if resource.year_id
            else "No year"
        )

        question_number = (
            obj.question_number
            if obj.question_number
            else obj.pk
        )

        question_text = (
            obj.question_text or ""
        ).strip().replace("\n", " ")

        if len(question_text) > 65:
            question_text = question_text[:65] + "..."

        return (
            f"{exam_name} - {subject_name} - {year_name} - "
            f"Q{question_number}: {question_text}"
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["source_question"].required = False
        self.fields["source_question"].empty_label = (
            "No linked Past Question (independent question)"
        )

        resource_id = None

        if self.is_bound:
            resource_id = self.data.get(
                self.add_prefix("resource")
            )

        if not resource_id:
            resource_id = self.initial.get("resource")

        if not resource_id and self.instance and self.instance.pk:
            resource_id = self.instance.resource_id

        if isinstance(resource_id, ExamResource):
            resource = resource_id
        else:
            try:
                resource = ExamResource.objects.select_related(
                    "exam",
                    "subject",
                    "year",
                ).get(pk=resource_id)
            except (
                ExamResource.DoesNotExist,
                TypeError,
                ValueError,
            ):
                resource = None

        self.fields["resource"].queryset = (
            ExamResource.objects.filter(
                resource_type__in=self.QUESTION_RESOURCE_TYPES
            )
            .select_related(
                "exam",
                "subject",
                "year",
            )
            .order_by(
                "exam__name",
                "subject__name",
                "-year__year",
                "title",
            )
        )

        self.fields["resource"].label_from_instance = (
            lambda obj: (
                f"{obj.exam.name} - "
                f"{obj.subject.name if obj.subject_id else 'No subject'} - "
                f"{obj.year.year if obj.year_id else 'No year'} - "
                f"{obj.get_resource_type_display()} - {obj.title}"
            )
        )

        if resource and resource.resource_type == "solutions":
            source_queryset = ExamQuestion.objects.filter(
                resource__resource_type="past_questions",
                resource__exam_id=resource.exam_id,
                resource__subject_id=resource.subject_id,
            )

            if resource.year_id:
                source_queryset = source_queryset.filter(
                    resource__year_id=resource.year_id,
                )

            self.fields["source_question"].queryset = (
                source_queryset
                .select_related(
                    "resource",
                    "resource__exam",
                    "resource__subject",
                    "resource__year",
                )
                .order_by(
                    "resource__year__year",
                    "resource__title",
                    "question_number",
                )
            )
        else:
            self.fields["source_question"].queryset = (
                ExamQuestion.objects.none()
            )

        self.fields["source_question"].label_from_instance = (
            self.source_question_label
        )

        if resource:
            guidance = self.RESOURCE_GUIDANCE.get(
                resource.resource_type,
                {},
            )

            for field_name, (label, help_text) in guidance.items():
                if field_name in self.fields:
                    self.fields[field_name].label = label
                    self.fields[field_name].help_text = help_text

            if resource.resource_type == "solutions":
                self.fields["source_question"].label = (
                    "Link to Existing Past Question (Optional)"
                )
                self.fields["source_question"].help_text = (
                    "Leave this blank to create an independent solution "
                    "question. Choose a question only when this solution "
                    "is based on an existing Past Question."
                )
            else:
                self.fields["source_question"].help_text = (
                    "Source-question linking is available only for Solutions."
                )

    def clean(self):
        cleaned_data = super().clean()

        resource = cleaned_data.get("resource")
        source_question = cleaned_data.get("source_question")

        if (
            resource
            and resource.resource_type not in self.QUESTION_RESOURCE_TYPES
        ):
            self.add_error(
                "resource",
                "Questions cannot be added to this resource type. "
                "Use Exam Preparation lesson management for lessons.",
            )

        if source_question:
            if not resource or resource.resource_type != "solutions":
                self.add_error(
                    "source_question",
                    "An existing Past Question can only be linked "
                    "to a Solutions resource.",
                )
            else:
                source_resource = source_question.resource

                if (
                    source_resource.resource_type != "past_questions"
                    or source_resource.exam_id != resource.exam_id
                    or source_resource.subject_id != resource.subject_id
                    or (
                        resource.year_id
                        and source_resource.year_id != resource.year_id
                    )
                ):
                    self.add_error(
                        "source_question",
                        "The selected question must belong to a Past "
                        "Questions resource for the same examination "
                        "and subject, and the same year when one is set.",
                    )

        return cleaned_data

# =============================================================
# EXAM CHOICE
# =============================================================


class ExamChoiceForm(forms.ModelForm):
    class Meta:
        model = ExamChoice
        fields = ["text", "is_correct"]
        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Enter this answer choice...",
            }),
            "is_correct": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["text"].required = False
        self.fields["is_correct"].required = False


# =============================================================
# STORIES & NOVELS
# =============================================================

class StoryForm(forms.ModelForm):
    class Meta:
        model = Story
        fields = ["title", "slug", "description", "cover", "genre", "audience", "content_rating", "author_name", "status", "is_featured"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter story title"}),
            "slug": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. the-hidden-truth"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "Write a compelling story description..."}),
            "cover": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "genre": forms.Select(attrs={"class": "form-select"}),
            "audience": forms.Select(attrs={"class": "form-select"}),
            "content_rating": forms.Select(attrs={"class": "form-select"}),
            "author_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Author name"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "is_featured": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class StoryChapterForm(forms.ModelForm):
    class Meta:
        model = StoryChapter
        fields = ["story", "chapter_number", "title", "content", "is_published"]
        widgets = {
            "story": forms.Select(attrs={"class": "form-select"}),
            "chapter_number": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter chapter title"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 16, "placeholder": "Write the complete chapter content..."}),
            "is_published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["story"].queryset = Story.objects.order_by("-created_at")


# =============================================================
# PLAY & LEARN — GAMES
# =============================================================

class PlayGameForm(forms.ModelForm):
    class Meta:
        model = PlayGame
        fields = ["name", "slug", "url_name", "description", "category", "min_age", "max_age", "difficulty", "thumbnail", "is_published", "order"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter game name"}),
            "slug": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. memory-match"}),
            "url_name": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Describe this game..."}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "min_age": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "max_age": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
            "difficulty": forms.Select(attrs={"class": "form-select"}),
            "thumbnail": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "is_published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": "0"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        min_age = cleaned_data.get("min_age")
        max_age = cleaned_data.get("max_age")

        if min_age is not None and max_age is not None and min_age > max_age:
            self.add_error("max_age", "Maximum age cannot be lower than minimum age.")

        return cleaned_data


# =============================================================
# CURRICULUM MATERIAL
# =============================================================

class CurriculumMaterialForm(forms.ModelForm):
    class Meta:
        model = CurriculumMaterial
        fields = ["title", "file", "description", "published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Week 1 Study Material"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control", "accept": ".pdf,application/pdf"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Briefly describe the contents of this PDF."}),
            "published": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_file(self):
        uploaded_file = self.cleaned_data.get("file")

        if uploaded_file and not uploaded_file.name.lower().endswith(".pdf"):
            raise forms.ValidationError("Only PDF files are allowed.")

        return uploaded_file


# =============================================================
# NURSERY MANAGEMENT FORMS
# =============================================================

from nursery.models import (
    NurseryClass,
    NurserySubject,
    NurseryTerm,
    NurseryWeek,
    NurseryCurriculumLesson,
    NurseryStory,
    NurseryGame,
)


class NurseryClassForm(forms.ModelForm):
    class Meta:
        model = NurseryClass
        fields = [
            "name",
            "class_type",
            "description",
            "min_age",
            "max_age",
            "price",
            "order",
            "is_active",
        ]
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Nursery 1",
            }),
            "class_type": forms.Select(attrs={
                "class": "form-select",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "min_age": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "max_age": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "price": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
                "step": "0.01",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        min_age = cleaned_data.get("min_age")
        max_age = cleaned_data.get("max_age")

        if min_age is not None and max_age is not None and min_age > max_age:
            self.add_error(
                "max_age",
                "Maximum age cannot be lower than minimum age.",
            )

        return cleaned_data

    def clean_price(self):
        price = self.cleaned_data.get("price")

        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")

        return price


class NurserySubjectForm(forms.ModelForm):
    class Meta:
        model = NurserySubject
        fields = [
            "nursery_class",
            "name",
            "description",
            "order",
            "is_active",
        ]
        widgets = {
            "nursery_class": forms.Select(attrs={
                "class": "form-select",
            }),
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter subject name",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["nursery_class"].queryset = (
            NurseryClass.objects.order_by("order", "name")
        )

        self.fields["nursery_class"].label_from_instance = (
            lambda obj: obj.name
        )


class NurseryTermForm(forms.ModelForm):
    class Meta:
        model = NurseryTerm
        fields = [
            "nursery_subject",
            "name",
            "term_type",
            "order",
        ]
        widgets = {
            "nursery_subject": forms.Select(attrs={
                "class": "form-select",
            }),
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. First Term",
            }),
            "term_type": forms.Select(attrs={
                "class": "form-select",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["nursery_subject"].queryset = (
            NurserySubject.objects.select_related(
                "nursery_class"
            ).order_by(
                "nursery_class__order",
                "nursery_class__name",
                "order",
                "name",
            )
        )

        self.fields["nursery_subject"].label_from_instance = (
            lambda obj: f"{obj.nursery_class.name} - {obj.name}"
        )


class NurseryWeekForm(forms.ModelForm):
    class Meta:
        model = NurseryWeek
        fields = [
            "nursery_term",
            "number",
            "title",
            "overview",
            "activities",
        ]
        widgets = {
            "nursery_term": forms.Select(attrs={
                "class": "form-select",
            }),
            "number": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "1",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Optional week title",
            }),
            "overview": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "activities": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["nursery_term"].queryset = (
            NurseryTerm.objects.select_related(
                "nursery_subject",
                "nursery_subject__nursery_class",
            ).order_by(
                "nursery_subject__nursery_class__order",
                "nursery_subject__nursery_class__name",
                "nursery_subject__name",
                "order",
            )
        )

        self.fields["nursery_term"].label_from_instance = (
            lambda obj: (
                f"{obj.nursery_subject.nursery_class.name} - "
                f"{obj.nursery_subject.name} - {obj.name}"
            )
        )


class NurseryCurriculumLessonForm(forms.ModelForm):
    class Meta:
        model = NurseryCurriculumLesson
        fields = [
            "nursery_week",
            "title",
            "description",
            "objectives",
            "content",
            "examples",
            "key_points",
            "activity",
            "practical",
            "image",
            "audio",
            "order",
            "published",
        ]
        widgets = {
            "nursery_week": forms.Select(attrs={
                "class": "form-select",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter lesson title",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
            }),
            "objectives": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
            }),
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 10,
            }),
            "examples": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "key_points": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "activity": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "practical": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "image": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
            "audio": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "audio/*",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["nursery_week"].queryset = (
            NurseryWeek.objects.select_related(
                "nursery_term",
                "nursery_term__nursery_subject",
                "nursery_term__nursery_subject__nursery_class",
            ).order_by(
                "nursery_term__nursery_subject__nursery_class__order",
                "nursery_term__nursery_subject__nursery_class__name",
                "nursery_term__nursery_subject__name",
                "nursery_term__order",
                "number",
            )
        )

        self.fields["nursery_week"].label_from_instance = (
            lambda obj: (
                f"{obj.nursery_term.nursery_subject.nursery_class.name} - "
                f"{obj.nursery_term.nursery_subject.name} - "
                f"{obj.nursery_term.name} - Week {obj.number}"
            )
        )


class NurseryStoryForm(forms.ModelForm):
    class Meta:
        model = NurseryStory
        fields = [
            "title",
            "summary",
            "content",
            "cover_image",
            "audio",
            "nursery_classes",
            "order",
            "published",
        ]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter story title",
            }),
            "summary": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
            }),
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 12,
            }),
            "cover_image": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
            "audio": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "audio/*",
            }),
            "nursery_classes": forms.SelectMultiple(attrs={
                "class": "form-select",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["nursery_classes"].queryset = (
            NurseryClass.objects.order_by("order", "name")
        )


class NurseryGameForm(forms.ModelForm):
    class Meta:
        model = NurseryGame
        fields = [
            "title",
            "description",
            "category",
            "game_key",
            "instructions",
            "min_age",
            "max_age",
            "thumbnail",
            "nursery_classes",
            "order",
            "published",
        ]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter game title",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
            }),
            "category": forms.Select(attrs={
                "class": "form-select",
            }),
            "game_key": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Unique game identifier",
            }),
            "instructions": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
            }),
            "min_age": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "max_age": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "thumbnail": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
            "nursery_classes": forms.SelectMultiple(attrs={
                "class": "form-select",
            }),
            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
            }),
            "published": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["nursery_classes"].queryset = (
            NurseryClass.objects.order_by("order", "name")
        )

    def clean(self):
        cleaned_data = super().clean()
        min_age = cleaned_data.get("min_age")
        max_age = cleaned_data.get("max_age")

        if min_age is not None and max_age is not None and min_age > max_age:
            self.add_error(
                "max_age",
                "Maximum age cannot be lower than minimum age.",
            )

        return cleaned_data

