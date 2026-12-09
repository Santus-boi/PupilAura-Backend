from django.db import migrations, transaction


LESSON_INTRODUCTION = (
    "Cells are the basic structural and functional units of living organisms. "
    "This lesson covers cell theory, major cell structures, prokaryotic and "
    "eukaryotic cells, specialised cells, microscopy and magnification."
)

LESSON_CONTENT = """
CELL STRUCTURE AND ORGANISATION

1. The cell
A cell is the smallest structural and functional unit of life. Unicellular
organisms, such as Amoeba and many bacteria, consist of one cell. Multicellular
organisms, such as humans and flowering plants, consist of many cells that may
become specialised.

2. Cell theory
- All known living organisms are composed of one or more cells.
- The cell is the basic structural and functional unit of life.
- New cells arise from pre-existing cells through cell division.
Cells contain hereditary information (DNA), which is passed to daughter cells
during cell division.

3. Major structures in a typical eukaryotic cell
Cell surface membrane: a selectively permeable boundary that regulates the
movement of substances into and out of the cell.

Cytoplasm: the region in which many metabolic reactions occur; it contains
the cell organelles.

Nucleus: contains most of the cell's DNA and helps regulate cell activities.
It is surrounded by a nuclear envelope containing pores.

Mitochondrion: a major site of aerobic respiration and ATP production in
eukaryotic cells. Cells with high energy demands often contain many
mitochondria.

Ribosomes: sites of protein synthesis. They may be free in the cytoplasm or
attached to rough endoplasmic reticulum.

Rough endoplasmic reticulum: a membrane network bearing ribosomes; it helps
synthesise and transport proteins, especially proteins for secretion or
membranes.

Smooth endoplasmic reticulum: lacks attached ribosomes and is involved in
lipid synthesis and other functions, including detoxification in some cells.

Golgi apparatus: modifies, sorts and packages proteins and lipids into
vesicles for transport or secretion.

Lysosomes: membrane-bound sacs containing digestive enzymes. They break down
worn-out cell components and some materials taken into the cell.

Vacuoles: membrane-bound compartments used for storage. Mature plant cells
typically have a large central vacuole containing cell sap; it helps maintain
turgor pressure.

Cell wall: a rigid layer outside the cell surface membrane. Plant cell walls
are mainly made of cellulose and provide support and protection. Animal cells
do not have a cell wall.

Chloroplast: an organelle in photosynthetic plant cells and algae. It contains
chlorophyll and is the site of photosynthesis. Internal membranes form
thylakoids, which are arranged in stacks called grana.

4. Plant and animal cells
Both typical plant and animal cells are eukaryotic. They possess a nucleus,
cytoplasm, cell surface membrane, mitochondria, ribosomes, endoplasmic
reticulum and Golgi apparatus.

Typical plant cells additionally have a cellulose cell wall, chloroplasts
when photosynthetic, and a large permanent central vacuole. Animal cells lack
a cellulose cell wall and chloroplasts. Their vacuoles, when present, are
usually smaller and less permanent.

Not every plant cell contains chloroplasts. Most root cells, for example, are
not exposed to light and generally do not photosynthesise.

5. Prokaryotic and eukaryotic cells
Prokaryotic cells, such as bacteria, do not have a membrane-bound nucleus.
Their DNA is located in a nucleoid region; many also contain small circular
DNA molecules called plasmids. They lack membrane-bound organelles such as
mitochondria and chloroplasts. They possess ribosomes, cytoplasm and a cell
surface membrane. Most have a cell wall; bacterial cell walls contain
peptidoglycan, not cellulose.

Eukaryotic cells have a membrane-bound nucleus and membrane-bound organelles.
Plants, animals, fungi and protists are eukaryotes.

6. Specialised cells
A specialised cell has structures adapted to perform a particular function.
- Red blood cell: its biconcave shape provides a large surface-area-to-volume
  ratio for gas exchange; it contains haemoglobin and, when mature in humans,
  lacks a nucleus.
- Sperm cell: has a flagellum for movement, many mitochondria in its midpiece
  to supply energy, and an acrosome containing enzymes that assist penetration
  of the egg coverings.
- Root hair cell: has a long projection that increases surface area for
  absorption of water and mineral ions.
- Palisade mesophyll cell: contains many chloroplasts and is adapted for
  photosynthesis.
- Neurone: has a long axon and branched extensions that help transmit nerve
  impulses and communicate with other cells.

7. Levels of organisation
In multicellular organisms, cells with similar functions may form tissues.
Different tissues combine to form organs; organs work together in organ
systems; organ systems make up an organism.
Example: muscle cells form muscle tissue; muscle tissue contributes to an
organ such as the heart; the heart functions in the circulatory system.

8. Microscopy and magnification
Magnification = image size / actual size.
The units must be the same before division. If an image is 40 mm long and the
actual specimen is 0.2 mm long, magnification = 40 / 0.2 = 200 times (×200).
1 mm = 1,000 µm. Convert mm to µm by multiplying by 1,000; convert µm to mm
by dividing by 1,000.

A light microscope uses visible light and glass lenses. Begin with the
low-power objective lens, secure the slide, use coarse focus at low power,
and use fine focus to sharpen the image. At high power, use fine focus
carefully. The specimen should be thin enough for light to pass through.

9. Revision summary
- Cells are the basic units of life.
- The cell surface membrane regulates exchange with the environment.
- The nucleus contains most cellular DNA; ribosomes synthesise proteins.
- Mitochondria are important in aerobic respiration and ATP production.
- Plant cells typically have a cellulose wall and a large central vacuole;
  photosynthetic plant cells have chloroplasts.
- Prokaryotes lack a membrane-bound nucleus; eukaryotes possess one.
- Specialised cell structures are related to their functions.
- Magnification is image size divided by actual size, using matching units.
"""

LEARNING_OBJECTIVES = """
By the end of this lesson, learners should be able to:
1. Define a cell and state the main principles of cell theory.
2. Identify the functions of major cell structures and organelles.
3. Compare typical plant and animal cells.
4. Distinguish prokaryotic cells from eukaryotic cells.
5. Explain how selected specialised cells are adapted to their functions.
6. Arrange the levels of organisation in a multicellular organism.
7. Calculate magnification and convert between mm and µm.
8. Describe safe basic procedures for observing cells with a light microscope.
"""

PRACTICAL_CONTENT = """
PRACTICAL: OBSERVATION OF ONION EPIDERMAL CELLS

Aim:
Prepare and observe a temporary mount of onion epidermis using a light
microscope and identify visible cell structures.

Materials:
Fresh onion scale leaf, clean glass slide, coverslip, forceps, mounted
needle, dropper, water, dilute iodine solution, tissue paper and a light
microscope.

Method:
1. Peel a very thin transparent layer from the inner surface of an onion
   scale leaf using forceps.
2. Place the epidermal peel flat in a drop of water on a clean slide.
3. Add one small drop of dilute iodine solution as a stain.
4. Lower a coverslip gently with a mounted needle to reduce trapped air bubbles.
5. Place the slide on the microscope stage and secure it.
6. Start with the low-power objective. Adjust the light and focus carefully.
7. Centre the specimen before moving to higher power. Use fine focus at high
   power.
8. Draw a large, clear biological drawing and label only structures that can
   actually be seen.

Expected observations:
Onion epidermal cells commonly appear as regular, brick-like cells arranged
closely together. The cell wall is usually clear. The stained nucleus may be
visible. Cytoplasm may be seen near the cell edge. A large vacuole occupies
much of the interior. Onion bulb epidermal cells normally do not show
chloroplasts because the bulb grows underground and is not a photosynthetic
leaf.

Precautions:
- Use a thin, flat peel.
- Avoid trapping air bubbles under the coverslip.
- Begin with low power and focus gently.
- Handle glass slides and coverslips carefully.
- Do not use the coarse adjustment knob at high power.
- Do not claim to see an organelle unless it is resolved by the microscope.

Follow-up:
1. State two structures visible in the onion epidermal cell.
2. Explain why iodine is used.
3. Give one reason onion bulb epidermal cells usually lack chloroplasts.
4. State one difference between onion epidermal cells and typical cheek cells.
"""

QUESTIONS = [
    ("Which statement best defines a cell?",
     ["The smallest unit capable of carrying out the processes of life",
      "A group of organs performing one function",
      "A non-living substance found in all organisms",
      "A structure found only in animals"], 0,
     "A cell is the smallest structural and functional unit capable of carrying out life processes.", "easy"),
    ("Which statement is part of the cell theory?",
     ["All cells contain chloroplasts",
      "All cells arise from pre-existing cells",
      "All organisms are made of tissues",
      "Only animals are made of cells"], 1,
     "Cell theory states that living organisms are made of cells, the cell is the basic unit of life, and new cells arise from pre-existing cells.", "easy"),
    ("Which organelle is a major site of aerobic respiration in a typical eukaryotic cell?",
     ["Ribosome", "Golgi apparatus", "Mitochondrion", "Lysosome"], 2,
     "Mitochondria are major sites of aerobic respiration and ATP production in eukaryotic cells.", "easy"),
    ("The main function of ribosomes is to",
     ["synthesise proteins", "store cell sap", "carry out photosynthesis", "control the entry of water"], 0,
     "Ribosomes are the sites of protein synthesis. They may occur freely in the cytoplasm or attach to rough endoplasmic reticulum.", "easy"),
    ("Which structure is present in a typical plant cell but absent from an animal cell?",
     ["Cell surface membrane", "Cytoplasm", "Mitochondrion", "Cellulose cell wall"], 3,
     "Typical plant cells have a cellulose cell wall outside the cell surface membrane. Animal cells do not.", "easy"),
    ("The organelle that contains chlorophyll and is the main site of photosynthesis is the",
     ["chloroplast", "nucleus", "mitochondrion", "Golgi apparatus"], 0,
     "Chloroplasts contain chlorophyll and carry out photosynthesis in photosynthetic eukaryotic cells.", "easy"),
    ("A bacterial cell is described as prokaryotic because it",
     ["has no cytoplasm", "has no membrane-bound nucleus", "has no genetic material", "cannot contain ribosomes"], 1,
     "Prokaryotic cells lack a membrane-bound nucleus. Their DNA is in a nucleoid region; they do contain cytoplasm and ribosomes.", "medium"),
    ("Which structure modifies, sorts and packages many proteins for transport?",
     ["Golgi apparatus", "Cell wall", "Nucleoid", "Central vacuole"], 0,
     "The Golgi apparatus modifies, sorts and packages proteins and lipids into vesicles for delivery or secretion.", "medium"),
    ("The biconcave shape of a mature human red blood cell is advantageous mainly because it",
     ["increases surface area for gas exchange", "allows photosynthesis", "enables antibody production", "prevents oxygen binding"], 0,
     "The biconcave shape provides a relatively large surface-area-to-volume ratio and a short diffusion distance.", "medium"),
    ("Which adaptation is most directly associated with a root hair cell's role?",
     ["A long projection that increases absorptive surface area", "Many chloroplasts", "A flagellum for swimming", "A thick layer of haemoglobin"], 0,
     "The long root-hair projection increases the surface area available for absorbing water and mineral ions.", "easy"),
    ("Which sequence correctly shows increasing levels of organisation?",
     ["Organ, cell, tissue, organism, system", "Cell, tissue, organ, organ system, organism", "Tissue, cell, system, organ, organism", "Cell, organ, tissue, organism, system"], 1,
     "Similar cells form tissues; tissues form organs; organs work together in organ systems; organ systems make up an organism.", "medium"),
    ("An image of a cell is 30 mm long. The actual cell is 0.15 mm long. What is the magnification?",
     ["20 times", "45 times", "200 times", "450 times"], 2,
     "Magnification = image size ÷ actual size = 30 mm ÷ 0.15 mm = 200, or ×200.", "medium"),
    ("A specimen measures 50 µm. What is this length in millimetres?",
     ["0.005 mm", "0.05 mm", "0.5 mm", "5 mm"], 1,
     "Since 1 mm = 1,000 µm, 50 µm ÷ 1,000 = 0.05 mm.", "medium"),
    ("Which material is characteristic of most bacterial cell walls?",
     ["Peptidoglycan", "Cellulose", "Chlorophyll", "Starch"], 0,
     "Most bacterial cell walls contain peptidoglycan, whereas plant cell walls are mainly composed of cellulose.", "hard"),
    ("Why should a student begin observing an unfamiliar slide with the low-power objective lens?",
     ["It gives a wider field of view and makes locating the specimen easier",
      "It always gives the greatest magnification",
      "It removes the need to focus",
      "It stains the specimen automatically"], 0,
     "Low power provides a wider field of view, making it easier to locate and centre the specimen before using higher magnification.", "medium"),
]


def seed_cell_pilot(apps, schema_editor):
    Exam = apps.get_model("exam_prep", "Exam")
    ExamYear = apps.get_model("exam_prep", "ExamYear")
    ExamSubject = apps.get_model("exam_prep", "ExamSubject")
    ExamYearSubject = apps.get_model("exam_prep", "ExamYearSubject")
    ExamSyllabus = apps.get_model("exam_prep", "ExamSyllabus")
    SyllabusTopic = apps.get_model("exam_prep", "SyllabusTopic")
    TopicLesson = apps.get_model("exam_prep", "TopicLesson")
    ExamResource = apps.get_model("exam_prep", "ExamResource")
    ExamQuestion = apps.get_model("exam_prep", "ExamQuestion")
    ExamChoice = apps.get_model("exam_prep", "ExamChoice")
    ExamTestSettings = apps.get_model("exam_prep", "ExamTestSettings")
    db = schema_editor.connection.alias

    with transaction.atomic(using=db):
        exam = Exam.objects.using(db).get(slug="jamb-utme")
        year = ExamYear.objects.using(db).get(exam=exam, year=2026)
        subject = ExamSubject.objects.using(db).get(exam=exam, name="Biology")
        year_subject = ExamYearSubject.objects.using(db).get(year=year, subject=subject)
        syllabus = ExamSyllabus.objects.using(db).get(year_subject=year_subject)
        topic = SyllabusTopic.objects.using(db).get(
            syllabus=syllabus, title="Cell Structure and Organization"
        )

        lesson, _ = TopicLesson.objects.using(db).get_or_create(
            topic=topic, title="Cell Structure and Organisation",
            defaults={"order": 1},
        )
        lesson.introduction = LESSON_INTRODUCTION
        lesson.content = LESSON_CONTENT.strip()
        lesson.structured_content = {
            "objectives": LEARNING_OBJECTIVES.strip(),
            "sections": [
                {"heading": "Practical: Onion epidermal cells", "body": PRACTICAL_CONTENT.strip()},
                {"heading": "Revision focus", "body": "Practise organelle functions, cell comparisons, cell specialisation and magnification calculations."},
            ],
        }
        lesson.duration_minutes = 45
        lesson.order = 1
        lesson.published = True
        lesson.save()

        topic.description = (
            "Cell theory, cell structures and organelles, prokaryotic and "
            "eukaryotic organisation, specialised cells, microscopy and magnification."
        )
        topic.learning_objectives = LEARNING_OBJECTIVES.strip()
        topic.published = True
        topic.save()

        practical, _ = ExamResource.objects.using(db).get_or_create(
            exam=exam, subject=subject, year=year,
            title="Biology Practical: Onion Epidermal Cell Observation",
            defaults={"year_subject": year_subject, "topic": topic,
                      "resource_type": "practical", "published": False},
        )
        practical.year_subject = year_subject
        practical.topic = topic
        practical.resource_type = "practical"
        practical.description = "A guided light-microscope activity for observing onion epidermal cells."
        practical.content = PRACTICAL_CONTENT.strip()
        practical.published = True
        practical.save()

        mock, _ = ExamResource.objects.using(db).get_or_create(
            exam=exam, subject=subject, year=year,
            title="Biology Topic CBT 01: Cell Structure and Organisation",
            defaults={"year_subject": year_subject, "topic": topic,
                      "resource_type": "mock_exam", "published": False},
        )
        mock.year_subject = year_subject
        mock.topic = topic
        mock.resource_type = "mock_exam"
        mock.description = (
            "An original 15-question topic-level CBT on cell structure and "
            "organisation. This is a topic test, not a full UTME Biology mock."
        )
        mock.published = False
        mock.save()

        for number, (prompt, options, answer_index, explanation, difficulty) in enumerate(QUESTIONS, start=1):
            question, _ = ExamQuestion.objects.using(db).get_or_create(
                resource=mock, question_number=number,
                defaults={"topic": topic, "question_type": "mcq",
                          "difficulty": difficulty, "question_text": prompt,
                          "explanation": explanation,
                          "correct_answer": options[answer_index],
                          "solution": explanation, "marks": 1,
                          "published": False, "order": number},
            )
            question.topic = topic
            question.question_type = "mcq"
            question.difficulty = difficulty
            question.question_text = prompt
            question.explanation = explanation
            question.correct_answer = options[answer_index]
            question.solution = explanation
            question.marks = 1
            question.published = False
            question.order = number
            question.save()

            for choice_order, choice_text in enumerate(options, start=1):
                choice, _ = ExamChoice.objects.using(db).get_or_create(
                    question=question, order=choice_order,
                    defaults={"text": choice_text,
                              "is_correct": choice_order - 1 == answer_index},
                )
                choice.text = choice_text
                choice.is_correct = choice_order - 1 == answer_index
                choice.save()

            saved_choices = ExamChoice.objects.using(db).filter(question=question)
            if saved_choices.count() != 4 or saved_choices.filter(is_correct=True).count() != 1:
                raise RuntimeError(f"Question {number} failed answer-choice validation.")
            question.published = True
            question.save(update_fields=["published"])

        settings, _ = ExamTestSettings.objects.using(db).get_or_create(
            resource=mock,
            defaults={"duration_minutes": 15, "question_limit": len(QUESTIONS),
                      "pass_mark": 50, "randomize_questions": True,
                      "randomize_choices": True, "allow_review": True,
                      "negative_marking": False, "show_answers_after_submit": True},
        )
        settings.duration_minutes = 15
        settings.question_limit = len(QUESTIONS)
        settings.pass_mark = 50
        settings.randomize_questions = True
        settings.randomize_choices = True
        settings.allow_review = True
        settings.negative_marking = False
        settings.show_answers_after_submit = True
        settings.save()

        published_count = ExamQuestion.objects.using(db).filter(
            resource=mock, published=True, question_type="mcq"
        ).count()
        if published_count != len(QUESTIONS):
            raise RuntimeError("Topic CBT failed publication validation.")

        mock.published = True
        mock.save(update_fields=["published"])

        syllabus.published = True
        syllabus.description = (
            "JAMB UTME Biology syllabus catalogue. Cell Structure and "
            "Organisation is the first published learning unit. Other topics "
            "remain unpublished until their content has been completed and checked."
        )
        syllabus.save(update_fields=["published", "description"])


class Migration(migrations.Migration):
    dependencies = [
        ("exam_prep", "0006_seed_nigerian_examinations"),
    ]

    operations = [
        migrations.RunPython(seed_cell_pilot, migrations.RunPython.noop),
    ]
