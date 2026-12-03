
from django.urls import path

from . import views
from . import gameplay_views


app_name = "play_learn"


urlpatterns = [
    # =====================================================
    # MAIN PAGES
    # =====================================================

    path("", views.home, name="home"),
    path("games/", views.game_arcade, name="game_arcade"),

    # =====================================================
    # CUSTOM GAME BUILDER - STUDENT GAMEPLAY
    # =====================================================

    path(
        "games/custom/<slug:slug>/play/",
        gameplay_views.builder_game_play,
        name="builder_game_play",
    ),

    path(
        "games/custom/<slug:slug>/start/",
        gameplay_views.builder_game_start,
        name="builder_game_start",
    ),

    path(
        "games/custom/attempt/<int:attempt_id>/answer/",
        gameplay_views.builder_game_submit_answer,
        name="builder_game_submit_answer",
    ),

    path(
        "games/custom/attempt/<int:attempt_id>/finish/",
        gameplay_views.builder_game_finish,
        name="builder_game_finish",
    ),

    # =====================================================
    # CUSTOM GAME DETAILS
    # =====================================================

    path(
        "games/custom/<slug:slug>/",
        views.custom_game_detail,
        name="custom_game_detail",
    ),

    # =====================================================
    # LEARNING GAMES
    # =====================================================

    path(
        "alphabet-adventure/",
        views.alphabet_adventure,
        name="alphabet_adventure",
    ),

    path(
        "math-challenge/",
        views.math_challenge,
        name="math_challenge",
    ),

    path(
        "word-builder/",
        views.word_builder,
        name="word_builder",
    ),

    path(
        "pronunciation-lab/",
        views.pronunciation_lab,
        name="pronunciation_lab",
    ),

    # =====================================================
    # ARCADE GAMES
    # =====================================================

    path(
        "memory-match/",
        views.memory_match,
        name="memory_match",
    ),

    path(
        "bubble-pop/",
        views.bubble_pop,
        name="bubble_pop",
    ),

    path(
        "whack-a-mole/",
        views.whack_a_mole,
        name="whack_a_mole",
    ),

    path(
        "number-ninja/",
        views.number_ninja,
        name="number_ninja",
    ),

    path(
        "color-rush/",
        views.color_rush,
        name="color_rush",
    ),

    path(
        "simon-says/",
        views.simon_says,
        name="simon_says",
    ),

    path(
        "treasure-hunt/",
        views.treasure_hunt,
        name="treasure_hunt",
    ),

    path(
        "maze-runner/",
        views.maze_runner,
        name="maze_runner",
    ),

    # =====================================================
    # STRATEGY GAMES
    # =====================================================

    path(
        "chess-master/",
        views.chess_master,
        name="chess_master",
    ),

    path(
        "sudoku-challenge/",
        views.sudoku_challenge,
        name="sudoku_challenge",
    ),

    path(
        "detective-case-files/",
        views.detective_case_files,
        name="detective_case_files",
    ),

    path(
        "tower-defense/",
        views.tower_defense,
        name="tower_defense",
    ),

    path(
        "word-master/",
        views.word_master,
        name="word_master",
    ),

    # =====================================================
    # BUSINESS & FINANCE GAMES
    # =====================================================

    path(
        "business-tycoon/",
        views.business_tycoon,
        name="business_tycoon",
    ),

    path(
        "stock-market-simulator/",
        views.stock_market_simulator,
        name="stock_market_simulator",
    ),

    # =====================================================
    # CARTOON WORLD
    # =====================================================

    path(
        "cartoon-adventure/",
        views.cartoon_adventure,
        name="cartoon_adventure",
    ),

    path(
        "cartoon-stories/",
        views.cartoon_stories,
        name="cartoon_stories",
    ),

    # =====================================================
    # STORIES & NOVELS
    # =====================================================

    path(
        "stories/",
        views.story_library,
        name="story_library",
    ),

    path(
        "stories/<slug:slug>/",
        views.story_detail,
        name="story_detail",
    ),

    path(
        "stories/<slug:slug>/chapter/<int:chapter_number>/",
        views.read_story_chapter,
        name="read_story_chapter",
    ),

    path(
        "stories/<slug:slug>/bookmark/",
        views.toggle_story_bookmark,
        name="toggle_story_bookmark",
    ),

    path(
        "my-library/",
        views.my_story_library,
        name="my_story_library",
    ),

    # =====================================================
    # EXISTING GAME ATTEMPTS
    # =====================================================

    path(
        "attempt-start/",
        views.start_game_attempt,
        name="attempt_start",
    ),

    path(
        "attempt-finish/<int:attempt_id>/",
        views.finish_game_attempt,
        name="attempt_finish",
    ),
]
