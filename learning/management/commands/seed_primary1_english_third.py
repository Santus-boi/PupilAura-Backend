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
        "title": "Revision and Introduction to Third Term",
        "overview": "Revision of Second Term topics and introduction to Third Term.",
        "lesson": "Revision of Previous Learning",
        "content": """
Revise the alphabet, vowels, consonants, sounds, word building,
naming words, action words, describing words, pronouns and simple sentences.
Introduce the new topics for Third Term.
""",
        "examples": "A, B, C; cat, dog; run, jump; he, she, it.",
        "activity": "Pupils identify letters, words and simple sentences.",
        "practical": "Ask pupils to read familiar words and construct simple sentences.",
    },
    {
        "week": 2,
        "title": "The Alphabet and Letter Sounds",
        "overview": "Recognition, pronunciation and sounds of alphabet letters.",
        "lesson": "Alphabet Recognition and Sounds",
        "content": """
The English alphabet has 26 letters. Each letter has a name and sound.
Letters can be written in capital and small forms.
""",
        "examples": "A a - apple; B b - ball; C c - cat; D d - dog.",
        "activity": "Pupils recite the alphabet and identify letter sounds.",
        "practical": "Write five letters and say their sounds.",
    },
    {
        "week": 3,
        "title": "Three-Letter Words",
        "overview": "Reading and spelling simple three-letter words.",
        "lesson": "Reading Three-Letter Words",
        "content": """
Three-letter words contain three letters. Pupils learn to pronounce
and spell simple words by sounding out each letter.
""",
        "examples": "Cat, bat, mat, pen, hen, cup, sun, dog.",
        "activity": "Pupils read three-letter words aloud.",
        "practical": "Write and read ten three-letter words.",
    },
    {
        "week": 4,
        "title": "Rhyming Words",
        "overview": "Identifying words that have similar ending sounds.",
        "lesson": "Introduction to Rhyming Words",
        "content": """
Rhyming words have the same or similar ending sounds.
They are often used in poems, songs and nursery rhymes.
""",
        "examples": "Cat - hat; sun - fun; hen - pen; dog - log.",
        "activity": "Pupils match words that rhyme.",
        "practical": "Give two rhyming words for cat, sun and hen.",
    },
    {
        "week": 5,
        "title": "Naming Words",
        "overview": "Identifying names of people, animals, places and things.",
        "lesson": "Common Naming Words",
        "content": """
Naming words are words used to name people, animals, places and things.
They are also called nouns.
""",
        "examples": "Boy, girl, teacher, goat, school, market, book, chair.",
        "activity": "Pupils identify naming words in their classroom.",
        "practical": "Write five names of people and five names of things.",
    },
    {
        "week": 6,
        "title": "Action Words",
        "overview": "Identifying words that show actions.",
        "lesson": "Action Words in Sentences",
        "content": """
Action words tell us what a person, animal or thing does.
They are also called verbs.
""",
        "examples": "Run, eat, walk, sing, dance, read, write, play.",
        "activity": "Pupils demonstrate different actions.",
        "practical": "Write five action words and use two in sentences.",
    },
    {
        "week": 7,
        "title": "Describing Words",
        "overview": "Using simple words to describe people and objects.",
        "lesson": "Describing Words",
        "content": """
Describing words tell us more about people, animals and things.
They describe colour, size, shape and appearance.
""",
        "examples": "Big ball, red bag, tall boy, small cup, beautiful flower.",
        "activity": "Pupils describe objects in the classroom.",
        "practical": "Describe five objects using suitable words.",
    },
    {
        "week": 8,
        "title": "Pronouns",
        "overview": "Using simple pronouns in speech and writing.",
        "lesson": "Introduction to Pronouns",
        "content": """
Pronouns are words used instead of naming words.
Examples include I, you, he, she, it, we and they.
""",
        "examples": "John is a boy. He is a boy. Mary is a girl. She is a girl.",
        "activity": "Pupils replace names with suitable pronouns.",
        "practical": "Complete simple sentences using he, she, it and they.",
    },
    {
        "week": 9,
        "title": "Use of A and An",
        "overview": "Using a and an before suitable naming words.",
        "lesson": "Articles A and An",
        "content": """
A and an are used before singular naming words.
Use 'a' before consonant sounds and 'an' before vowel sounds.
""",
        "examples": "A boy, a cat, an egg, an orange, an umbrella.",
        "activity": "Pupils choose a or an for different pictures and words.",
        "practical": "Write five examples with 'a' and five with 'an'.",
    },
    {
        "week": 10,
        "title": "Simple Sentences",
        "overview": "Reading, speaking and writing simple sentences.",
        "lesson": "Making Simple Sentences",
        "content": """
A sentence is a group of words that expresses a complete idea.
A simple sentence begins with a capital letter and ends with
a suitable punctuation mark.
""",
        "examples": "I am a pupil. She can sing. The dog is big.",
        "activity": "Pupils arrange words to form simple sentences.",
        "practical": "Write five simple sentences about yourself and your school.",
    },
    {
        "week": 11,
        "title": "Reading and Comprehension",
        "overview": "Reading a short passage and answering simple questions.",
        "lesson": "Reading a Short Passage",
        "content": """
Reading means looking at written words and understanding their meaning.
Comprehension means understanding what has been read.
""",
        "examples": """
Ada is a good girl. She goes to school every day.
She likes reading books. Her teacher is kind.
""",
        "activity": "Pupils read the passage and answer oral questions.",
        "practical": "Answer: Who is Ada? Where does she go? What does she like?",
    },
    {
        "week": 12,
        "title": "Guided Writing and Dictation",
        "overview": "Writing simple sentences and spelling familiar words.",
        "lesson": "Simple Writing and Dictation",
        "content": """
Guided writing helps pupils write words and sentences with assistance.
Dictation involves listening to words or sentences and writing them correctly.
""",
        "examples": "My name is Ada. I love my school. This is my book.",
        "activity": "Teacher dictates familiar words and short sentences.",
        "practical": "Write five dictated words and three simple sentences.",
    },
    {
        "week": 13,
        "title": "Revision and Examination",
        "overview": "Revision and assessment of all Third Term topics.",
        "lesson": "Third Term Revision and Examination",
        "content": """
Revise alphabet sounds, three-letter words, rhyming words,
naming words, action words, describing words, pronouns,
articles, sentences, reading and guided writing.
""",
        "examples": "Read words, complete sentences and answer comprehension questions.",
        "activity": "Conduct oral revision and written exercises.",
        "practical": "Complete a short assessment covering all topics.",
    },
]


class Command(BaseCommand):
    help = "Seed Primary 1 English Studies Third Term lessons"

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
            term_type="third",
            defaults={
                "name": "Third Term",
                "order": 3,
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
                "Primary 1 English Studies Third Term seeded successfully."
            )
        )