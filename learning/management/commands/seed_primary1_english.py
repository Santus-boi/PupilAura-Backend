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
        "title": "Introduction to English Language",
        "overview": "Introduction to English, listening, speaking and classroom communication.",
        "lessons": [
            {
                "title": "Meaning and Importance of English",
                "description": "Students learn what English is and why people use it.",
                "objectives": """
1. Explain what English is.
2. Mention places where English is spoken.
3. State why people learn English.
4. Listen and respond to simple instructions.
""",
                "content": """
English is a language used by people to communicate.

We use language to speak, listen, read and write.

English helps us communicate with our teachers, friends and family members.

We use English in school, at home, in offices and in many other places.

Some simple English expressions are:

Good morning.
Good afternoon.
Thank you.
Please.
Excuse me.
How are you?

We must listen carefully when someone speaks to us.
""",
                "examples": """
Teacher: Good morning, children.
Pupils: Good morning, teacher.

Teacher: How are you?
Pupils: I am fine, thank you.
""",
                "key_points": """
1. English is a language.
2. Language helps people communicate.
3. We use English when speaking, reading and writing.
4. We should listen carefully when others speak.
""",
                "activity": """
1. What is English?
2. Mention two places where we use English.
3. Why do we learn English?
4. Say three polite English expressions.
""",
                "practical": """
Practise greeting your teacher and classmates in English.
Introduce yourself using your name.
"""
            }
        ],
    },
    {
        "week": 2,
        "title": "The English Alphabet",
        "overview": "Recognition, naming and writing of the English alphabet.",
        "lessons": [
            {
                "title": "The 26 Letters of the Alphabet",
                "description": "Students identify and pronounce the English alphabet.",
                "objectives": """
1. Identify the English alphabet.
2. State the number of letters in the alphabet.
3. Recite the alphabet in the correct order.
4. Recognise uppercase letters.
""",
                "content": """
The English alphabet has 26 letters.

The letters are:

A B C D E F G H I J K L M
N O P Q R S T U V W X Y Z

We use letters to form words.

For example:
C + A + T = CAT
B + A + G = BAG

Letters are written in two main forms:
- Capital letters.
- Small letters.

Capital letters are also called uppercase letters.
""",
                "examples": """
A - Apple
B - Ball
C - Cat
D - Dog
E - Egg
F - Fish
G - Goat
H - House
I - Ink
J - Jug
""",
                "key_points": """
1. There are 26 letters in the English alphabet.
2. Letters help us form words.
3. Letters have capital and small forms.
""",
                "activity": """
1. How many letters are in the English alphabet?
2. Recite A to Z.
3. Write the first five letters.
4. Mention three words beginning with B.
""",
                "practical": """
Write the alphabet from A to Z in your exercise book.
Practise saying each letter aloud.
"""
            }
        ],
    },
    {
        "week": 3,
        "title": "Capital and Small Letters",
        "overview": "Matching uppercase and lowercase letters.",
        "lessons": [
            {
                "title": "Uppercase and Lowercase Letters",
                "description": "Students recognise and match capital and small letters.",
                "objectives": """
1. Identify capital letters.
2. Identify small letters.
3. Match capital letters with their small forms.
4. Write selected letters correctly.
""",
                "content": """
English letters have two forms.

Capital letters are big letters.
Small letters are little letters.

Examples:

A - a
B - b
C - c
D - d
E - e
F - f
G - g
H - h
I - i
J - j

We use capital letters at the beginning of sentences and names.

Example:
My name is Ada.

The letter M in My is a capital letter.
The letter A in Ada is also a capital letter.
""",
                "examples": """
Capital: A
Small: a

Capital: M
Small: m

Capital: T
Small: t
""",
                "key_points": """
1. Letters have capital and small forms.
2. Capital letters are used at the beginning of sentences.
3. Names begin with capital letters.
""",
                "activity": """
1. Write the small form of A, B, C, D and E.
2. Write the capital form of m, n, o, p and q.
3. Circle the capital letters in this group: a, B, c, D, e.
""",
                "practical": """
Write ten capital letters and their matching small letters.
"""
            }
        ],
    },
    {
        "week": 4,
        "title": "Vowels and Consonants",
        "overview": "Introduction to vowels and consonants.",
        "lessons": [
            {
                "title": "Identifying Vowels and Consonants",
                "description": "Students identify the five vowels and other alphabet letters.",
                "objectives": """
1. Identify the five vowels.
2. Pronounce the vowels.
3. Recognise consonants.
4. Separate vowels from consonants.
""",
                "content": """
There are five main vowels in the English alphabet.

They are:

A, E, I, O, U.

All the other letters are called consonants.

Examples of consonants:
B, C, D, F, G, H, J, K, L, M.

Vowels are important because they help us pronounce and form words.

Examples of words containing vowels:

Apple
Egg
Ink
Orange
Umbrella
""",
                "examples": """
Vowels: A, E, I, O, U.

Consonants: B, C, D, F, G.

In the word CAT:
C and T are consonants.
A is a vowel.
""",
                "key_points": """
1. There are five main vowels.
2. The vowels are A, E, I, O and U.
3. Other alphabet letters are consonants.
""",
                "activity": """
1. Name the five vowels.
2. Mention four consonants.
3. Identify the vowels in BAT.
4. Identify the consonants in DOG.
""",
                "practical": """
Write five words beginning with different vowels.
Underline the vowels in each word.
"""
            }
        ],
    },
    {
        "week": 5,
        "title": "Beginning Sounds of Words",
        "overview": "Listening to and identifying beginning sounds in familiar words.",
        "lessons": [
            {
                "title": "Initial Letter Sounds",
                "description": "Students identify the first sounds in familiar words.",
                "objectives": """
1. Listen to simple spoken words.
2. Identify the beginning sound of a word.
3. Match words with their beginning letters.
4. Pronounce familiar words clearly.
""",
                "content": """
Words are made up of sounds.

The first sound we hear in a word is its beginning sound.

Examples:

Ball begins with the /b/ sound.
Cat begins with the /k/ sound.
Dog begins with the /d/ sound.
Fish begins with the /f/ sound.
Goat begins with the /g/ sound.

We can listen carefully to identify the first sound in a word.

The first letter often helps us identify the beginning sound.
""",
                "examples": """
B - Ball
C - Cat
D - Dog
F - Fish
M - Mango
S - Sun
T - Table
""",
                "key_points": """
1. Words contain sounds.
2. The beginning sound is heard at the start of a word.
3. Listening helps us identify sounds.
""",
                "activity": """
1. What sound begins the word Ball?
2. What sound begins the word Sun?
3. Mention two words beginning with M.
4. What is the first letter in Fish?
""",
                "practical": """
Look around your classroom.
Name five objects and identify their beginning sounds.
"""
            }
        ],
    },
    {
        "week": 6,
        "title": "Simple Words and Word Building",
        "overview": "Reading and forming simple three-letter words.",
        "lessons": [
            {
                "title": "Reading and Building Simple Words",
                "description": "Students combine letters to form simple words.",
                "objectives": """
1. Recognise simple three-letter words.
2. Combine letters to form words.
3. Read familiar words aloud.
4. Copy simple words correctly.
""",
                "content": """
A word is a letter or group of letters that has meaning.

We can join letters together to make words.

Examples:

C + A + T = CAT
B + A + T = BAT
B + A + G = BAG
D + O + G = DOG
P + E + N = PEN

We read words by recognising their letters and sounds.

We should pronounce words clearly when reading.
""",
                "examples": """
CAT
BAT
MAT
BAG
DOG
PEN
CUP
SUN
HEN
PIG
""",
                "key_points": """
1. Letters form words.
2. Words have meaning.
3. Simple words can be made by joining letters.
""",
                "activity": """
1. Form a word using C, A and T.
2. Complete: D, O, ___.
3. Read these words: CAT, BAG, PEN and SUN.
4. Write five three-letter words.
""",
                "practical": """
Use letter cards to form five simple words.
Read each word aloud to the class.
"""
            }
        ],
    },
    {
        "week": 7,
        "title": "Naming Words",
        "overview": "Introduction to nouns and names of people, places, animals and things.",
        "lessons": [
            {
                "title": "Nouns and Naming Words",
                "description": "Students identify words that name people, places, animals and things.",
                "objectives": """
1. Explain naming words.
2. Identify names of people.
3. Identify names of places.
4. Identify names of animals and things.
""",
                "content": """
A naming word is a word used to name a person, place, animal or thing.

Naming words are also called nouns.

Names of people:
Teacher, mother, father, boy, girl.

Names of places:
School, church, market, hospital.

Names of animals:
Dog, cat, goat, cow.

Names of things:
Book, chair, pencil, table.

We use naming words every day when we speak and write.
""",
                "examples": """
The boy is running.
The dog is barking.
I have a book.
My mother is kind.

Boy, dog, book and mother are naming words.
""",
                "key_points": """
1. Naming words are called nouns.
2. Nouns name people, places, animals and things.
3. We use nouns in sentences.
""",
                "activity": """
1. What is a naming word?
2. Mention two names of animals.
3. Mention three things found in a classroom.
4. Identify the naming word: The girl has a bag.
""",
                "practical": """
Draw a person, an animal, a place and an object.
Write the name of each drawing.
"""
            }
        ],
    },
    {
        "week": 8,
        "title": "Action Words",
        "overview": "Introduction to verbs through familiar actions.",
        "lessons": [
            {
                "title": "Verbs and Action Words",
                "description": "Students identify words that show actions.",
                "objectives": """
1. Explain action words.
2. Identify common actions.
3. Mention action words.
4. Use simple action words in sentences.
""",
                "content": """
An action word tells us what someone or something does.

Action words are also called verbs.

Examples of action words:

Run
Walk
Jump
Eat
Drink
Sing
Read
Write
Clap
Dance

We use action words to describe what people and animals do.
""",
                "examples": """
The boy runs.
The girl sings.
The baby sleeps.
The dog jumps.
I eat rice.

Runs, sings, sleeps, jumps and eat are action words.
""",
                "key_points": """
1. Action words are called verbs.
2. Verbs tell us what someone or something does.
3. Examples include run, eat, jump and sing.
""",
                "activity": """
1. Mention five action words.
2. Identify the action word: The girl dances.
3. What action do you perform when you are hungry?
4. Complete: I ___ a book.
""",
                "practical": """
Perform five actions in class.
Ask your classmates to name each action.
"""
            }
        ],
    },
    {
        "week": 9,
        "title": "Describing Words",
        "overview": "Using simple adjectives to describe people, animals and objects.",
        "lessons": [
            {
                "title": "Adjectives and Describing Words",
                "description": "Students use words that describe qualities and appearances.",
                "objectives": """
1. Explain describing words.
2. Identify describing words.
3. Describe familiar objects.
4. Use describing words in simple sentences.
""",
                "content": """
A describing word tells us more about a person, animal or thing.

Describing words are also called adjectives.

Examples:

Big
Small
Tall
Short
Beautiful
Clean
Dirty
Red
Blue
Happy

We use describing words to explain how something looks or feels.
""",
                "examples": """
The big ball.
A red bag.
A tall boy.
A small cat.
The happy girl.

Big, red, tall, small and happy are describing words.
""",
                "key_points": """
1. Describing words are called adjectives.
2. They tell us more about people, animals and things.
3. Examples include big, small, red and happy.
""",
                "activity": """
1. Mention four describing words.
2. Describe your school bag.
3. Identify the describing word: I have a red pen.
4. What is the opposite of big?
""",
                "practical": """
Choose three objects in your classroom.
Describe each object using two words.
"""
            }
        ],
    },
    {
        "week": 10,
        "title": "Greetings and Polite Expressions",
        "overview": "Using appropriate greetings and polite expressions.",
        "lessons": [
            {
                "title": "Greetings and Courtesy",
                "description": "Students practise greetings and polite expressions in everyday situations.",
                "objectives": """
1. Identify common greetings.
2. Respond correctly to greetings.
3. Use polite expressions.
4. Demonstrate good communication manners.
""",
                "content": """
Greetings are words we use when meeting or speaking to people.

Examples:

Good morning.
Good afternoon.
Good evening.
Hello.
How are you?

Polite expressions show respect and good manners.

Examples:

Please.
Thank you.
Sorry.
Excuse me.
You are welcome.

We should greet our elders, teachers and friends respectfully.
""",
                "examples": """
A: Good morning.
B: Good morning.

A: Please, may I borrow your pencil?
B: Yes, you may.

A: Thank you.
B: You are welcome.
""",
                "key_points": """
1. Greetings help us communicate politely.
2. We should respond properly to greetings.
3. Please, thank you and sorry are polite expressions.
""",
                "activity": """
1. Mention three greetings.
2. What do you say when someone helps you?
3. What do you say when you make a mistake?
4. Greet your teacher politely.
""",
                "practical": """
Practise a short conversation with a classmate.
Use at least three polite expressions.
"""
            }
        ],
    },
    {
        "week": 11,
        "title": "Simple Sentence Formation",
        "overview": "Introduction to simple sentences and correct word arrangement.",
        "lessons": [
            {
                "title": "Making Simple Sentences",
                "description": "Students arrange words to make meaningful sentences.",
                "objectives": """
1. Explain a simple sentence.
2. Identify words in a sentence.
3. Arrange words in the correct order.
4. Read simple sentences.
""",
                "content": """
A sentence is a group of words that expresses a complete thought.

A sentence begins with a capital letter.

A sentence usually ends with a full stop.

Examples:

I am a pupil.
This is my book.
The dog is big.
My mother is kind.
We go to school.

Words must be arranged correctly to make a meaningful sentence.
""",
                "examples": """
Correct: I have a pen.
Incorrect: Pen a have I.

Correct: The boy is happy.
Incorrect: Happy boy the is.
""",
                "key_points": """
1. A sentence expresses a complete thought.
2. A sentence begins with a capital letter.
3. A statement usually ends with a full stop.
4. Words must be arranged correctly.
""",
                "activity": """
1. What is a sentence?
2. Write one sentence about your school.
3. Arrange these words: am / I / happy.
4. What punctuation mark ends a simple statement?
""",
                "practical": """
Write five simple sentences about yourself and your family.
Read them aloud.
"""
            }
        ],
    },
    {
        "week": 12,
        "title": "Reading and Comprehension",
        "overview": "Reading simple passages and answering questions.",
        "lessons": [
            {
                "title": "Simple Reading and Understanding",
                "description": "Students read a short passage and answer questions about it.",
                "objectives": """
1. Read simple words and sentences.
2. Listen to a short passage.
3. Identify information in a passage.
4. Answer simple comprehension questions.
""",
                "content": """
Reading means looking at written words and understanding their meaning.

Read this short passage:

My name is Ada.
I am six years old.
I go to school every day.
I have a red bag.
I love my teacher.

When we read a passage, we should understand what it is saying.

We can answer questions by looking for information in the passage.
""",
                "examples": """
Question: What is the girl's name?
Answer: Her name is Ada.

Question: What colour is her bag?
Answer: Her bag is red.

Question: Where does Ada go?
Answer: She goes to school.
""",
                "key_points": """
1. Reading helps us understand written words.
2. A passage contains information.
3. Comprehension means understanding what we read.
4. Answers can be found in the passage.
""",
                "activity": """
Read the passage again and answer:

1. What is the girl's name?
2. How old is Ada?
3. Where does she go every day?
4. What colour is her bag?
5. Who does she love?
""",
                "practical": """
Read five simple sentences from your reading book.
Tell your teacher what the sentences mean.
"""
            }
        ],
    },
    {
        "week": 13,
        "title": "Revision and Examination",
        "overview": "Revision and assessment of the topics taught during the term.",
        "lessons": [
            {
                "title": "First Term Revision and Assessment",
                "description": "Revision of alphabet, sounds, words, grammar, greetings and reading.",
                "objectives": """
1. Recall the 26 letters of the alphabet.
2. Identify vowels and consonants.
3. Read simple words.
4. Identify nouns, verbs and adjectives.
5. Construct simple sentences.
6. Answer basic comprehension questions.
""",
                "content": """
This week is for revising all the topics taught during the first term.

Topics to revise:

1. Meaning and importance of English.
2. The 26 letters of the alphabet.
3. Capital and small letters.
4. Vowels and consonants.
5. Beginning sounds of words.
6. Simple words and word building.
7. Naming words.
8. Action words.
9. Describing words.
10. Greetings and polite expressions.
11. Simple sentence formation.
12. Reading and comprehension.

Pupils should practise reading, speaking, writing and listening.
""",
                "examples": """
Alphabet: A to Z.

Vowels: A, E, I, O, U.

Noun: Book.

Verb: Run.

Adjective: Big.

Sentence: I love my school.
""",
                "key_points": """
1. The English alphabet has 26 letters.
2. There are five main vowels.
3. Naming words are nouns.
4. Action words are verbs.
5. Describing words are adjectives.
6. Sentences express complete thoughts.
""",
                "activity": """
Answer these revision questions:

1. How many letters are in the English alphabet?
2. Write the five vowels.
3. What is a naming word?
4. Mention three action words.
5. Give two describing words.
6. Write two polite expressions.
7. Write three simple sentences.
8. Read a short passage and answer questions about it.
""",
                "practical": """
The teacher should assess pupils through:
- Oral reading.
- Alphabet recitation.
- Dictation of simple words.
- Sentence writing.
- Listening and speaking exercises.
- Short written examination.
"""
            }
        ],
    },
]


class Command(BaseCommand):
    help = "Seed Primary 1 English Studies First Term lessons."

    def handle(self, *args, **options):
        level, _ = EducationLevel.objects.get_or_create(
            name="Primary",
            defaults={
                "level_type": EducationLevel.LevelType.PRIMARY,
                "order": 2,
            },
        )

        school_class, _ = SchoolClass.objects.get_or_create(
            name="Primary 1",
            education_level=level,
            defaults={"order": 1},
        )

        subject, _ = Subject.objects.get_or_create(
            name="English Studies",
            school_class=school_class,
        )

        term, _ = Term.objects.get_or_create(
            term_type=Term.TermType.FIRST,
            subject=subject,
            defaults={
                "name": "First Term",
                "order": 1,
            },
        )

        created = 0
        updated = 0

        for week_data in CURRICULUM:
            week, _ = Week.objects.get_or_create(
                term=term,
                number=week_data["week"],
                defaults={
                    "title": week_data["title"],
                    "overview": week_data["overview"],
                },
            )

            week.title = week_data["title"]
            week.overview = week_data["overview"]
            week.save(update_fields=["title", "overview"])

            for index, lesson_data in enumerate(
                week_data["lessons"], start=1
            ):
                lesson, was_created = Lesson.objects.update_or_create(
                    week=week,
                    order=index,
                    defaults={
                        "title": lesson_data["title"],
                        "description": lesson_data["description"],
                        "objectives": lesson_data["objectives"].strip(),
                        "content": lesson_data["content"].strip(),
                        "examples": lesson_data["examples"].strip(),
                        "key_points": lesson_data["key_points"].strip(),
                        "activity": lesson_data["activity"].strip(),
                        "practical": lesson_data["practical"].strip(),
                        "published": False,
                    },
                )

                if was_created:
                    created += 1
                else:
                    updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Primary 1 English Studies First Term seeded successfully."
            )
        )
        self.stdout.write(f"Weeks processed: {len(CURRICULUM)}")
        self.stdout.write(f"Lessons created: {created}")
        self.stdout.write(f"Lessons updated: {updated}")
        self.stdout.write("Lessons are unpublished pending review.")