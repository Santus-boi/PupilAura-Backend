from django.contrib import messages
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from play_learn.models import PlayGame, GameAttempt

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

    context = {
        "game": game,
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
