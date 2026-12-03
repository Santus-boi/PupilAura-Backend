
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from play_learn.models import PlayGame, GameAttempt
from play_learn.game_builder_models import (
    GameContent,
    GameQuestion,
    GameAnswer,
)
from play_learn.game_builder_forms import (
    GameContentForm,
    GameQuestionForm,
    GameAnswerForm,
)
from play_learn.views import BUILT_IN_GAMES

from .admin_access import admin_required
from .forms import PlayGameForm


# ============================================================
# PLAY & LEARN — GAMES MANAGEMENT
# ============================================================

@admin_required
def play_games(request):
    """Display and filter all Play & Learn games."""

    games = PlayGame.objects.all().order_by("order", "name")

    search = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        games = games.filter(name__icontains=search)

    if category:
        games = games.filter(category=category)

    if status == "published":
        games = games.filter(is_published=True)
    elif status == "unpublished":
        games = games.filter(is_published=False)

    context = {
        "games": games,
        "search": search,
        "selected_category": category,
        "selected_status": status,
        "categories": PlayGame.Category.choices,
        "total_games": PlayGame.objects.count(),
        "published_games": PlayGame.objects.filter(
            is_published=True
        ).count(),
        "unpublished_games": PlayGame.objects.filter(
            is_published=False
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/play_games.html",
        context,
    )


# ============================================================
# SYNCHRONIZE BUILT-IN GAMES
# ============================================================

@admin_required
@require_POST
def sync_builtin_play_games(request):
    """
    Register missing built-in games in the database.

    Existing records are preserved.
    """

    created_count = 0
    existing_count = 0

    try:
        with transaction.atomic():
            for position, item in enumerate(
                BUILT_IN_GAMES,
                start=1,
            ):
                url_name = item["url_name"]
                slug = item["slug"]

                game = (
                    PlayGame.objects
                    .filter(url_name=url_name)
                    .order_by("pk")
                    .first()
                )

                if game is None:
                    game = PlayGame.objects.filter(
                        slug=slug
                    ).first()

                if game is not None:
                    if not game.url_name:
                        game.url_name = url_name
                        game.save(update_fields=["url_name"])

                    existing_count += 1
                    continue

                PlayGame.objects.create(
                    name=item["name"],
                    slug=slug,
                    url_name=url_name,
                    description=item["description"],
                    category=item["category"],
                    min_age=item["min_age"],
                    max_age=item["max_age"],
                    difficulty=item["difficulty"],
                    is_published=True,
                    order=position * 10,
                )

                created_count += 1

    except IntegrityError:
        messages.error(
            request,
            "Game synchronization could not be completed because "
            "a database conflict occurred. No partial changes "
            "were committed.",
        )
        return redirect("admin_dashboard:play_games")

    if created_count:
        messages.success(
            request,
            f"Synchronization completed. {created_count} missing "
            f"game(s) registered successfully. "
            f"{existing_count} existing game(s) preserved.",
        )
    else:
        messages.info(
            request,
            f"All built-in games are already registered. "
            f"{existing_count} existing game(s) were preserved.",
        )

    return redirect("admin_dashboard:play_games")


# ============================================================
# CREATE GAME
# ============================================================

@admin_required
def play_game_create(request):
    """Create a new Play & Learn game."""

    if request.method == "POST":
        form = PlayGameForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            game = form.save()

            messages.success(
                request,
                f"Game '{game.name}' created successfully.",
            )

            return redirect(
                "admin_dashboard:play_game_detail",
                game_id=game.pk,
            )
    else:
        form = PlayGameForm()

    return render(
        request,
        "admin_dashboard/play_game_form.html",
        {
            "form": form,
            "page_title": "Create Game",
            "form_title": "Add a New Game",
            "submit_text": "Create Game",
        },
    )


# ============================================================
# GAME DETAIL
# ============================================================

@admin_required
def play_game_detail(request, game_id):
    """Display game information and its recent attempts."""

    game = get_object_or_404(
        PlayGame,
        pk=game_id,
    )

    attempts = (
        GameAttempt.objects
        .filter(game=game)
        .select_related("user")
        .order_by("-started_at")
    )

    game_content = (
        GameContent.objects
        .filter(game=game)
        .first()
    )

    context = {
        "game": game,
        "game_content": game_content,
        "attempts": attempts[:30],
        "total_attempts": attempts.count(),
        "completed_attempts": attempts.filter(
            status="completed"
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/play_game_detail.html",
        context,
    )


# ============================================================
# EDIT GAME
# ============================================================

@admin_required
def play_game_edit(request, game_id):
    """Edit an existing Play & Learn game."""

    game = get_object_or_404(
        PlayGame,
        pk=game_id,
    )

    if request.method == "POST":
        form = PlayGameForm(
            request.POST,
            request.FILES,
            instance=game,
        )

        if form.is_valid():
            game = form.save()

            messages.success(
                request,
                f"Game '{game.name}' updated successfully.",
            )

            return redirect(
                "admin_dashboard:play_game_detail",
                game_id=game.pk,
            )
    else:
        form = PlayGameForm(instance=game)

    return render(
        request,
        "admin_dashboard/play_game_form.html",
        {
            "form": form,
            "game": game,
            "page_title": "Edit Game",
            "form_title": f"Edit {game.name}",
            "submit_text": "Save Changes",
        },
    )


# ============================================================
# DELETE GAME
# ============================================================

@admin_required
def play_game_delete(request, game_id):
    """Delete a game after explicit POST confirmation."""

    game = get_object_or_404(
        PlayGame,
        pk=game_id,
    )

    if request.method == "POST":
        game_name = game.name

        try:
            game.delete()

            messages.success(
                request,
                f"Game '{game_name}' deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This game could not be deleted because related records "
                "prevent its removal.",
            )

        return redirect("admin_dashboard:play_games")

    return redirect(
        "admin_dashboard:play_game_detail",
        game_id=game.pk,
    )


# ============================================================
# GAME BUILDER — CONTENT MANAGEMENT
# ============================================================

@admin_required
def game_content_create(request, game_id):
    """Create the builder content configuration for a game."""

    game = get_object_or_404(
        PlayGame,
        pk=game_id,
    )

    existing_content = GameContent.objects.filter(
        game=game
    ).first()

    if existing_content:
        messages.info(
            request,
            "This game already has builder content. "
            "You can edit its configuration.",
        )
        return redirect(
            "admin_dashboard:game_content_detail",
            content_id=existing_content.pk,
        )

    if request.method == "POST":
        form = GameContentForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            content = form.save(commit=False)
            content.game = game

            try:
                content.save()

                messages.success(
                    request,
                    f"Game Builder content created for '{game.name}'.",
                )

                return redirect(
                    "admin_dashboard:game_content_detail",
                    content_id=content.pk,
                )

            except IntegrityError:
                messages.error(
                    request,
                    "Builder content could not be created. "
                    "This game may already have builder content.",
                )
    else:
        form = GameContentForm(
            initial={"game": game.pk}
        )

    return render(
        request,
        "admin_dashboard/game_content_form.html",
        {
            "form": form,
            "game": game,
            "page_title": "Create Game Content",
            "form_title": f"Configure {game.name}",
            "submit_text": "Create Game Content",
        },
    )


@admin_required
def game_content_detail(request, content_id):
    """Display builder configuration, questions and answers."""

    content = get_object_or_404(
        GameContent.objects.select_related("game"),
        pk=content_id,
    )

    questions = (
        GameQuestion.objects
        .filter(content=content)
        .prefetch_related("answers")
        .order_by("order", "question_number", "pk")
    )

    context = {
        "content": content,
        "game": content.game,
        "questions": questions,
        "total_questions": questions.count(),
        "total_answers": GameAnswer.objects.filter(
            question__content=content
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/game_content_detail.html",
        context,
    )


@admin_required
def game_content_edit(request, content_id):
    """Edit a game's builder configuration."""

    content = get_object_or_404(
        GameContent.objects.select_related("game"),
        pk=content_id,
    )

    if request.method == "POST":
        form = GameContentForm(
            request.POST,
            request.FILES,
            instance=content,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Game Builder configuration updated successfully.",
            )

            return redirect(
                "admin_dashboard:game_content_detail",
                content_id=content.pk,
            )
    else:
        form = GameContentForm(instance=content)

    return render(
        request,
        "admin_dashboard/game_content_form.html",
        {
            "form": form,
            "content": content,
            "game": content.game,
            "page_title": "Edit Game Content",
            "form_title": f"Edit {content.game.name} Configuration",
            "submit_text": "Save Changes",
        },
    )


# ============================================================
# GAME BUILDER — QUESTION MANAGEMENT
# ============================================================

@admin_required
def game_question_create(request, content_id):
    """Add a question or activity to game content."""

    content = get_object_or_404(
        GameContent.objects.select_related("game"),
        pk=content_id,
    )

    if request.method == "POST":
        form = GameQuestionForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            question = form.save(commit=False)
            question.content = content

            if not question.question_number:
                question.question_number = (
                    content.questions.count() + 1
                )

            question.save()

            messages.success(
                request,
                "Game activity created successfully.",
            )

            return redirect(
                "admin_dashboard:game_content_detail",
                content_id=content.pk,
            )
    else:
        form = GameQuestionForm(
            initial={"content": content.pk}
        )

    return render(
        request,
        "admin_dashboard/game_question_form.html",
        {
            "form": form,
            "content": content,
            "game": content.game,
            "page_title": "Add Game Activity",
            "form_title": f"Add Activity to {content.game.name}",
            "submit_text": "Add Activity",
        },
    )


@admin_required
def game_question_edit(request, question_id):
    """Edit an existing game question or activity."""

    question = get_object_or_404(
        GameQuestion.objects.select_related(
            "content",
            "content__game",
        ),
        pk=question_id,
    )

    if request.method == "POST":
        form = GameQuestionForm(
            request.POST,
            request.FILES,
            instance=question,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Game activity updated successfully.",
            )

            return redirect(
                "admin_dashboard:game_content_detail",
                content_id=question.content_id,
            )
    else:
        form = GameQuestionForm(instance=question)

    return render(
        request,
        "admin_dashboard/game_question_form.html",
        {
            "form": form,
            "question": question,
            "content": question.content,
            "game": question.content.game,
            "page_title": "Edit Game Activity",
            "form_title": "Edit Activity",
            "submit_text": "Save Changes",
        },
    )


@admin_required
@require_POST
def game_question_delete(request, question_id):
    """Delete a game question or activity."""

    question = get_object_or_404(
        GameQuestion.objects.select_related("content"),
        pk=question_id,
    )

    content_id = question.content_id
    question.delete()

    messages.success(
        request,
        "Game activity and its associated answers deleted.",
    )

    return redirect(
        "admin_dashboard:game_content_detail",
        content_id=content_id,
    )


# ============================================================
# GAME BUILDER — ANSWER MANAGEMENT
# ============================================================

@admin_required
def game_answer_create(request, question_id):
    """Add an answer or answer option to a question."""

    question = get_object_or_404(
        GameQuestion.objects.select_related(
            "content",
            "content__game",
        ),
        pk=question_id,
    )

    if request.method == "POST":
        form = GameAnswerForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            answer = form.save(commit=False)
            answer.question = question
            answer.save()

            messages.success(
                request,
                "Answer option added successfully.",
            )

            return redirect(
                "admin_dashboard:game_content_detail",
                content_id=question.content_id,
            )
    else:
        form = GameAnswerForm(
            initial={"question": question.pk}
        )

    return render(
        request,
        "admin_dashboard/game_answer_form.html",
        {
            "form": form,
            "question": question,
            "content": question.content,
            "game": question.content.game,
            "page_title": "Add Answer",
            "form_title": "Add Answer Option",
            "submit_text": "Add Answer",
        },
    )


@admin_required
def game_answer_edit(request, answer_id):
    """Edit an existing answer option."""

    answer = get_object_or_404(
        GameAnswer.objects.select_related(
            "question",
            "question__content",
            "question__content__game",
        ),
        pk=answer_id,
    )

    if request.method == "POST":
        form = GameAnswerForm(
            request.POST,
            request.FILES,
            instance=answer,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Answer option updated successfully.",
            )

            return redirect(
                "admin_dashboard:game_content_detail",
                content_id=answer.question.content_id,
            )
    else:
        form = GameAnswerForm(instance=answer)

    return render(
        request,
        "admin_dashboard/game_answer_form.html",
        {
            "form": form,
            "answer": answer,
            "question": answer.question,
            "content": answer.question.content,
            "game": answer.question.content.game,
            "page_title": "Edit Answer",
            "form_title": "Edit Answer Option",
            "submit_text": "Save Changes",
        },
    )


@admin_required
@require_POST
def game_answer_delete(request, answer_id):
    """Delete an answer option."""

    answer = get_object_or_404(
        GameAnswer.objects.select_related("question"),
        pk=answer_id,
    )

    content_id = answer.question.content_id
    answer.delete()

    messages.success(
        request,
        "Answer option deleted successfully.",
    )

    return redirect(
        "admin_dashboard:game_content_detail",
        content_id=content_id,
    )
