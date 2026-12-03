
from django import forms

from .models import PlayGame
from .game_builder_models import (
    GameContent,
    GameQuestion,
    GameAnswer,
)


# ==========================================================
# SHARED FORM STYLING
# ==========================================================

class GameBuilderFormMixin:

    def apply_bootstrap_classes(self):
        for field in self.fields.values():
            widget = field.widget

            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "form-check-input"

            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"

            elif isinstance(widget, forms.SelectMultiple):
                widget.attrs["class"] = "form-select"

            elif isinstance(widget, forms.ClearableFileInput):
                widget.attrs["class"] = "form-control"

            else:
                widget.attrs["class"] = "form-control"

            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault("rows", 4)


# ==========================================================
# GAME CONFIGURATION FORM
# ==========================================================

class GameContentForm(GameBuilderFormMixin, forms.ModelForm):

    class Meta:
        model = GameContent

        fields = [
            "game",
            "game_format",
            "introduction",
            "instructions",
            "completion_message",
            "time_limit_seconds",
            "max_attempts",
            "pass_percentage",
            "shuffle_questions",
            "shuffle_answers",
            "show_feedback",
            "show_explanations",
            "allow_retry",
            "show_correct_answers",
            "settings",
        ]

        widgets = {
            "introduction": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Introduce the game to students.",
                }
            ),
            "instructions": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Explain how students should play.",
                }
            ),
            "completion_message": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Message shown after completion.",
                }
            ),
            "settings": forms.Textarea(
                attrs={
                    "rows": 6,
                    "placeholder": '{"example_setting": true}',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["game"].queryset = PlayGame.objects.all()

        self.fields["game"].help_text = (
            "Select the existing Play & Learn game this content belongs to."
        )

        self.fields["time_limit_seconds"].help_text = (
            "Enter 0 for no overall time limit."
        )

        self.fields["max_attempts"].help_text = (
            "Enter 0 to allow unlimited attempts."
        )

        self.fields["pass_percentage"].help_text = (
            "A value between 0 and 100."
        )

        self.fields["settings"].help_text = (
            "Enter valid JSON configuration as an object."
        )

        self.apply_bootstrap_classes()

    def clean_settings(self):
        value = self.cleaned_data.get("settings")

        if value is None:
            return {}

        if not isinstance(value, dict):
            raise forms.ValidationError(
                "Game settings must be a JSON object."
            )

        return value

    def clean(self):
        cleaned_data = super().clean()

        game = cleaned_data.get("game")

        if game:
            existing = GameContent.objects.filter(
                game=game
            )

            if self.instance.pk:
                existing = existing.exclude(
                    pk=self.instance.pk
                )

            if existing.exists():
                self.add_error(
                    "game",
                    "This game already has builder content. "
                    "Edit its existing configuration instead.",
                )

        return cleaned_data


# ==========================================================
# GAME QUESTION FORM
# ==========================================================

class GameQuestionForm(GameBuilderFormMixin, forms.ModelForm):

    class Meta:
        model = GameQuestion

        fields = [
            "content",
            "question_number",
            "question_type",
            "prompt",
            "instruction",
            "hint",
            "explanation",
            "image",
            "audio",
            "points",
            "time_limit_seconds",
            "is_required",
            "is_published",
            "data",
            "order",
        ]

        widgets = {
            "prompt": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Enter the question or activity prompt.",
                }
            ),
            "instruction": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Optional activity instructions.",
                }
            ),
            "hint": forms.Textarea(
                attrs={
                    "rows": 2,
                    "placeholder": "Optional hint for students.",
                }
            ),
            "explanation": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Explain the correct answer.",
                }
            ),
            "data": forms.Textarea(
                attrs={
                    "rows": 6,
                    "placeholder": '{"example_setting": "value"}',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["content"].queryset = (
            GameContent.objects.select_related("game").all()
        )

        self.fields["content"].label_from_instance = (
            lambda obj: obj.game.name
        )

        self.fields["data"].help_text = (
            "Enter valid JSON configuration as an object."
        )

        self.apply_bootstrap_classes()

    def clean_data(self):
        value = self.cleaned_data.get("data")

        if value is None:
            return {}

        if not isinstance(value, dict):
            raise forms.ValidationError(
                "Question data must be a JSON object."
            )

        return value

    def clean_question_number(self):
        number = self.cleaned_data.get("question_number")

        if number is not None and number < 1:
            raise forms.ValidationError(
                "Question number must be at least 1."
            )

        return number


# ==========================================================
# GAME ANSWER FORM
# ==========================================================

class GameAnswerForm(GameBuilderFormMixin, forms.ModelForm):

    class Meta:
        model = GameAnswer

        fields = [
            "question",
            "answer_text",
            "image",
            "audio",
            "is_correct",
            "match_key",
            "explanation",
            "data",
            "order",
        ]

        widgets = {
            "answer_text": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Enter the answer or matching item.",
                }
            ),
            "match_key": forms.TextInput(
                attrs={
                    "placeholder": "Example: pair_1",
                }
            ),
            "explanation": forms.Textarea(
                attrs={
                    "rows": 2,
                    "placeholder": "Optional answer explanation.",
                }
            ),
            "data": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": '{"position": 1}',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["question"].queryset = (
            GameQuestion.objects.select_related(
                "content",
                "content__game",
            ).all()
        )

        self.fields["question"].label_from_instance = (
            lambda obj: (
                f"{obj.content.game.name} - "
                f"Activity {obj.question_number}"
            )
        )

        self.fields["data"].help_text = (
            "Enter valid JSON configuration as an object."
        )

        self.apply_bootstrap_classes()

    def clean_data(self):
        value = self.cleaned_data.get("data")

        if value is None:
            return {}

        if not isinstance(value, dict):
            raise forms.ValidationError(
                "Answer data must be a JSON object."
            )

        return value
