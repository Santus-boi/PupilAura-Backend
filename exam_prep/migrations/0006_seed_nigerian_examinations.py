from django.db import migrations


EXAMS = [
    {
        "name": "JAMB UTME",
        "slug": "jamb-utme",
        "subjects": [
            "Use of English", "Mathematics", "Biology", "Chemistry",
            "Physics", "Economics", "Government", "Literature in English",
            "Commerce", "Financial Accounting", "Geography",
            "Agricultural Science", "Christian Religious Studies",
            "Islamic Studies", "History", "Computer Studies",
        ],
    },
    {
        "name": "WAEC WASSCE",
        "slug": "waec-wassce",
        "subjects": [
            "English Language", "Mathematics", "Biology", "Chemistry",
            "Physics", "Agricultural Science", "Economics", "Government",
            "Literature in English", "Commerce", "Financial Accounting",
            "Geography", "Civic Education", "Christian Religious Studies",
            "Islamic Studies", "Further Mathematics", "Computer Studies",
            "Technical Drawing",
        ],
    },
    {
        "name": "NECO SSCE",
        "slug": "neco-ssce",
        "subjects": [
            "English Language", "Mathematics", "Biology", "Chemistry",
            "Physics", "Agricultural Science", "Economics", "Government",
            "Literature in English", "Commerce", "Financial Accounting",
            "Geography", "Civic Education", "Christian Religious Studies",
            "Islamic Studies", "Further Mathematics", "Computer Studies",
        ],
    },
    {
        "name": "WAEC GCE",
        "slug": "waec-gce",
        "subjects": [
            "English Language", "Mathematics", "Biology", "Chemistry",
            "Physics", "Economics", "Government", "Literature in English",
            "Commerce", "Financial Accounting", "Geography",
            "Agricultural Science", "Civic Education",
        ],
    },
    {
        "name": "NECO GCE",
        "slug": "neco-gce",
        "subjects": [
            "English Language", "Mathematics", "Biology", "Chemistry",
            "Physics", "Economics", "Government", "Literature in English",
            "Commerce", "Financial Accounting", "Geography",
            "Agricultural Science", "Civic Education",
        ],
    },
    {
        "name": "NABTEB",
        "slug": "nabteb",
        "subjects": [
            "English Language", "Mathematics", "Biology", "Chemistry",
            "Physics", "Economics", "Commerce", "Financial Accounting",
            "Technical Drawing", "Electrical Installation", "Electronics",
            "Auto Mechanics", "Building Construction",
            "Carpentry and Joinery", "Plumbing", "Welding and Fabrication",
        ],
    },
    {
        "name": "BECE",
        "slug": "bece",
        "subjects": [
            "English Studies", "Mathematics", "Basic Science",
            "Basic Technology", "Social Studies", "Civic Education",
            "Business Studies", "Cultural and Creative Arts",
            "Computer Studies", "French", "Agricultural Science",
            "Physical and Health Education", "Christian Religious Studies",
            "Islamic Studies",
        ],
    },
    {
        "name": "NCEE",
        "slug": "ncee",
        "subjects": [
            "English Language", "Mathematics", "Quantitative Reasoning",
            "Verbal Reasoning", "General Paper",
        ],
    },
    {
        "name": "IJMB",
        "slug": "ijmb",
        "subjects": [
            "English Language", "Mathematics", "Biology", "Chemistry",
            "Physics", "Economics", "Government", "Literature in English",
            "Accounting", "Geography", "Christian Religious Studies",
            "History",
        ],
    },
    {
        "name": "JUPEB",
        "slug": "jupeb",
        "subjects": [
            "English Language", "Mathematics", "Biology", "Chemistry",
            "Physics", "Economics", "Government", "Literature in English",
            "Accounting", "Geography", "Christian Religious Studies",
            "History",
        ],
    },
]


TOPICS = {
    "mathematics": [
        "Number and Numeration",
        "Fractions, Decimals and Percentages",
        "Indices and Logarithms",
        "Algebraic Expressions",
        "Equations and Inequalities",
        "Sets",
        "Geometry and Mensuration",
        "Trigonometry",
        "Statistics",
        "Probability",
    ],
    "english": [
        "Reading Comprehension",
        "Summary Writing",
        "Grammar and Sentence Structure",
        "Vocabulary and Lexis",
        "Oral English and Phonetics",
        "Essay Writing",
        "Registers and Figures of Speech",
    ],
    "biology": [
        "Cell Structure and Organization",
        "Nutrition",
        "Transport Systems",
        "Respiration",
        "Excretion",
        "Reproduction",
        "Genetics and Heredity",
        "Ecology",
        "Evolution",
    ],
    "chemistry": [
        "Particulate Nature of Matter",
        "Atomic Structure",
        "The Periodic Table",
        "Chemical Bonding",
        "Chemical Reactions and Equations",
        "Acids, Bases and Salts",
        "Stoichiometry",
        "Organic Chemistry",
        "Electrochemistry",
    ],
    "physics": [
        "Measurement",
        "Motion",
        "Forces",
        "Work, Energy and Power",
        "Heat",
        "Waves and Sound",
        "Light",
        "Electricity",
        "Magnetism",
        "Modern Physics",
    ],
    "economics": [
        "Basic Economic Concepts",
        "Demand and Supply",
        "Production",
        "Market Structures",
        "National Income",
        "Money and Banking",
        "Inflation and Unemployment",
        "Public Finance",
        "International Trade",
        "Economic Development",
    ],
    "government": [
        "Concepts of Government",
        "Political Authority and Legitimacy",
        "Constitutions",
        "Organs of Government",
        "Political Parties and Pressure Groups",
        "Electoral Systems",
        "Public Administration",
        "Nigerian Political Development",
        "International Relations",
    ],
    "literature": [
        "Literary Genres",
        "Elements of Prose",
        "Elements of Drama",
        "Poetry",
        "Figures of Speech",
        "Themes and Characterization",
        "Literary Appreciation",
    ],
    "agricultural": [
        "Soil Science",
        "Crop Production",
        "Animal Production",
        "Farm Tools and Mechanization",
        "Pests and Diseases",
        "Farm Management",
        "Agricultural Economics",
    ],
    "computer": [
        "Computer Fundamentals",
        "Computer Hardware and Software",
        "Data Representation",
        "Operating Systems",
        "Word Processing",
        "Spreadsheets",
        "Databases",
        "Computer Networks and the Internet",
        "Programming Fundamentals",
        "Cyber Safety",
    ],
    "civic": [
        "Citizenship",
        "Rights and Responsibilities",
        "Rule of Law",
        "Democracy",
        "National Values",
        "Human Rights",
        "Public Service",
        "Peace and Conflict Resolution",
    ],
    "geography": [
        "Map Reading",
        "Structure of the Earth",
        "Weather and Climate",
        "Rocks and Landforms",
        "Population",
        "Settlement",
        "Agriculture",
        "Natural Resources",
        "Environmental Management",
    ],
    "commerce": [
        "Introduction to Commerce",
        "Trade",
        "Aids to Trade",
        "Business Units",
        "Warehousing",
        "Transportation",
        "Insurance",
        "Banking",
        "Advertising",
        "Consumer Protection",
    ],
    "accounting": [
        "Accounting Concepts",
        "Source Documents",
        "Books of Original Entry",
        "Ledger Accounts",
        "Trial Balance",
        "Final Accounts",
        "Bank Reconciliation",
        "Depreciation",
    ],
    "technical": [
        "Drawing Instruments",
        "Geometrical Constructions",
        "Orthographic Projection",
        "Isometric Drawing",
        "Sections",
        "Dimensioning",
        "Working Drawings",
    ],
    "religious": [
        "Sacred Texts",
        "Religious Beliefs",
        "Moral Teachings",
        "Worship",
        "Religious Leadership",
        "Religion and Society",
    ],
}


def get_topic_key(subject_name):
    name = subject_name.lower()

    if "mathematics" in name:
        return "mathematics"
    if "english" in name:
        return "english"
    if "biology" in name:
        return "biology"
    if "chemistry" in name:
        return "chemistry"
    if "physics" in name:
        return "physics"
    if "economics" in name:
        return "economics"
    if "government" in name:
        return "government"
    if "literature" in name:
        return "literature"
    if "agricultural" in name:
        return "agricultural"
    if "computer" in name:
        return "computer"
    if "civic" in name:
        return "civic"
    if "geography" in name:
        return "geography"
    if "commerce" in name:
        return "commerce"
    if "accounting" in name:
        return "accounting"
    if "technical drawing" in name:
        return "technical"
    if "religious" in name or name in ("crs", "irs"):
        return "religious"

    return None


def seed_examinations(apps, schema_editor):
    Exam = apps.get_model("exam_prep", "Exam")
    ExamSubject = apps.get_model("exam_prep", "ExamSubject")
    ExamYear = apps.get_model("exam_prep", "ExamYear")
    ExamYearSubject = apps.get_model("exam_prep", "ExamYearSubject")
    ExamSyllabus = apps.get_model("exam_prep", "ExamSyllabus")
    SyllabusTopic = apps.get_model("exam_prep", "SyllabusTopic")
    TopicLesson = apps.get_model("exam_prep", "TopicLesson")

    db = schema_editor.connection.alias

    for exam_order, exam_data in enumerate(EXAMS, start=1):
        exam, _ = Exam.objects.using(db).get_or_create(
            slug=exam_data["slug"],
            defaults={
                "name": exam_data["name"],
                "description": (
                    f"{exam_data['name']} examination preparation catalogue."
                ),
                "published": True,
                "order": exam_order,
            },
        )

        subjects = []

        for subject_order, subject_name in enumerate(
            exam_data["subjects"], start=1
        ):
            subject, _ = ExamSubject.objects.using(db).get_or_create(
                exam=exam,
                name=subject_name,
                defaults={
                    "code": (
                        f"{exam_data['slug'][:8].upper()}-"
                        f"{subject_order:02d}"
                    ),
                    "published": True,
                    "order": subject_order,
                },
            )
            subjects.append((subject, subject_order))

        # Year records are catalogue placeholders, not proof that
        # official past papers are available for every year.
        for year_number in range(2015, 2027):
            year_obj, _ = ExamYear.objects.using(db).get_or_create(
                exam=exam,
                year=year_number,
                defaults={
                    "published": True,
                    "order": year_number,
                    "is_archived": year_number < 2026,
                },
            )

            for subject, subject_order in subjects:
                year_subject, _ = ExamYearSubject.objects.using(db).get_or_create(
                    year=year_obj,
                    subject=subject,
                    defaults={
                        "published": True,
                        "order": subject_order,
                        "is_compulsory": False,
                    },
                )

                # Create draft syllabus content only for the latest
                # catalogue year. Earlier years remain available as
                # year/subject records without duplicated draft content.
                if year_number != 2026:
                    continue

                syllabus, _ = ExamSyllabus.objects.using(db).get_or_create(
                    year_subject=year_subject,
                    defaults={
                        "title": (
                            f"{exam.name} 2026 {subject.name} "
                            "Syllabus Draft"
                        ),
                        "description": (
                            "Starter syllabus outline. Review and verify "
                            "against the current official examination syllabus."
                        ),
                        "version": "draft-1",
                        "published": False,
                    },
                )

                topic_key = get_topic_key(subject.name)
                topic_titles = TOPICS.get(topic_key, [])

                for topic_order, topic_title in enumerate(
                    topic_titles, start=1
                ):
                    topic, _ = SyllabusTopic.objects.using(db).get_or_create(
                        syllabus=syllabus,
                        title=topic_title,
                        defaults={
                            "description": (
                                "Draft topic outline requiring academic review."
                            ),
                            "learning_objectives": (
                                "Learning objectives must be reviewed and "
                                "completed by the academic team."
                            ),
                            "order": topic_order,
                            "published": False,
                        },
                    )

                    TopicLesson.objects.using(db).get_or_create(
                        topic=topic,
                        title=f"Introduction to {topic_title}",
                        defaults={
                            "introduction": (
                                f"This is a draft introduction to "
                                f"{topic_title}."
                            ),
                            "content": (
                                f"Draft lesson for {topic_title}. "
                                "Add verified definitions, explanations, "
                                "worked examples, diagrams and practice "
                                "activities before publishing."
                            ),
                            "structured_content": {
                                "sections": [
                                    {
                                        "heading": "Learning objectives",
                                        "body": (
                                            "Add reviewed learning objectives."
                                        ),
                                    },
                                    {
                                        "heading": "Lesson explanation",
                                        "body": (
                                            "Add the complete verified lesson."
                                        ),
                                    },
                                    {
                                        "heading": "Practice",
                                        "body": (
                                            "Add relevant practice questions."
                                        ),
                                    },
                                ]
                            },
                            "duration_minutes": 30,
                            "order": 1,
                            "published": False,
                        },
                    )


class Migration(migrations.Migration):

    dependencies = [
        (
            "exam_prep",
            "0005_examquestion_difficulty_examyear_is_archived_and_more",
        ),
    ]

    operations = [
        migrations.RunPython(
            seed_examinations,
            migrations.RunPython.noop,
        ),
    ]