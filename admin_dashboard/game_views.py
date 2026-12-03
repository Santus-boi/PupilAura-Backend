
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from play_learn.models import PlayGame, GameAttempt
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

    Existing records are preserved. The function does not
    overwrite existing descriptions, publication settings,
    thumbnails, ordering, or other administrator changes.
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

                # First, look for an existing record by route.
                game = (
                    PlayGame.objects
                    .filter(url_name=url_name)
                    .order_by("pk")
                    .first()
                )

                # If no route match exists, check the unique slug.
                if game is None:
                    game = PlayGame.objects.filter(
                        slug=slug
                    ).first()

                if game is not None:
                    # Preserve the existing record.
                    # Only fill an empty route name when safe.
                    if not game.url_name:
                        game.url_name = url_name
                        game.save(update_fields=["url_name"])

                    existing_count += 1
                    continue

                # Create only genuinely missing games.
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
