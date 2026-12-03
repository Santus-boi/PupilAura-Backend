
# =========================================================
# PLAY & LEARN HOMEPAGE
# =========================================================

def home(request):
    """
    Main landing page for PupilAura Play & Learn.

    Displays the built-in game catalogue alongside
    published database-managed games.
    """

    age_groups = [
        {
            "name": "Little Explorers",
            "age": "3–5 years",
            "description": "Discover letters, colours, shapes and sounds.",
            "icon": "bi-balloon-heart-fill",
            "theme": "little",
        },
        {
            "name": "Young Learners",
            "age": "6–8 years",
            "description": "Build spelling, reading and mathematics skills.",
            "icon": "bi-stars",
            "theme": "young",
        },
        {
            "name": "Junior Explorers",
            "age": "9–12 years",
            "description": "Explore science, puzzles, vocabulary and adventures.",
            "icon": "bi-rocket-takeoff-fill",
            "theme": "junior",
        },
        {
            "name": "Teen Innovators",
            "age": "13–17 years",
            "description": "Challenge your mind with logic, coding and strategy.",
            "icon": "bi-lightning-charge-fill",
            "theme": "teen",
        },
        {
            "name": "Adult Zone",
            "age": "18+ years",
            "description": "Enjoy brain training, puzzles and knowledge challenges.",
            "icon": "bi-trophy-fill",
            "theme": "adult",
        },
    ]

    play_categories = [
        {
            "name": "Arcade Games",
            "description": (
                "Play exciting games, beat challenges "
                "and unlock achievements."
            ),
            "icon": "bi-controller",
            "theme": "arcade",
        },
        {
            "name": "Learn & Play",
            "description": (
                "Turn mathematics, spelling, science and "
                "other subjects into games."
            ),
            "icon": "bi-mortarboard-fill",
            "theme": "learn",
        },
        {
            "name": "Speaking Lab",
            "description": (
                "Listen to words and practise pronunciation "
                "and speaking."
            ),
            "icon": "bi-mic-fill",
            "theme": "speaking",
        },
        {
            "name": "Cartoon World",
            "description": (
                "Discover animated stories, characters "
                "and interactive adventures."
            ),
            "icon": "bi-film",
            "theme": "cartoon",
        },
    ]

    games = get_available_play_games()
    games = prepare_play_games(games)

    context = {
        "age_groups": age_groups,
        "play_categories": play_categories,
        "games": games,
    }

    return render(
        request,
        "play_learn/home.html",
        context,
    )
