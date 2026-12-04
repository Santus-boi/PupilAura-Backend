from django.db import migrations


GAMES = [
    {
        "title": "Alphabet Adventure",
        "description": "Learn letters and their sounds through fun questions.",
        "category": "alphabet",
        "game_key": "alphabet-adventure",
        "instructions": "Read each question carefully and choose the correct letter.",
        "min_age": 3,
        "max_age": 6,
        "order": 1,
    },
    {
        "title": "Little Letter Stars",
        "description": "Practise recognising letters and beginning sounds.",
        "category": "alphabet",
        "game_key": "little-letter-stars",
        "instructions": "Look at the question and select the correct answer.",
        "min_age": 3,
        "max_age": 6,
        "order": 2,
    },
    {
        "title": "Number Counting Fun",
        "description": "Practise counting, number recognition and simple addition.",
        "category": "numbers",
        "game_key": "number-counting-fun",
        "instructions": "Count carefully before selecting your answer.",
        "min_age": 3,
        "max_age": 6,
        "order": 3,
    },
    {
        "title": "Little Maths Champions",
        "description": "Explore numbers and simple mathematical ideas.",
        "category": "numbers",
        "game_key": "little-maths-champions",
        "instructions": "Think about the numbers and choose the correct answer.",
        "min_age": 4,
        "max_age": 6,
        "order": 4,
    },
    {
        "title": "Rainbow Colour Quest",
        "description": "Discover colours in everyday objects.",
        "category": "colors",
        "game_key": "rainbow-colour-quest",
        "instructions": "Identify the colours described in each question.",
        "min_age": 2,
        "max_age": 6,
        "order": 5,
    },
    {
        "title": "Colour Detectives",
        "description": "Become a colour detective and recognise different colours.",
        "category": "colors",
        "game_key": "colour-detectives",
        "instructions": "Look at each question and select the right colour.",
        "min_age": 3,
        "max_age": 6,
        "order": 6,
    },
    {
        "title": "Shape Explorer",
        "description": "Discover circles, squares, triangles and other shapes.",
        "category": "shapes",
        "game_key": "shape-explorer",
        "instructions": "Think about the sides and corners of each shape.",
        "min_age": 3,
        "max_age": 6,
        "order": 7,
    },
    {
        "title": "Shape Matching Challenge",
        "description": "Build your knowledge of basic shapes.",
        "category": "shapes",
        "game_key": "shape-matching-challenge",
        "instructions": "Read each question and identify the correct shape.",
        "min_age": 3,
        "max_age": 6,
        "order": 8,
    },
    {
        "title": "My Wonderful World",
        "description": "Learn about animals, the body, nature and everyday life.",
        "category": "general",
        "game_key": "my-wonderful-world",
        "instructions": "Choose the answer that best completes each question.",
        "min_age": 3,
        "max_age": 6,
        "order": 9,
    },
    {
        "title": "Young Smart Learners",
        "description": "Test your knowledge of everyday things around you.",
        "category": "general",
        "game_key": "young-smart-learners",
        "instructions": "Take your time and answer all the questions.",
        "min_age": 4,
        "max_age": 6,
        "order": 10,
    },
]


STORIES = [
    {
        "title": "Timi Learns to Share",
        "summary": "A little boy discovers the joy of sharing with others.",
        "content": """
Timi had a beautiful red toy car. It was his favourite toy, and he played
with it every afternoon.

One day, his friend Ada came to visit. Ada saw the car and smiled.

"May I play with your car, please?" she asked.

At first, Timi wanted to keep the car to himself. Then he remembered what
his teacher had said: sharing makes friendship stronger.

Timi gave Ada the car. They took turns pushing it across the floor.
They laughed and played together.

When Ada went home, Timi felt happy.

He had learned that sharing does not make us lose happiness.
It can give us even more happiness.

LESSON: Share your toys and belongings kindly with others.
        """.strip(),
        "order": 1,
    },
    {
        "title": "Amara and the Magic Words",
        "summary": "Amara learns to say please, thank you and excuse me.",
        "content": """
Amara was a cheerful little girl. One morning, she wanted a glass of water.

"Mummy, give me water!" she shouted.

Mummy smiled and said, "Can you ask more politely?"

Amara thought for a moment.

"Please, Mummy, may I have some water?"

"Of course," Mummy replied.

After drinking, Amara said, "Thank you, Mummy!"

Later, she accidentally bumped into her brother.

"Excuse me," she said.

Her brother smiled and forgave her.

At school, Amara used her magic words with her teacher and friends.

Her teacher praised her for being polite.

LESSON: Use please, thank you and excuse me when speaking to people.
        """.strip(),
        "order": 2,
    },
    {
        "title": "The Little Seed That Grew",
        "summary": "A little seed teaches children about patience and caring for plants.",
        "content": """
One sunny morning, Kemi planted a tiny seed in a pot.

She covered it gently with soil and poured a little water on it.

Every morning, Kemi checked the pot.

"Why has my plant not grown yet?" she asked Grandpa.

"Good things take time," Grandpa explained. "Keep caring for it."

Kemi watered the seed and placed the pot where sunlight could reach it.

After some days, a tiny green shoot appeared.

Kemi jumped with excitement.

She continued watering the plant. Soon, it grew bigger and stronger.

Kemi learned that plants need water, sunlight, air and care.

LESSON: Be patient and take good care of plants and nature.
        """.strip(),
        "order": 3,
    },
    {
        "title": "Bola Washes Her Hands",
        "summary": "Bola discovers why washing hands keeps us healthy.",
        "content": """
Bola loved playing outside. She played with sand, toys and her little ball.

One afternoon, she ran into the house to eat a snack.

Her mother stopped her.

"Bola, have you washed your hands?"

"No, Mummy," Bola answered.

Her mother explained that tiny germs can stay on dirty hands.
These germs can make people sick.

Bola went to the sink.

She used clean water and soap. She rubbed her palms, the backs of her
hands and between her fingers.

Then she rinsed and dried her hands with a clean towel.

Now Bola was ready to eat.

LESSON: Wash your hands with soap and clean water before eating
and after using the toilet.
        """.strip(),
        "order": 4,
    },
    {
        "title": "The Brave Little Zuri",
        "summary": "Zuri learns that asking for help is a sign of courage.",
        "content": """
Zuri was starting school for the first time.

When she arrived, she held her father's hand tightly.

She saw many children playing, but she felt shy.

Her teacher, Mrs Grace, welcomed her with a smile.

"Hello, Zuri. Would you like to play with us?"

Zuri was afraid to speak.

After a little while, she wanted to use the toilet but did not know
where it was.

She remembered that her teacher was there to help.

"Please, can you show me the toilet?" Zuri asked.

"Of course," said Mrs Grace.

Zuri felt proud. She had spoken up and received help.

Soon, she made new friends and enjoyed school.

LESSON: It is brave and wise to ask a trusted adult for help.
        """.strip(),
        "order": 5,
    },
    {
        "title": "Chika and the Lost Puppy",
        "summary": "Chika learns to be kind to animals and seek adult help.",
        "content": """
Chika was walking with his mother when he heard a small sound.

"Woof! Woof!"

A little puppy was sitting beside a tree.

The puppy looked hungry and frightened.

Chika wanted to carry it, but his mother gently stopped him.

"Animals need gentle care. We should not touch an unknown animal
without an adult's help."

Together, they looked around for the puppy's owner.

They found a neighbour searching for it.

The neighbour thanked Chika and his mother.

Chika was happy that the puppy had returned home safely.

LESSON: Be kind to animals, but always ask a trusted adult
before approaching an unfamiliar animal.
        """.strip(),
        "order": 6,
    },
    {
        "title": "The Colours of the Rainbow",
        "summary": "A colourful adventure introduces children to the colours of a rainbow.",
        "content": """
After the rain, little Nneka looked through the window.

"Wow! Look at that beautiful rainbow!" she shouted.

Her grandmother came to look.

"Can you name some of its colours?" Grandma asked.

Nneka pointed and said, "Red, orange and yellow!"

Grandma continued, "There is also green, blue, indigo and violet."

Nneka repeated the colours slowly.

She looked around the room and found a red cup, a blue bag
and a yellow flower in a small vase.

She enjoyed finding colours everywhere.

LESSON: Colours help us describe the wonderful things around us.
        """.strip(),
        "order": 7,
    },
    {
        "title": "David Keeps His Environment Clean",
        "summary": "David learns not to litter and how to care for his surroundings.",
        "content": """
David enjoyed playing in the compound with his friends.

One day, he finished eating a banana and dropped the peel on the ground.

His friend, Musa, said, "We should not throw rubbish on the floor."

David picked up the peel and placed it in the waste bin.

Their teacher explained that a clean environment helps prevent
bad smells, pests and sickness.

The children collected litter and arranged their play area.

When they finished, the compound looked neat.

David promised to keep his home and school clean.

LESSON: Put rubbish in the bin and help keep your environment clean.
        """.strip(),
        "order": 8,
    },
    {
        "title": "Mummy's Little Helper",
        "summary": "A child learns responsibility by helping with simple household tasks.",
        "content": """
Efe wanted to help his mother at home.

His mother gave him a small task.

"Can you arrange your toys after playing?"

"Yes, Mummy!" Efe replied.

He picked up his blocks, cars and picture books.

He placed each item in its proper place.

Later, he helped put his dirty clothes in the laundry basket.

His mother thanked him.

Efe felt proud because he had helped keep the home tidy.

He learned that everyone can help in small ways.

LESSON: Take responsibility for your belongings and help with
safe, age-appropriate tasks.
        """.strip(),
        "order": 9,
    },
    {
        "title": "The Sun, the Moon and the Stars",
        "summary": "A simple introduction to day and night.",
        "content": """
Every morning, little Favour looked outside and saw the bright Sun.

She played, went to school and enjoyed the daylight.

Her father explained that the Sun gives Earth light and warmth.

When evening came, the sky became darker.

At night, Favour looked up and saw the Moon and many tiny stars.

"Why do we sleep at night?" she asked.

"Sleep gives our bodies time to rest and grow," Daddy explained.

Favour brushed her teeth, said her prayers and went to bed.

She was ready for another wonderful day.

LESSON: The Sun lights our daytime sky. The Moon and stars
can be seen in the night sky.
        """.strip(),
        "order": 10,
    },
]


def seed_nursery_content(apps, schema_editor):
    NurseryGame = apps.get_model("nursery", "NurseryGame")
    NurseryStory = apps.get_model("nursery", "NurseryStory")

    for game_data in GAMES:
        NurseryGame.objects.update_or_create(
            game_key=game_data["game_key"],
            defaults={
                **game_data,
                "published": True,
            },
        )

    for story_data in STORIES:
        NurseryStory.objects.update_or_create(
            title=story_data["title"],
            defaults={
                **story_data,
                "published": True,
            },
        )


def remove_nursery_content(apps, schema_editor):
    NurseryGame = apps.get_model("nursery", "NurseryGame")
    NurseryStory = apps.get_model("nursery", "NurseryStory")

    game_keys = [item["game_key"] for item in GAMES]
    story_titles = [item["title"] for item in STORIES]

    NurseryGame.objects.filter(game_key__in=game_keys).delete()
    NurseryStory.objects.filter(title__in=story_titles).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0010_nursery_class_pricing"),
    ]

    operations = [
        migrations.RunPython(
            seed_nursery_content,
            remove_nursery_content,
        ),
    ]