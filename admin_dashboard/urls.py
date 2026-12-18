
from django.urls import path

from . import (
    ai_views,
    assessment_views,
    community_views,
    course_views,
    curriculum_material_views,
    curriculum_structure_views,
    curriculum_views,
    dashboard_views,
    exam_preparation_views,
    exam_practice_views,
    exam_syllabus_views,
    exam_views,
    game_views,
    lesson_views,
    parent_views,
    pricing_views,
    resource_generator_views,
    story_views,
    student_views,
    tech_views,
    nursery_views,
    document_upload_views,
    syllabus_extraction_views,
    syllabus_processing_views,
    neon_migration,
    neon_data_transfer,
)


app_name = "admin_dashboard"


urlpatterns = [

    # =========================================================
    # ADMIN DASHBOARD
    # =========================================================

    path("", dashboard_views.dashboard, name="dashboard"),

   path(
    "neon-migration/",
    neon_migration.run_neon_migrations,
    name="neon_migration",
),
path(
    "neon-data-transfer/",
    neon_data_transfer.transfer_operational_data_to_neon,
    name="neon_data_transfer",
),

    # DEDICATED DOCUMENT UPLOAD CENTRE
path(
    "documents/upload/",
    document_upload_views.document_upload,
    name="document_upload",
),

path(
    "documents/<int:syllabus_id>/extract-text/",
    syllabus_extraction_views.extract_syllabus_text,
    name="extract_syllabus_text",
),

path(
    "documents/<int:syllabus_id>/process/",
    syllabus_processing_views.process_exam_syllabus,
    name="process_exam_syllabus",
),

    # =========================================================
    # STUDENTS
    # =========================================================

    path("students/", student_views.students, name="students"),
    path(
        "students/<int:student_id>/",
        student_views.student_detail,
        name="student_detail",
    ),

    # =========================================================
    # PARENT MANAGEMENT
    # =========================================================

    path(
        "parents/",
        parent_views.parent_overview,
        name="parent_overview",
    ),
    path(
        "parents/accounts/",
        parent_views.parent_accounts,
        name="parent_accounts",
    ),
    path(
        "parents/connections/",
        parent_views.parent_connections,
        name="parent_connections",
    ),
    path(
        "parents/connections/<int:connection_id>/action/",
        parent_views.parent_connection_action,
        name="parent_connection_action",
    ),
    path(
        "parents/invitations/",
        parent_views.parent_invitations,
        name="parent_invitations",
    ),

    # =========================================================
    # CURRICULUM
    # =========================================================

    path("curriculum/", curriculum_views.curriculum, name="curriculum"),

    # EDUCATION LEVELS
    path("curriculum/levels/", curriculum_views.education_levels, name="education_levels"),
    path("curriculum/levels/create/", curriculum_views.education_level_create, name="education_level_create"),
    path("curriculum/levels/<int:level_id>/", curriculum_views.education_level_detail, name="education_level_detail"),
    path("curriculum/levels/<int:level_id>/edit/", curriculum_views.education_level_edit, name="education_level_edit"),
    path("curriculum/levels/<int:level_id>/delete/", curriculum_views.education_level_delete, name="education_level_delete"),

    # SCHOOL CLASSES
    path("curriculum/classes/", curriculum_views.school_classes, name="school_classes"),
    path("curriculum/classes/create/", curriculum_views.school_class_create, name="school_class_create"),
    path("curriculum/classes/<int:class_id>/", curriculum_views.school_class_detail, name="school_class_detail"),
    path("curriculum/classes/<int:class_id>/edit/", curriculum_views.school_class_edit, name="school_class_edit"),
    path("curriculum/classes/<int:class_id>/delete/", curriculum_views.school_class_delete, name="school_class_delete"),

    # SUBJECTS
    path("curriculum/subjects/", curriculum_structure_views.subjects, name="subjects"),
    path("curriculum/subjects/create/", curriculum_structure_views.subject_create, name="subject_create"),
    path("curriculum/subjects/<int:subject_id>/", curriculum_structure_views.subject_detail, name="subject_detail"),
    path("curriculum/subjects/<int:subject_id>/edit/", curriculum_structure_views.subject_edit, name="subject_edit"),
    path("curriculum/subjects/<int:subject_id>/delete/", curriculum_structure_views.subject_delete, name="subject_delete"),

    # TERMS
    path("curriculum/terms/", curriculum_structure_views.terms, name="terms"),
    path("curriculum/terms/create/", curriculum_structure_views.term_create, name="term_create"),
    path("curriculum/terms/<int:term_id>/", curriculum_structure_views.term_detail, name="term_detail"),
    path("curriculum/terms/<int:term_id>/edit/", curriculum_structure_views.term_edit, name="term_edit"),
    path("curriculum/terms/<int:term_id>/delete/", curriculum_structure_views.term_delete, name="term_delete"),

    # WEEKS
    path("curriculum/weeks/", curriculum_structure_views.weeks, name="weeks"),
    path("curriculum/weeks/create/", curriculum_structure_views.week_create, name="week_create"),
    path("curriculum/weeks/<int:week_id>/", curriculum_structure_views.week_detail, name="week_detail"),
    path("curriculum/weeks/<int:week_id>/edit/", curriculum_structure_views.week_edit, name="week_edit"),
    path("curriculum/weeks/<int:week_id>/delete/", curriculum_structure_views.week_delete, name="week_delete"),

    # =========================================================
    # LESSONS AND LESSON CONTENT
    # =========================================================

    path("curriculum/lessons/", lesson_views.lessons, name="lessons"),
    path("curriculum/lessons/create/", lesson_views.lesson_create, name="lesson_create"),
    path("curriculum/lessons/<int:lesson_id>/", lesson_views.lesson_detail, name="lesson_detail"),
    path("curriculum/lessons/<int:lesson_id>/edit/", lesson_views.lesson_edit, name="lesson_edit"),
    path("curriculum/lessons/<int:lesson_id>/delete/", lesson_views.lesson_delete, name="lesson_delete"),

    path("curriculum/lessons/<int:lesson_id>/content/", lesson_views.lesson_content, name="lesson_content"),

    # LESSON VIDEOS
    path("curriculum/lessons/<int:lesson_id>/videos/add/", lesson_views.lesson_video_add, name="lesson_video_add"),
    path("curriculum/videos/<int:video_id>/edit/", lesson_views.lesson_video_edit, name="lesson_video_edit"),
    path("curriculum/videos/<int:video_id>/delete/", lesson_views.lesson_video_delete, name="lesson_video_delete"),

    # LESSON IMAGES / DIAGRAMS
    path("curriculum/lessons/<int:lesson_id>/images/add/", lesson_views.lesson_image_add, name="lesson_image_add"),
    path("curriculum/images/<int:image_id>/edit/", lesson_views.lesson_image_edit, name="lesson_image_edit"),
    path("curriculum/images/<int:image_id>/delete/", lesson_views.lesson_image_delete, name="lesson_image_delete"),

    # LESSON RESOURCES
    path("curriculum/lessons/<int:lesson_id>/resources/add/", lesson_views.lesson_resource_add, name="lesson_resource_add"),
    path("curriculum/resources/<int:resource_id>/edit/", lesson_views.lesson_resource_edit, name="lesson_resource_edit"),
    path("curriculum/resources/<int:resource_id>/delete/", lesson_views.lesson_resource_delete, name="lesson_resource_delete"),

    # CURRICULUM STUDY MATERIALS
    path(
        "curriculum/materials/<str:level>/<int:object_id>/",
        curriculum_material_views.curriculum_material_manage,
        name="curriculum_material_manage",
    ),
    path(
        "curriculum/materials/<str:level>/<int:object_id>/delete/",
        curriculum_material_views.curriculum_material_delete,
        name="curriculum_material_delete",
    ),

    # INDEPENDENT COURSES
    path("curriculum/courses/", course_views.courses, name="courses"),
    path("curriculum/courses/create/", course_views.course_create, name="course_create"),
    path("curriculum/courses/<int:course_id>/", course_views.course_detail, name="course_detail"),
    path("curriculum/courses/<int:course_id>/edit/", course_views.course_edit, name="course_edit"),
    path("curriculum/courses/<int:course_id>/delete/", course_views.course_delete, name="course_delete"),

    # =========================================================
    # NURSERY MANAGEMENT
    # =========================================================

    path(
        "nursery/",
        nursery_views.nursery_overview,
        name="nursery_overview",
    ),

    # NURSERY CLASSES
    path("nursery/classes/", nursery_views.nursery_classes, name="nursery_classes"),
    path("nursery/classes/create/", nursery_views.nursery_class_create, name="nursery_class_create"),
    path("nursery/classes/<int:class_id>/", nursery_views.nursery_class_detail, name="nursery_class_detail"),
    path("nursery/classes/<int:class_id>/edit/", nursery_views.nursery_class_edit, name="nursery_class_edit"),
    path("nursery/classes/<int:class_id>/delete/", nursery_views.nursery_class_delete, name="nursery_class_delete"),
    path("nursery/classes/<int:class_id>/toggle/", nursery_views.nursery_class_toggle, name="nursery_class_toggle"),

    # ENROLLMENTS
    path("nursery/enrollments/", nursery_views.nursery_enrollments, name="nursery_enrollments"),
    path("nursery/enrollments/<int:enrollment_id>/", nursery_views.nursery_enrollment_detail, name="nursery_enrollment_detail"),
    path("nursery/enrollments/<int:enrollment_id>/revoke/", nursery_views.nursery_enrollment_revoke, name="nursery_enrollment_revoke"),

    # SUBJECTS
    path("nursery/subjects/", nursery_views.nursery_subjects, name="nursery_subjects"),
    path("nursery/subjects/create/", nursery_views.nursery_subject_create, name="nursery_subject_create"),
    path("nursery/subjects/<int:subject_id>/", nursery_views.nursery_subject_detail, name="nursery_subject_detail"),
    path("nursery/subjects/<int:subject_id>/edit/", nursery_views.nursery_subject_edit, name="nursery_subject_edit"),
    path("nursery/subjects/<int:subject_id>/delete/", nursery_views.nursery_subject_delete, name="nursery_subject_delete"),

    # TERMS
    path("nursery/terms/", nursery_views.nursery_terms, name="nursery_terms"),
    path("nursery/terms/create/", nursery_views.nursery_term_create, name="nursery_term_create"),
    path("nursery/terms/<int:term_id>/", nursery_views.nursery_term_detail, name="nursery_term_detail"),
    path("nursery/terms/<int:term_id>/edit/", nursery_views.nursery_term_edit, name="nursery_term_edit"),
    path("nursery/terms/<int:term_id>/delete/", nursery_views.nursery_term_delete, name="nursery_term_delete"),

    # WEEKS
    path("nursery/weeks/", nursery_views.nursery_weeks, name="nursery_weeks"),
    path("nursery/weeks/create/", nursery_views.nursery_week_create, name="nursery_week_create"),
    path("nursery/weeks/<int:week_id>/", nursery_views.nursery_week_detail, name="nursery_week_detail"),
    path("nursery/weeks/<int:week_id>/edit/", nursery_views.nursery_week_edit, name="nursery_week_edit"),
    path("nursery/weeks/<int:week_id>/delete/", nursery_views.nursery_week_delete, name="nursery_week_delete"),

    # CURRICULUM LESSONS
    path("nursery/lessons/", nursery_views.nursery_lessons, name="nursery_lessons"),
    path("nursery/lessons/create/", nursery_views.nursery_lesson_create, name="nursery_lesson_create"),
    path("nursery/lessons/<int:lesson_id>/", nursery_views.nursery_lesson_detail, name="nursery_lesson_detail"),
    path("nursery/lessons/<int:lesson_id>/edit/", nursery_views.nursery_lesson_edit, name="nursery_lesson_edit"),
    path("nursery/lessons/<int:lesson_id>/delete/", nursery_views.nursery_lesson_delete, name="nursery_lesson_delete"),

    # STORIES
    path("nursery/stories/", nursery_views.nursery_stories, name="nursery_stories"),
    path("nursery/stories/create/", nursery_views.nursery_story_create, name="nursery_story_create"),
    path("nursery/stories/<int:story_id>/", nursery_views.nursery_story_detail, name="nursery_story_detail"),
    path("nursery/stories/<int:story_id>/edit/", nursery_views.nursery_story_edit, name="nursery_story_edit"),
    path("nursery/stories/<int:story_id>/delete/", nursery_views.nursery_story_delete, name="nursery_story_delete"),

    # GAMES
    path("nursery/games/", nursery_views.nursery_games, name="nursery_games"),
    path("nursery/games/create/", nursery_views.nursery_game_create, name="nursery_game_create"),
    path("nursery/games/<int:game_id>/", nursery_views.nursery_game_detail, name="nursery_game_detail"),
    path("nursery/games/<int:game_id>/edit/", nursery_views.nursery_game_edit, name="nursery_game_edit"),
    path("nursery/games/<int:game_id>/delete/", nursery_views.nursery_game_delete, name="nursery_game_delete"),

    # LEARNER PROGRESS
    path("nursery/progress/", nursery_views.nursery_progress, name="nursery_progress"),
    path("nursery/progress/<int:progress_id>/", nursery_views.nursery_progress_detail, name="nursery_progress_detail"),

    # PUBLISHING ACTIONS
    path(
        "nursery/content/<str:content_type>/<int:content_id>/toggle/",
        nursery_views.nursery_content_toggle,
        name="nursery_content_toggle",
    ),
    # =========================================================
    # TECHNOLOGY COURSES
    # =========================================================

    # TECH CATEGORIES
    path("tech/categories/", tech_views.tech_categories, name="tech_categories"),
    path("tech/categories/create/", tech_views.tech_category_create, name="tech_category_create"),
    path("tech/categories/<int:category_id>/", tech_views.tech_category_detail, name="tech_category_detail"),
    path("tech/categories/<int:category_id>/edit/", tech_views.tech_category_edit, name="tech_category_edit"),
    path("tech/categories/<int:category_id>/delete/", tech_views.tech_category_delete, name="tech_category_delete"),

    # TECH COURSES
    path("tech/courses/", tech_views.tech_courses, name="tech_courses"),
    path("tech/courses/create/", tech_views.tech_course_create, name="tech_course_create"),
    path("tech/courses/<int:course_id>/", tech_views.tech_course_detail, name="tech_course_detail"),
    path("tech/courses/<int:course_id>/edit/", tech_views.tech_course_edit, name="tech_course_edit"),
    path("tech/courses/<int:course_id>/delete/", tech_views.tech_course_delete, name="tech_course_delete"),

    # TECH MODULES
    path("tech/modules/", tech_views.tech_modules, name="tech_modules"),
    path("tech/modules/create/", tech_views.tech_module_create, name="tech_module_create"),
    path("tech/modules/<int:module_id>/", tech_views.tech_module_detail, name="tech_module_detail"),
    path("tech/modules/<int:module_id>/edit/", tech_views.tech_module_edit, name="tech_module_edit"),
    path("tech/modules/<int:module_id>/delete/", tech_views.tech_module_delete, name="tech_module_delete"),

    # TECH LESSONS
    path("tech/lessons/", tech_views.tech_lessons, name="tech_lessons"),
    path("tech/lessons/create/", tech_views.tech_lesson_create, name="tech_lesson_create"),
    path("tech/lessons/<int:lesson_id>/", tech_views.tech_lesson_detail, name="tech_lesson_detail"),
    path("tech/lessons/<int:lesson_id>/edit/", tech_views.tech_lesson_edit, name="tech_lesson_edit"),
    path("tech/lessons/<int:lesson_id>/delete/", tech_views.tech_lesson_delete, name="tech_lesson_delete"),

    # TECH LESSON VIDEOS
    path("tech/lessons/<int:lesson_id>/videos/create/", tech_views.tech_lesson_video_create, name="tech_lesson_video_create"),
    path("tech/lesson-videos/<int:video_id>/edit/", tech_views.tech_lesson_video_edit, name="tech_lesson_video_edit"),
    path("tech/lesson-videos/<int:video_id>/delete/", tech_views.tech_lesson_video_delete, name="tech_lesson_video_delete"),

    # TECH LESSON IMAGES
    path("tech/lesson-images/<int:lesson_id>/images/create/", tech_views.tech_lesson_image_create, name="tech_lesson_image_create"),
    path("tech/lesson-images/<int:images_id>/edit/", tech_views.tech_lesson_image_edit, name="tech_lesson_image_edit"),
    path("tech/lesson-images/<int:images_id>/delete/", tech_views.tech_lesson_image_delete, name="tech_lesson_image_delete"),

    # TECH LESSON RESOURCES
    path("tech/lessons/<int:lesson_id>/resources/create/", tech_views.tech_lesson_resource_create, name="tech_lesson_resource_create"),
    path("tech/resources/<int:resource_id>/edit/", tech_views.tech_lesson_resource_edit, name="tech_lesson_resource_edit"),
    path("tech/resources/<int:resource_id>/delete/", tech_views.tech_lesson_resource_delete, name="tech_lesson_resource_delete"),

    # =========================================================
    # EXAM PREPARATION
    # =========================================================

    path("exams/", exam_preparation_views.exams, name="exams"),
    path("exams/create/", exam_preparation_views.exam_create, name="exam_create"),
    path("exams/<int:exam_id>/", exam_preparation_views.exam_detail, name="exam_detail"),
    path("exams/<int:exam_id>/edit/", exam_preparation_views.exam_edit, name="exam_edit"),
    path("exams/<int:exam_id>/delete/", exam_preparation_views.exam_delete, name="exam_delete"),

    # EXAM SUBJECTS
    path("exams/<int:exam_id>/subjects/", exam_preparation_views.exam_subjects, name="exam_subjects"),
    path("exams/<int:exam_id>/subjects/create/", exam_preparation_views.exam_subject_create, name="exam_subject_create"),
    path("exam-subjects/<int:subject_id>/", exam_preparation_views.exam_subject_detail, name="exam_subject_detail"),
    path("exam-subjects/<int:subject_id>/edit/", exam_preparation_views.exam_subject_edit, name="exam_subject_edit"),
    path("exam-subjects/<int:subject_id>/delete/", exam_preparation_views.exam_subject_delete, name="exam_subject_delete"),

    # EXAM YEARS
    path("exams/<int:exam_id>/years/", exam_preparation_views.exam_years, name="exam_years"),
    path("exams/<int:exam_id>/years/create/", exam_preparation_views.exam_year_create, name="exam_year_create"),
    path("exam-years/<int:year_id>/", exam_preparation_views.exam_year_detail, name="exam_year_detail"),
    path("exam-years/<int:year_id>/edit/", exam_preparation_views.exam_year_edit, name="exam_year_edit"),
    path("exam-years/<int:year_id>/delete/", exam_preparation_views.exam_year_delete, name="exam_year_delete"),

    # =========================================================
    # EXAM SYLLABUS — SYLLABI, TOPICS AND LESSONS
    # =========================================================

    path("exam-syllabi/", exam_syllabus_views.exam_syllabi, name="exam_syllabi"),
    path("exam-syllabi/create/", exam_syllabus_views.exam_syllabus_create, name="exam_syllabus_create"),
    path("exam-syllabi/<int:syllabus_id>/", exam_syllabus_views.exam_syllabus_detail, name="exam_syllabus_detail"),
    path("exam-syllabi/<int:syllabus_id>/edit/", exam_syllabus_views.exam_syllabus_edit, name="exam_syllabus_edit"),
    path("exam-syllabi/<int:syllabus_id>/delete/", exam_syllabus_views.exam_syllabus_delete, name="exam_syllabus_delete"),

    path("exam-syllabi/<int:syllabus_id>/topics/", exam_syllabus_views.syllabus_topics, name="syllabus_topics"),
    path("exam-syllabi/<int:syllabus_id>/topics/create/", exam_syllabus_views.syllabus_topic_create, name="syllabus_topic_create"),

    path("syllabus-topics/<int:topic_id>/", exam_syllabus_views.syllabus_topic_detail, name="syllabus_topic_detail"),
    path("syllabus-topics/<int:topic_id>/edit/", exam_syllabus_views.syllabus_topic_edit, name="syllabus_topic_edit"),
    path("syllabus-topics/<int:topic_id>/delete/", exam_syllabus_views.syllabus_topic_delete, name="syllabus_topic_delete"),

    path("syllabus-topics/<int:topic_id>/lessons/create/", exam_syllabus_views.topic_lesson_create, name="topic_lesson_create"),
    path("syllabus-lessons/<int:lesson_id>/", exam_syllabus_views.topic_lesson_detail, name="topic_lesson_detail"),
    path("syllabus-lessons/<int:lesson_id>/edit/", exam_syllabus_views.topic_lesson_edit, name="topic_lesson_edit"),
    path("syllabus-lessons/<int:lesson_id>/delete/", exam_syllabus_views.topic_lesson_delete, name="topic_lesson_delete"),

    # =========================================================
    # EXAM PRACTICE — RESOURCE MANAGEMENT
    # =========================================================

    path("exams/<int:exam_id>/resources/", exam_views.exam_resources, name="exam_resources"),
    path("exams/<int:exam_id>/resources/create/", exam_views.exam_resource_create, name="exam_resource_create"),
    path("exam-resources/<int:resource_id>/", exam_views.exam_resource_detail, name="exam_resource_detail"),
    path("exam-resources/<int:resource_id>/edit/", exam_views.exam_resource_edit, name="exam_resource_edit"),
    path("exam-resources/<int:resource_id>/delete/", exam_views.exam_resource_delete, name="exam_resource_delete"),

    # =========================================================
    # EXAM PRACTICE — QUESTIONS AND CHOICES
    # =========================================================

    path("exam-resources/<int:resource_id>/questions/", exam_practice_views.exam_questions, name="exam_questions"),
    path("exam-resources/<int:resource_id>/questions/create/", exam_practice_views.exam_question_create, name="exam_question_create"),
    path(
        "exam-resources/<int:resource_id>/questions/bulk-create/",
        exam_practice_views.exam_question_bulk_create,
        name="exam_question_bulk_create",
    ),

    path("exam-questions/<int:question_id>/", exam_practice_views.exam_question_detail, name="exam_question_detail"),
    path("exam-questions/<int:question_id>/edit/", exam_practice_views.exam_question_edit, name="exam_question_edit"),
    path("exam-questions/<int:question_id>/delete/", exam_practice_views.exam_question_delete, name="exam_question_delete"),

    path("exam-questions/<int:question_id>/choices/", exam_practice_views.exam_choices, name="exam_choices"),
    path("exam-questions/<int:question_id>/choices/create/", exam_practice_views.exam_choice_create, name="exam_choice_create"),
    path("exam-choices/<int:choice_id>/edit/", exam_practice_views.exam_choice_edit, name="exam_choice_edit"),
    path("exam-choices/<int:choice_id>/delete/", exam_practice_views.exam_choice_delete, name="exam_choice_delete"),

    # =========================================================
    # PLAY & LEARN — GAMES
    # =========================================================

    # GAME MANAGEMENT
    path(
        "play-learn/games/",
        game_views.play_games,
        name="play_games",
    ),
    path(
        "play-learn/games/create/",
        game_views.play_game_create,
        name="play_game_create",
    ),
    path(
        "play-learn/games/sync-built-in/",
        game_views.sync_builtin_play_games,
        name="sync_builtin_play_games",
    ),
    path(
        "play-learn/games/<int:game_id>/",
        game_views.play_game_detail,
        name="play_game_detail",
    ),
    path(
        "play-learn/games/<int:game_id>/edit/",
        game_views.play_game_edit,
        name="play_game_edit",
    ),
    path(
        "play-learn/games/<int:game_id>/delete/",
        game_views.play_game_delete,
        name="play_game_delete",
    ),

    # GAME BUILDER — CONFIGURATION
    path(
        "play-learn/games/<int:game_id>/builder/create/",
        game_views.game_content_create,
        name="game_content_create",
    ),
    path(
        "play-learn/game-content/<int:content_id>/",
        game_views.game_content_detail,
        name="game_content_detail",
    ),
    path(
        "play-learn/game-content/<int:content_id>/edit/",
        game_views.game_content_edit,
        name="game_content_edit",
    ),

    # GAME BUILDER — QUESTIONS / ACTIVITIES
    path(
        "play-learn/game-content/<int:content_id>/questions/create/",
        game_views.game_question_create,
        name="game_question_create",
    ),
    path(
        "play-learn/game-questions/<int:question_id>/edit/",
        game_views.game_question_edit,
        name="game_question_edit",
    ),
    path(
        "play-learn/game-questions/<int:question_id>/delete/",
        game_views.game_question_delete,
        name="game_question_delete",
    ),

    # GAME BUILDER — ANSWERS
    path(
        "play-learn/game-questions/<int:question_id>/answers/create/",
        game_views.game_answer_create,
        name="game_answer_create",
    ),
    path(
        "play-learn/game-answers/<int:answer_id>/edit/",
        game_views.game_answer_edit,
        name="game_answer_edit",
    ),
    path(
        "play-learn/game-answers/<int:answer_id>/delete/",
        game_views.game_answer_delete,
        name="game_answer_delete",
    ),


    # =========================================================
    # PLAY & LEARN — STORY LIBRARY
    # =========================================================

    path("play-learn/stories/", story_views.stories, name="stories"),
    path("play-learn/stories/create/", story_views.story_create, name="story_create"),
    path("play-learn/stories/<int:story_id>/", story_views.story_detail, name="story_detail"),
    path("play-learn/stories/<int:story_id>/edit/", story_views.story_edit, name="story_edit"),
    path("play-learn/stories/<int:story_id>/delete/", story_views.story_delete, name="story_delete"),

    # STORY LIBRARY CHAPTERS
    path("play-learn/stories/<int:story_id>/chapters/create/", story_views.story_chapter_create, name="story_chapter_create"),
    path("play-learn/chapters/<int:chapter_id>/edit/", story_views.story_chapter_edit, name="story_chapter_edit"),
    path("play-learn/chapters/<int:chapter_id>/delete/", story_views.story_chapter_delete, name="story_chapter_delete"),

    # STORY LIBRARY PUBLISHING
    path("play-learn/stories/<int:story_id>/publish/", story_views.story_publish_toggle, name="story_publish_toggle"),

    # =========================================================
    # PLAY & LEARN — INTERACTIVE CARTOON STORIES
    # =========================================================

    path("play-learn/cartoon-stories/", story_views.cartoon_stories, name="cartoon_stories"),
    path("play-learn/cartoon-stories/create/", story_views.cartoon_story_create, name="cartoon_story_create"),
    path("play-learn/cartoon-stories/<int:story_id>/", story_views.cartoon_story_detail, name="cartoon_story_detail"),
    path("play-learn/cartoon-stories/<int:story_id>/edit/", story_views.cartoon_story_edit, name="cartoon_story_edit"),
    path("play-learn/cartoon-stories/<int:story_id>/delete/", story_views.cartoon_story_delete, name="cartoon_story_delete"),

    # CARTOON STORY SCENES
    path("play-learn/cartoon-stories/<int:story_id>/scenes/create/", story_views.cartoon_scene_create, name="cartoon_scene_create"),
    path("play-learn/cartoon-scenes/<int:scene_id>/edit/", story_views.cartoon_scene_edit, name="cartoon_scene_edit"),
    path("play-learn/cartoon-scenes/<int:scene_id>/delete/", story_views.cartoon_scene_delete, name="cartoon_scene_delete"),

    # CARTOON STORY QUESTIONS
    path("play-learn/cartoon-stories/<int:story_id>/questions/create/", story_views.cartoon_question_create, name="cartoon_question_create"),
    path("play-learn/cartoon-questions/<int:question_id>/edit/", story_views.cartoon_question_edit, name="cartoon_question_edit"),
    path("play-learn/cartoon-questions/<int:question_id>/delete/", story_views.cartoon_question_delete, name="cartoon_question_delete"),

    # CARTOON STORY PUBLISHING
    path("play-learn/cartoon-stories/<int:story_id>/publish/", story_views.cartoon_story_publish_toggle, name="cartoon_story_publish_toggle"),

    # =========================================================
    # PRICING
    # =========================================================

    path("pricing/", pricing_views.pricing_overview, name="pricing_overview"),

    # =========================================================
    # ASSESSMENTS
    # =========================================================

    path("assessments/attempts/", assessment_views.assessment_attempts, name="assessment_attempts"),
    path("assessments/attempts/<int:attempt_id>/", assessment_views.attempt_detail, name="attempt_detail"),
    path("assessments/pending/", assessment_views.pending_reviews, name="pending_reviews"),
    path("assessments/review/<int:attempt_id>/", assessment_views.review_attempt, name="review_attempt"),

    # =========================================================
    # RESOURCE GENERATOR
    # =========================================================

    path("resources/generator/", resource_generator_views.resource_generator, name="resource_generator"),

    # =========================================================
    # AI STUDIO
    # =========================================================

    path("ai/", ai_views.ai_index, name="ai_index"),

    # AI SELECTION PAGES
    path("ai/select/lesson-week/", ai_views.ai_lesson_week_picker, name="ai_lesson_week_picker"),
    path("ai/select/exam/", ai_views.ai_exam_picker, name="ai_exam_picker"),
    path("ai/select/exam-resource/", ai_views.ai_exam_resource_picker, name="ai_exam_resource_picker"),
    path("ai/select/tech-course/", ai_views.ai_tech_course_picker, name="ai_tech_course_picker"),
    path("ai/select/tech-module/", ai_views.ai_tech_module_picker, name="ai_tech_module_picker"),

    # AI EXAM GENERATORS
    path("ai/exam-questions/<int:resource_id>/", ai_views.ai_exam_question_generator, name="ai_exam_question_generator"),
    path("ai/exam-resource/<int:exam_id>/", ai_views.ai_exam_resource_generator, name="ai_exam_resource_generator"),

    # AI TECH GENERATORS
    path("ai/tech-course/", ai_views.ai_tech_course_generator, name="ai_tech_course_generator"),
    path("ai/tech-module/<int:course_id>/", ai_views.ai_tech_module_generator, name="ai_tech_module_generator"),
    path("ai/tech-lesson/<int:module_id>/", ai_views.ai_tech_lesson_generator, name="ai_tech_lesson_generator"),

    # AI LESSON / QUIZ GENERATORS
    path("ai/lesson-generator/", ai_views.ai_lesson_generator, name="ai_lesson_generator"),
    path("ai/quiz-generator/<int:lesson_id>/", ai_views.ai_quiz_generator, name="ai_quiz_generator"),
    path("ai/quiz-generator/", ai_views.ai_quiz_picker, name="ai_quiz_generator_from_lesson"),

    # AI STORY GENERATOR
    path("ai/stories/", story_views.ai_story_generator, name="ai_story_generator"),

    # =========================================================
    # COMMUNITY MANAGEMENT
    # =========================================================

    path("community/", community_views.community, name="community"),
    path(
        "community/groups/<int:group_id>/",
        community_views.community_group_detail,
        name="community_group_detail",
    ),
    path(
        "community/groups/<int:group_id>/<str:action>/",
        community_views.community_group_action,
        name="community_group_action",
    ),
    path(
        "community/groups/<int:group_id>/members/<int:membership_id>/<str:action>/",
        community_views.community_membership_action,
        name="community_membership_action",
    ),
    path(
        "community/groups/<int:group_id>/caretakers/<int:membership_id>/<str:action>/",
        community_views.community_caretaker_action,
        name="community_caretaker_action",
    ),
]
