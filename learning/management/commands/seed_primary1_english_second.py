
from django.core.management.base import BaseCommand
from learning.models import (
    EducationLevel,
    SchoolClass,
    Subject,
    Term,
    Week,
    Lesson,
)

CURRICULUM = [
    {
        "week": 1,
        "title": "Revision and Introduction to Second Term",
        "overview": "Revision of first-term English skills and introduction to new learning activities.",
        "lesson": "Revision of First-Term Work",
        "content": """
English language helps us to speak, listen, read and write.
We use letters to form words and words to form sentences.
A sentence expresses a complete thought.
""",
        "examples": "Letters: A, B, C. Words: cat, book, school. Sentence: This is my book.",
        "activity": "Ask pupils to identify letters, read familiar words and say simple sentences.",
        "practical": "Each pupil should say three words and one simple sentence.",
    },
    {
        "week": 2,
        "title": "The Alphabet and Letter Recognition",
        "overview": "Recognition, naming and correct arrangement of capital and small letters.",
        "lesson": "Recognising Alphabet Letters",
        "content": """
The English alphabet has 26 letters.
Letters have capital and small forms.
We use letters to write words.
""",
        "examples": "A a, B b, C c, D d, E e.",
        "activity": "Pupils arrange alphabet cards in the correct order.",
        "practical": "Write five capital letters and their small-letter forms.",
    },
    {
        "week": 3,
        "title": "Vowels and Consonants",
        "overview": "Identification and use of vowels and consonants in simple words.",
        "lesson": "Using Vowels and Consonants",
        "content": """
The five main vowels are a, e, i, o and u.
Other alphabet letters are called consonants.
Most English words contain vowels.
""",
        "examples": "Vowels: a, e, i, o, u. Consonants: b, c, d, f, g.",
        "activity": "Pupils identify vowels in words written on the board.",
        "practical": "Underline the vowels in: cat, pen, sit, dog and cup.",
    },
    {
        "week": 4,
        "title": "Beginning and Ending Sounds",
        "overview": "Listening to and identifying the first and last sounds in familiar words.",
        "lesson": "Sounds at the Beginning and End of Words",
        "content": """
Words are made up of speech sounds.
The first sound is heard at the beginning of a word.
The last sound is heard at the end of a word.
""",
        "examples": "Sun begins with /s/. Ball ends with /l/. Cat begins with /k/.",
        "activity": "Teacher says words and pupils identify their first and last sounds.",
        "practical": "Say the first sound in fish, bag and mango.",
    },
    {
        "week": 5,
        "title": "Word Building",
        "overview": "Forming and reading simple words using familiar letters and sounds.",
        "lesson": "Making Simple Words",
        "content": """
Letters can be joined to form words.
A consonant and a vowel can help us build simple words.
We can read words by saying their sounds.
""",
        "examples": "c-a-t = cat; b-a-g = bag; p-e-n = pen.",
        "activity": "Pupils use letter cards to form simple three-letter words.",
        "practical": "Build and write five simple words.",
    },
    {
        "week": 6,
        "title": "Naming Words",
        "overview": "Recognising names of people, animals, places and things.",
        "lesson": "Naming Words in Our Environment",
        "content": """
A naming word names a person, animal, place or thing.
Naming words help us identify what we are talking about.
""",
        "examples": "Person: teacher. Animal: goat. Place: school. Thing: chair.",
        "activity": "Pupils name people, animals and objects they can see.",
        "practical": "Write five naming words found in the classroom.",
    },
    {
        "week": 7,
        "title": "Action Words",
        "overview": "Identifying words that describe actions.",
        "lesson": "Learning Action Words",
        "content": """
An action word tells us what someone or something does.
Action words describe activities.
We use action words when speaking and writing.
""",
        "examples": "Run, jump, eat, read, write, sing and dance.",
        "activity": "Pupils act out different actions while classmates name them.",
        "practical": "Make five sentences using action words.",
    },
    {
        "week": 8,
        "title": "Describing Words",
        "overview": "Using simple words to describe people, animals and objects.",
        "lesson": "Words That Describe Things",
        "content": """
Describing words tell us more about people, animals and things.
They can describe colour, size, shape and appearance.
""",
        "examples": "A big bag. A red ball. A tall boy. A small cup.",
        "activity": "Pupils describe objects shown by the teacher.",
        "practical": "Describe three objects using simple words.",
    },
    {
        "week": 9,
        "title": "Pronouns",
        "overview": "Introduction to simple pronouns used in everyday speech.",
        "lesson": "Using Simple Pronouns",
        "content": """
A pronoun is a word used instead of a naming word.
Examples include I, you, he, she, it, we and they.
Pronouns help us avoid repeating names.
""",
        "examples": "Ada is a girl. She is a girl. John is here. He is here.",
        "activity": "Pupils replace repeated names with he, she or it.",
        "practical": "Complete simple sentences using I, he, she and it.",
    },
    {
        "week": 10,
        "title": "Simple Sentences",
        "overview": "Building and reading short sentences using familiar words.",
        "lesson": "Making Simple Sentences",
        "content": """
A sentence is a group of words that expresses a complete thought.
A sentence begins with a capital letter.
A statement usually ends with a full stop.
""",
        "examples": "I am happy. This is a pen. The dog can run.",
        "activity": "Pupils arrange word cards to make simple sentences.",
        "practical": "Write three simple sentences about yourself.",
    },
    {
        "week": 11,
        "title": "Reading Short Passages",
        "overview": "Reading short passages aloud and understanding their meaning.",
        "lesson": "Reading and Understanding a Short Passage",
        "content": """
Reading helps us understand written words and sentences.
We should read carefully and pronounce words clearly.
After reading, we can answer questions about the passage.
""",
        "examples": """
Ada has a red bag.
She goes to school every day.
She keeps her books in the bag.
""",
        "activity": "Teacher reads a short passage and asks pupils simple questions.",
        "practical": "Read the passage and answer: Who has a red bag? Where does Ada go?",
    },
    {
        "week": 12,
        "title": "Writing and Dictation",
        "overview": "Writing familiar words and short sentences from dictation.",
        "lesson": "Simple Dictation and Handwriting",
        "content": """
Dictation means writing words or sentences spoken by another person.
Good handwriting should be neat and readable.
We should leave spaces between words.
""",
        "examples": "Book, pencil, school, I love my school.",
        "activity": "Teacher dictates familiar words for pupils to write.",
        "practical": "Write five dictated words and two short sentences.",
    },
    {
        "week": 13,
        "title": "Revision and Examination",
        "overview": "Revision and assessment of all second-term topics.",
        "lesson": "Second-Term Revision and Examination",
        "content": """
Revise alphabet letters, vowels, consonants, sounds, word building,
naming words, action words, describing words, pronouns, sentences,
reading and dictation.
""",
        "examples": "Read a short passage, identify naming words and complete simple sentences.",
        "activity": "Conduct oral questions, reading exercises and written assessment.",
        "practical": "Complete a revision exercise covering all topics taught.",
    },
]


class Command(BaseCommand):
    help = "Seed Primary 1 English Studies Second Term lessons"

    def handle(self, *args, **options):
        level = EducationLevel.objects.get(name="Primary")
        school_class = SchoolClass.objects.get(
            name="Primary 1",
            education_level=level,
        )
        subject = Subject.objects.get(
            name="English Studies",
            school_class=school_class,
        )

        term, _ = Term.objects.get_or_create(
            subject=subject,
            term_type="second",
            defaults={
                "name": "Second Term",
                "order": 2,
            },
        )

        for item in CURRICULUM:
            week, _ = Week.objects.update_or_create(
                term=term,
                number=item["week"],
                defaults={
                    "title": item["title"],
                    "overview": item["overview"],
                },
            )

            Lesson.objects.update_or_create(
                week=week,
                order=1,
                defaults={
                    "title": item["lesson"],
                    "description": item["overview"],
                    "objectives": (
                        "Pupils should be able to identify, explain "
                        "and use the English language skills taught."
                    ),
                    "content": item["content"].strip(),
                    "examples": item["examples"].strip(),
                    "key_points": item["overview"],
                    "activity": item["activity"],
                    "practical": item["practical"],
                    "published": False,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Primary 1 English Studies Second Term seeded successfully."
            )
        )
