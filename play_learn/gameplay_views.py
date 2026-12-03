
import hashlib
import json
import random
import re
import secrets

from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST

from .models import PlayGame, GameAttempt
from .game_builder_models import (
    GameContent,
    GameQuestion,
    GameAnswer,
)


# =========================================================
# GENERAL HELPERS
# =========================================================

def _json_error(message, status=400):
    return JsonResponse({
        "success": False,
        "error": message,
    }, status=status)


def _parse_json_request(request):
    try:
        data = json.loads(request.body or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None

    return data if isinstance(data, dict) else None


def _get_media_url(field):
    if not field:
        return ""

    try:
        return field.url
    except (ValueError, AttributeError):
        return ""


def _get_guest_token(request):
    token = request.session.get("play_learn_guest_token")

    if not token:
        token = secrets.token_urlsafe(32)
        request.session["play_learn_guest_token"] = token

    return token


def _hash_guest_token(token):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def _verify_attempt_owner(request, attempt):
    if attempt.user_id:
        return (
            request.user.is_authenticated
            and attempt.user_id == request.user.id
        )

    token = request.session.get("play_learn_guest_token")

    if not token:
        return False

    stored_hash = (
        attempt.extra_data or {}
    ).get("guest_token_hash")

    if not stored_hash:
        return False

    return secrets.compare_digest(
        stored_hash,
        _hash_guest_token(token),
    )


def _get_attempt_duration(attempt):
    return max(
        0,
        int(
            (
                timezone.now() - attempt.started_at
            ).total_seconds()
        ),
    )


def _get_published_questions(content):
    return list(
        content.questions.filter(
            is_published=True
        ).prefetch_related(
            "answers"
        ).order_by(
            "order",
            "question_number",
            "id",
        )
    )


def _get_maximum_score(questions):
    return sum(
        question.points
        for question in questions
        if question.question_type != GameQuestion.QuestionType.CONTENT
    )


def _build_question_payload(question, answer_ids=None):
    """
    Build safe student-facing question data.

    Never expose:
    - is_correct
    - correct_answer
    - accepted_answers
    - grading configuration
    """

    answers = list(question.answers.all())

    if answer_ids is not None:
        answer_map = {
            answer.id: answer
            for answer in answers
        }

        answers = [
            answer_map[answer_id]
            for answer_id in answer_ids
            if answer_id in answer_map
        ]

    return {
        "id": question.id,
        "number": question.question_number,
        "type": question.question_type,
        "prompt": question.prompt,
        "instruction": question.instruction,
        "hint": question.hint,
        "image_url": _get_media_url(question.image),
        "audio_url": _get_media_url(question.audio),
        "points": question.points,
        "time_limit_seconds": question.time_limit_seconds,
        "required": question.is_required,
        "answers": [
            {
                "id": answer.id,
                "text": answer.answer_text,
                "image_url": _get_media_url(answer.image),
                "audio_url": _get_media_url(answer.audio),
            }
            for answer in answers
        ],
    }


# =========================================================
# STUDENT-FACING GAME PAGE
# =========================================================

def builder_game_play(request, slug):
    """
    Display a published administrator-created game.

    The actual question sequence is returned by the
    start endpoint after an attempt is created.
    """

    game = get_object_or_404(
        PlayGame.objects.select_related("game_content"),
        slug=slug,
        is_published=True,
        url_name="",
    )

    content = get_object_or_404(
        GameContent,
        game=game,
    )

    questions = _get_published_questions(content)

    playable_questions = [
        question
        for question in questions
        if question.question_type != GameQuestion.QuestionType.CONTENT
    ]

    context = {
        "game": game,
        "content": content,
        "total_questions": len(playable_questions),
        "total_activities": len(questions),
        "maximum_score": _get_maximum_score(questions),
    }

    return render(
        request,
        "play_learn/builder_game_play.html",
        context,
    )


# =========================================================
# START GAME ATTEMPT
# =========================================================

@require_POST
@csrf_protect
def builder_game_start(request, slug):
    """
    Start an attempt for a published custom game.

    Returns the ordered question payload required by
    the student-facing gameplay interface.
    """

    game = get_object_or_404(
        PlayGame,
        slug=slug,
        is_published=True,
        url_name="",
    )

    content = get_object_or_404(
        GameContent,
        game=game,
    )

    questions = _get_published_questions(content)

    if not questions:
        return _json_error(
            "This game does not have any published activities."
        )

    playable_questions = [
        question
        for question in questions
        if question.question_type != GameQuestion.QuestionType.CONTENT
    ]

    if not playable_questions:
        return _json_error(
            "This game does not have any playable questions."
        )

    user = (
        request.user
        if request.user.is_authenticated
        else None
    )

    extra_data = {
        "builder_game": True,
        "question_order": [],
        "required_question_ids": [],
        "answer_order": {},
        "builder_answers": {},
    }

    question_order = [
        question.id
        for question in questions
    ]

    if content.shuffle_questions:
        random.shuffle(question_order)

    extra_data["question_order"] = question_order

    extra_data["required_question_ids"] = [
        question.id
        for question in playable_questions
        if question.is_required
    ]

    for question in questions:
        answer_ids = list(
            question.answers.values_list(
                "id",
                flat=True,
            )
        )

        if content.shuffle_answers:
            random.shuffle(answer_ids)

        extra_data["answer_order"][str(question.id)] = answer_ids

    if user is None:
        token = _get_guest_token(request)

        guest_hash = _hash_guest_token(token)

        extra_data["guest_token_hash"] = guest_hash

        previous_attempts = GameAttempt.objects.filter(
            user__isnull=True,
            game=game,
            extra_data__guest_token_hash=guest_hash,
        )

    else:
        previous_attempts = GameAttempt.objects.filter(
            user=user,
            game=game,
        )

    if content.max_attempts:
        if previous_attempts.count() >= content.max_attempts:
            return _json_error(
                "You have reached the maximum number of attempts for this game.",
                status=403,
            )

    maximum_score = _get_maximum_score(questions)

    attempt = GameAttempt(
        user=user,
        game=game,
        score=0,
        max_score=maximum_score,
        status=GameAttempt.Status.STARTED,
        extra_data=extra_data,
    )

    try:
        attempt.full_clean()
        attempt.save()
    except ValidationError:
        return _json_error(
            "The game attempt could not be started."
        )

    question_map = {
        question.id: question
        for question in questions
    }

    ordered_questions = []

    for question_id in question_order:
        question = question_map.get(question_id)

        if not question:
            continue

        answer_ids = extra_data["answer_order"].get(
            str(question.id),
            [],
        )

        ordered_questions.append(
            _build_question_payload(
                question,
                answer_ids,
            )
        )

    return JsonResponse({
        "success": True,
        "attempt_id": attempt.id,
        "question_count": len(playable_questions),
        "activity_count": len(questions),
        "required_question_ids": extra_data[
            "required_question_ids"
        ],
        "questions": ordered_questions,
        "max_score": maximum_score,
        "time_limit_seconds": content.time_limit_seconds,
        "started_at": attempt.started_at.isoformat(),
    })


# =========================================================
# ANSWER VALIDATION
# =========================================================

def _normalise_text(value):
    if not isinstance(value, str):
        return ""

    return re.sub(
        r"\s+",
        " ",
        value.strip().casefold(),
    )


def _evaluate_text_answer(question, submitted):
    if not isinstance(submitted, str):
        return False

    accepted = list(
        question.answers.filter(
            is_correct=True
        ).values_list(
            "answer_text",
            flat=True,
        )
    )

    question_data = question.data or {}

    expected = question_data.get("correct_answer")

    if isinstance(expected, str):
        accepted.append(expected)

    additional = question_data.get(
        "accepted_answers",
        [],
    )

    if isinstance(additional, list):
        accepted.extend(
            item
            for item in additional
            if isinstance(item, str)
        )

    for answer in question.answers.filter(is_correct=True):
        additional_answers = (
            answer.data or {}
        ).get("accepted_answers", [])

        if isinstance(additional_answers, list):
            accepted.extend(
                item
                for item in additional_answers
                if isinstance(item, str)
            )

    submitted_normalised = _normalise_text(submitted)

    return bool(
        submitted_normalised
        and any(
            submitted_normalised == _normalise_text(item)
            for item in accepted
        )
    )


def _evaluate_matching_answer(question, submitted):
    """
    Each matching key must appear on exactly two answers.

    The student submits pairs of answer IDs.
    """

    if not isinstance(submitted, list):
        return False

    items = {
        answer.id: answer.match_key
        for answer in question.answers.all()
        if answer.match_key
    }

    if not items:
        return False

    key_counts = {}

    for match_key in items.values():
        key_counts[match_key] = (
            key_counts.get(match_key, 0) + 1
        )

    if any(count != 2 for count in key_counts.values()):
        return False

    if len(submitted) != len(key_counts):
        return False

    used = set()

    for pair in submitted:
        if not isinstance(pair, list) or len(pair) != 2:
            return False

        try:
            first = int(pair[0])
            second = int(pair[1])
        except (TypeError, ValueError):
            return False

        if (
            first == second
            or first not in items
            or second not in items
            or first in used
            or second in used
        ):
            return False

        if items[first] != items[second]:
            return False

        used.add(first)
        used.add(second)

    return len(used) == len(items)


def _evaluate_ordering_answer(question, submitted):
    if not isinstance(submitted, list):
        return False

    try:
        submitted_ids = [
            int(item)
            for item in submitted
        ]
    except (TypeError, ValueError):
        return False

    answers = list(
        question.answers.filter(
            is_correct=True
        ).order_by(
            "order",
            "id",
        )
    )

    if not answers:
        return False

    expected_ids = [
        answer.id
        for answer in answers
    ]

    return submitted_ids == expected_ids


def _evaluate_structured_answer(question, submitted):
    expected = (
        question.data or {}
    ).get("correct_answer")

    if expected is None:
        return False

    if isinstance(expected, str) and isinstance(submitted, str):
        return (
            _normalise_text(expected)
            == _normalise_text(submitted)
        )

    return submitted == expected


def evaluate_game_answer(question, submitted):
    """
    Evaluate answers using server-side model data.
    """

    question_type = question.question_type

    if question_type in {
        GameQuestion.QuestionType.MULTIPLE_CHOICE,
        GameQuestion.QuestionType.TRUE_FALSE,
    }:
        try:
            answer_id = int(submitted)
        except (TypeError, ValueError):
            return False

        return question.answers.filter(
            id=answer_id,
            is_correct=True,
        ).exists()

    if question_type in {
        GameQuestion.QuestionType.SHORT_ANSWER,
        GameQuestion.QuestionType.FILL_BLANK,
        GameQuestion.QuestionType.SPELLING,
    }:
        return _evaluate_text_answer(
            question,
            submitted,
        )

    if question_type == GameQuestion.QuestionType.MATCHING:
        return _evaluate_matching_answer(
            question,
            submitted,
        )

    if question_type == GameQuestion.QuestionType.ORDERING:
        return _evaluate_ordering_answer(
            question,
            submitted,
        )

    if question_type == GameQuestion.QuestionType.INTERACTIVE:
        return _evaluate_structured_answer(
            question,
            submitted,
        )

    return False


# =========================================================
# SUBMIT ONE ANSWER
# =========================================================

@require_POST
@csrf_protect
def builder_game_submit_answer(request, attempt_id):
    """
    Validate and record one answer.

    Scores are calculated on the server.
    Duplicate submissions are rejected.
    """

    data = _parse_json_request(request)

    if data is None:
        return _json_error("Invalid request data.")

    question_id = data.get("question_id")

    if isinstance(question_id, bool):
        return _json_error("Invalid question.")

    try:
        question_id = int(question_id)
    except (TypeError, ValueError):
        return _json_error("Invalid question.")

    if "answer" not in data:
        return _json_error("An answer is required.")

    submitted_answer = data["answer"]

    if isinstance(submitted_answer, str):
        if len(submitted_answer) > 5000:
            return _json_error("Your answer is too long.")

    elif isinstance(submitted_answer, list):
        if len(submitted_answer) > 200:
            return _json_error("Invalid answer data.")

    elif isinstance(submitted_answer, dict):
        if len(submitted_answer) > 100:
            return _json_error("Invalid answer data.")

    elif submitted_answer is not None and not isinstance(
        submitted_answer,
        (int, float, bool),
    ):
        return _json_error("Unsupported answer format.")

    with transaction.atomic():
        attempt = get_object_or_404(
            GameAttempt.objects.select_for_update(),
            id=attempt_id,
            extra_data__builder_game=True,
        )

        if not _verify_attempt_owner(request, attempt):
            return _json_error(
                "Permission denied.",
                status=403,
            )

        if attempt.status != GameAttempt.Status.STARTED:
            return _json_error(
                "This game attempt is no longer active.",
                status=400,
            )

        content = get_object_or_404(
            GameContent,
            game=attempt.game,
        )

        extra_data = attempt.extra_data or {}

        question_order = extra_data.get(
            "question_order",
            [],
        )

        if question_id not in question_order:
            return _json_error(
                "This activity is not part of the attempt."
            )

        question = get_object_or_404(
            GameQuestion,
            id=question_id,
            content=content,
            is_published=True,
        )

        if question.question_type == GameQuestion.QuestionType.CONTENT:
            return _json_error(
                "Content activities do not accept answers."
            )

        previous_answers = extra_data.get(
            "builder_answers",
            {},
        )

        question_key = str(question.id)

        if question_key in previous_answers:
            return _json_error(
                "This activity has already been answered.",
                status=409,
            )

        duration = _get_attempt_duration(attempt)

        if (
            content.time_limit_seconds
            and duration > content.time_limit_seconds
        ):
            attempt.status = GameAttempt.Status.ABANDONED
            attempt.duration_seconds = duration

            attempt.save(
                update_fields=[
                    "status",
                    "duration_seconds",
                ]
            )

            return _json_error(
                "The game time limit has expired."
            )

        correct = evaluate_game_answer(
            question,
            submitted_answer,
        )

        earned_points = (
            question.points
            if correct
            else 0
        )

        previous_answers[question_key] = {
            "correct": correct,
            "points": earned_points,
            "submitted_at": timezone.now().isoformat(),
        }

        extra_data["builder_answers"] = previous_answers

        attempt.extra_data = extra_data
        attempt.score += earned_points
        attempt.duration_seconds = duration

        try:
            attempt.full_clean()
        except ValidationError:
            return _json_error(
                "The answer could not be recorded."
            )

        attempt.save(
            update_fields=[
                "extra_data",
                "score",
                "duration_seconds",
            ]
        )

        response = {
            "success": True,
            "correct": correct,
            "earned_points": earned_points,
            "score": attempt.score,
            "max_score": attempt.max_score,
        }

        if content.show_feedback:
            response["feedback"] = (
                "Correct! Well done."
                if correct
                else "Not quite. Keep learning."
            )

        if content.show_explanations and question.explanation:
            response["explanation"] = question.explanation

        if content.show_correct_answers:
            if question.question_type in {
                GameQuestion.QuestionType.MULTIPLE_CHOICE,
                GameQuestion.QuestionType.TRUE_FALSE,
                GameQuestion.QuestionType.SHORT_ANSWER,
                GameQuestion.QuestionType.FILL_BLANK,
                GameQuestion.QuestionType.SPELLING,
            }:
                response["correct_answers"] = list(
                    question.answers.filter(
                        is_correct=True
                    ).values_list(
                        "answer_text",
                        flat=True,
                    )
                )

        return JsonResponse(response)


# =========================================================
# FINISH GAME ATTEMPT
# =========================================================

@require_POST
@csrf_protect
def builder_game_finish(request, attempt_id):
    """
    Complete or abandon an attempt.

    Required questions must be answered before completion.
    Final score and percentage are calculated by the server.
    """

    data = _parse_json_request(request)

    if data is None:
        return _json_error("Invalid request data.")

    requested_status = data.get(
        "status",
        "completed",
    )

    if requested_status not in {
        "completed",
        "abandoned",
    }:
        return _json_error(
            "Invalid completion status."
        )

    with transaction.atomic():
        attempt = get_object_or_404(
            GameAttempt.objects.select_for_update(),
            id=attempt_id,
            extra_data__builder_game=True,
        )

        if not _verify_attempt_owner(request, attempt):
            return _json_error(
                "Permission denied.",
                status=403,
            )

        if attempt.status != GameAttempt.Status.STARTED:
            return _json_error(
                "This game attempt has already ended.",
                status=400,
            )

        content = get_object_or_404(
            GameContent,
            game=attempt.game,
        )

        duration = _get_attempt_duration(attempt)

        extra_data = attempt.extra_data or {}

        answers = extra_data.get(
            "builder_answers",
            {},
        )

        required_question_ids = {
            int(question_id)
            for question_id in extra_data.get(
                "required_question_ids",
                [],
            )
        }

        answered_question_ids = set()

        for question_id in answers:
            try:
                answered_question_ids.add(
                    int(question_id)
                )
            except (TypeError, ValueError):
                continue

        if requested_status == "completed":
            if not required_question_ids.issubset(
                answered_question_ids
            ):
                return _json_error(
                    "Complete all required activities before finishing the game."
                )

            if (
                content.time_limit_seconds
                and duration > content.time_limit_seconds
            ):
                requested_status = "abandoned"

        now = timezone.now()

        attempt.duration_seconds = duration

        if requested_status == "completed":
            attempt.status = GameAttempt.Status.COMPLETED
            attempt.completed_at = now
        else:
            attempt.status = GameAttempt.Status.ABANDONED
            attempt.completed_at = None

        try:
            attempt.full_clean()
        except ValidationError:
            return _json_error(
                "The game attempt could not be completed."
            )

        attempt.save(
            update_fields=[
                "status",
                "completed_at",
                "duration_seconds",
            ]
        )

        percentage = attempt.percentage

        passed = (
            requested_status == "completed"
            and percentage >= content.pass_percentage
        )

        return JsonResponse({
            "success": True,
            "status": attempt.status,
            "score": attempt.score,
            "max_score": attempt.max_score,
            "percentage": percentage,
            "passed": passed,
            "pass_percentage": content.pass_percentage,
            "duration_seconds": duration,
            "completion_message": content.completion_message,
        })
