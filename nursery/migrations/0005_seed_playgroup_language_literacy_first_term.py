from django.db import migrations


# Playgroup | Language and Literacy | First Term
# One teacher-ready lesson is attached to each of the existing 12 weekly records.
# The content is designed for short, play-based sessions and accepts verbal
# and non-verbal communication. No curriculum weeks are created or deleted.

LESSONS = [
    {
        "title": "Listening to Familiar Sounds",
        "description": "Children notice and respond to familiar sounds in the home and classroom.",
        "objectives": "By the end of the lesson, the child should be able to: (1) attend briefly to a familiar sound; (2) respond by looking, pointing, moving, vocalising or speaking; (3) imitate one familiar sound if ready.",
        "content": "1. Welcome children and settle them in a comfortable, quiet space. Explain that ears help us listen.\n2. Make a gentle sound, such as clapping softly, shaking a safe rattle or tapping a table. Pause for children to notice it.\n3. Repeat the sound and invite children to respond in any way: look, point, clap, move or copy it.\n4. Introduce familiar sounds one at a time, such as water being poured, footsteps or a bird call. Name the source.\n5. Let children take turns making safe, gentle sounds.\n6. End by letting each child choose a sound they enjoyed. Keep the session to short, playful turns.",
        "examples": "Materials: soft bell or shaker, cup of water, picture of a bird and familiar classroom objects. Use gentle sounds only. Avoid sudden loud noises, alarms or frightening sounds.",
        "key_points": "We listen with our ears.\nSounds come from people, animals and objects.\nWe can respond by looking, pointing, moving, making a sound or speaking.\nChildren may respond in different ways and at different speeds.",
        "activity": "SOUND DETECTIVE: Make one sound while the children cannot see its source. Show two familiar objects or pictures and invite children to point to the one that made the sound. Let children make a gentle sound for others to identify.",
        "practical": "ASSESSMENT: Observe whether each child attends to at least one familiar sound and responds in any way. Record the response, such as looked, pointed, moved, vocalised or imitated. Do not require spoken answers.\nHOME LINK: With a caregiver, listen for one familiar household sound and name its source.",
    },
    {
        "title": "Responding to Own Name",
        "description": "Children build awareness of their names and practise responding when a trusted adult calls them.",
        "objectives": "The child should be able to: (1) show awareness when their name is called; (2) respond by turning, looking, gesturing or speaking; (3) begin to recognise their own photograph or name card when ready.",
        "content": "1. Greet each child warmly using their preferred name.\n2. Sit in a small circle. Say each child's name clearly and pause for a response.\n3. Acknowledge every response, including looking, smiling, turning or making a sound.\n4. Play a soft-ball name game: say a child's name and gently roll the ball towards them. Help them roll it to another child.\n5. Show two or three child photographs and invite children to point to their own picture, without pressure.\n6. Finish with a simple name song.",
        "examples": "Materials: soft ball, child photographs and large-print name cards. Use photographs only with appropriate school and caregiver permission.",
        "key_points": "My name belongs to me.\nI can respond to my name in different ways.\nEveryone's name deserves respect.\nSome children need extra time or a quieter space.",
        "activity": "MY TURN: Call one child's name and gently roll the ball to them. The child may roll it back, pass it on or touch it. Ensure every child has a turn.",
        "practical": "ASSESSMENT: Observe whether the child responds to their name in a familiar setting. If appropriate, see whether they can identify their photograph from two choices. A missed response once is not a failure.\nHOME LINK: Encourage caregivers to use the child's preferred name warmly during everyday routines and songs.",
    },
    {
        "title": "Environmental Sounds",
        "description": "Children notice and begin to distinguish sounds in their immediate environment.",
        "objectives": "The child should be able to: (1) notice at least two environmental sounds; (2) match one familiar sound to its source using an object or picture; (3) communicate what they hear through a gesture, word or sound.",
        "content": "1. In a safe, quiet part of the classroom or compound, pause briefly and listen together.\n2. Help children notice ordinary sounds such as birds, leaves, footsteps or water. Do not take children near traffic or unsafe noisy areas.\n3. Return indoors and show pictures or objects connected to the sounds.\n4. Make or play one sound at a time and invite children to point to its matching picture.\n5. Compare two sounds using simple language: “The bell rings”; “The water splashes.”\n6. Repeat the matching game and praise attempts.",
        "examples": "Materials: picture cards of a bird, rain, water and footsteps; a safe shaker; optional low-volume recordings. Prefer real sounds when they can be heard safely.",
        "key_points": "We hear sounds around us.\nDifferent things make different sounds.\nWe can listen, point, copy or name a sound.\nWe listen from a safe place.",
        "activity": "MATCH THE SOUND: Make one familiar sound. Children choose its source from two picture cards. Reduce the choices or offer additional support when needed.",
        "practical": "ASSESSMENT: Observe whether the child notices a sound and matches or indicates one source. Accept pointing, eye gaze, gesture, vocalisation or words.\nHOME LINK: With an adult, identify one safe sound heard at home, such as rain or a bird.",
    },
    {
        "title": "Recognising Familiar People",
        "description": "Children identify familiar people and learn that trusted adults help care for them.",
        "objectives": "The child should be able to: (1) recognise one familiar person in a picture; (2) indicate who the person is through gesture or speech; (3) identify a familiar trusted adult they can ask for help.",
        "content": "1. Talk gently about people children may know, such as caregivers, siblings, teachers and school helpers. Do not assume every child has the same family arrangement.\n2. Show inclusive pictures of caregivers, teachers, friends and community helpers. Name each role.\n3. Invite children to point to or name someone they know. Do not pressure them to share private family details.\n4. Use a puppet to act out a child arriving at school and greeting a teacher.\n5. Practise greeting a familiar adult.\n6. Remind children to stay with their caregiver or teacher and ask a trusted adult for help if worried.",
        "examples": "Materials: inclusive picture cards, puppet or doll. Use personal family photographs only with permission.",
        "key_points": "People help us at home and school.\nFamilies can be different.\nA trusted adult is someone known and responsible for a child's care.\nWhen unsure or worried, stay with the teacher or caregiver and ask for help.",
        "activity": "WHO IS THIS? Show two or three role pictures. Children point to a familiar role. Use a puppet to practise saying hello or waving.",
        "practical": "ASSESSMENT: Observe whether the child recognises or indicates one familiar person or role. Allow time for a gesture or other response.\nHOME LINK: Look at a familiar photograph with a caregiver and name the people, if the child is comfortable.",
    },
    {
        "title": "Picture Talk: People",
        "description": "Children look closely at pictures of people and communicate simple observations.",
        "objectives": "The child should be able to: (1) attend to a clear picture of a person; (2) point to one visible feature or action; (3) communicate an observation using a word, sound or gesture.",
        "content": "1. Seat children where they can see one large, clear picture. Give them time to look.\n2. Model simple descriptions: “I see a child”; “The child is running.”\n3. Ask one question at a time, such as “Where is the head?” or “What is the person doing?”\n4. Expand children's communication. If a child points to a hat, say, “Yes, a hat. The person is wearing a hat.”\n5. Invite children to imitate a simple action in the picture, such as waving or walking.\n6. Let children choose a picture and share one thing they notice.",
        "examples": "Materials: large, uncluttered pictures of people doing familiar activities such as eating, reading, greeting and playing. Include diverse people and avoid stereotypes.",
        "key_points": "Pictures show people and their activities.\nWe can look, point, gesture and talk about pictures.\nSimple words help us describe what we see.",
        "activity": "LOOK, POINT AND DO: Show a picture of a person waving. Invite children to point to the person and wave too. Repeat with one or two other simple actions.",
        "practical": "ASSESSMENT: Show one picture and observe whether the child points to a person, body part or action, or communicates an observation in another way.\nHOME LINK: Look at a picture book with a caregiver and take turns pointing to people.",
    },
    {
        "title": "Picture Talk: Animals",
        "description": "Children identify familiar animals in pictures and explore their sounds and movements.",
        "objectives": "The child should be able to: (1) identify or point to one familiar animal; (2) imitate or indicate an animal sound or movement; (3) show awareness that animals should be treated gently.",
        "content": "1. Show a large picture of a familiar animal such as a dog, cat, goat, chicken or cow. Name it clearly.\n2. Invite children to point to the animal and notice one feature, such as legs, wings or a tail.\n3. Model a familiar sound or movement and invite children to copy if they wish.\n4. Show another animal and compare one simple feature.\n5. Explain that animals need food, water and kind care. Do not encourage children to chase or touch unfamiliar animals.\n6. Finish with an animal movement song.",
        "examples": "Materials: clear animal picture cards, toy animals and a short animal song. Use pictures or toys rather than bringing unfamiliar live animals into class.",
        "key_points": "Animals are living things.\nDifferent animals look and sound different.\nWe can learn animal names and sounds.\nWe treat animals gently and observe unfamiliar animals from a safe distance.",
        "activity": "ANIMAL MATCH: Place two animal pictures where children can see them. Make a familiar sound or describe a movement. Children point to the matching animal and may imitate its movement.",
        "practical": "ASSESSMENT: Observe whether the child indicates one animal and matches or imitates one sound or movement. Accept any clear communication method.\nHOME LINK: With an adult, look at an animal picture or safely observe a familiar animal from a distance and name it.",
    },
    {
        "title": "Enjoying Rhymes",
        "description": "Children enjoy rhythm, repetition and sounds in short age-appropriate rhymes.",
        "objectives": "The child should be able to: (1) attend to a short rhyme; (2) join in with a repeated word, sound, clap or movement; (3) show enjoyment or preference during a rhyme.",
        "content": "1. Gather children comfortably and introduce a short, familiar rhyme with a steady rhythm.\n2. Say the rhyme slowly with clear expression and simple actions.\n3. Repeat it and pause before a familiar repeated word or sound to invite children to join.\n4. Add gentle clapping or knee tapping to mark the rhythm.\n5. Let children choose whether to clap, move, vocalise, listen or speak.\n6. Repeat the favourite rhyme. Celebrate participation, not perfect repetition.",
        "examples": "Materials: short traditional or original nursery rhymes, picture prompts and an optional soft rhythm instrument. Choose culturally familiar, age-appropriate rhymes.",
        "key_points": "Rhymes use words and sounds that repeat.\nWe can enjoy a rhyme by listening, moving, clapping or joining in.\nRepeating a rhyme helps us notice language sounds.",
        "activity": "FINISH THE RHYME: Say a short repeated rhyme and pause before its final familiar sound. Invite children to complete it with a word, sound, gesture or clap. Do not force a child to perform alone.",
        "practical": "ASSESSMENT: Observe whether the child attends, anticipates a repeated part or joins in through sound, movement or gesture.\nHOME LINK: Share one short rhyme with a caregiver and repeat it together for enjoyment.",
    },
    {
        "title": "Action Songs",
        "description": "Children connect simple words with body movements through songs.",
        "objectives": "The child should be able to: (1) respond to a familiar action song; (2) attempt one movement linked to a word; (3) follow a simple one-step movement cue with support.",
        "content": "1. Check that the floor is clear and children have enough personal space.\n2. Introduce a short action song with simple movements such as clapping, waving or nodding.\n3. Sing slowly and demonstrate each movement.\n4. Repeat the song and give children time to attempt the movements. Offer seated versions and support where needed.\n5. Pause and give one simple cue, such as “Clap your hands.” Demonstrate if needed.\n6. End with a slow song and quiet sitting.",
        "examples": "Materials: familiar action song and picture cues for actions. Optional music playback should be at a moderate volume. Keep the movement area free from obstacles.",
        "key_points": "Songs can tell us what movement to try.\nWe can move in different ways.\nWe keep enough space and move safely.\nEveryone can join at their own ability level.",
        "activity": "SING AND MOVE: Sing a short song with three actions: clap, wave and nod. Children copy, adapt or indicate each action. Repeat while seated for children who need it.",
        "practical": "ASSESSMENT: Give one simple movement cue and observe whether the child attempts or indicates the action. Record participation without judging speed or coordination.\nHOME LINK: Sing a favourite action song with a caregiver using safe, simple movements.",
    },
    {
        "title": "Simple Greetings",
        "description": "Children practise familiar greetings and friendly ways to acknowledge others.",
        "objectives": "The child should be able to: (1) recognise a greeting such as “hello” or “good morning”; (2) respond with speech, a wave, smile or comfortable gesture; (3) practise greeting a familiar person with support.",
        "content": "1. Welcome each child with a friendly greeting and their preferred name.\n2. Demonstrate “Hello”, “Good morning” and “Goodbye”, pairing each phrase with a wave.\n3. Use a puppet to greet the children. Pause for responses in any form.\n4. Practise with the teacher or in pairs. Model waiting for the other person's response.\n5. Practise a goodbye greeting.\n6. Explain that children may wave or speak; nobody should be forced to touch or hug another person.",
        "examples": "Materials: two puppets or dolls, greeting picture cards and a simple hello/goodbye song.",
        "key_points": "Greetings help us acknowledge people.\nWe can say hello, wave or use another friendly gesture.\nWe respect personal space and do not force physical contact.",
        "activity": "PUPPET HELLO: The puppet greets each child by name. Invite each child to answer with a word, wave, smile, nod or another comfortable response.",
        "practical": "ASSESSMENT: Observe whether the child recognises a greeting and responds comfortably during the puppet game or arrival routine.\nHOME LINK: Practise one greeting with a familiar caregiver or family member.",
    },
    {
        "title": "Naming Familiar Objects",
        "description": "Children build vocabulary by recognising, pointing to and naming everyday objects.",
        "objectives": "The child should be able to: (1) recognise at least three familiar objects; (2) point to or select an object when named; (3) attempt to name or communicate the use of one object.",
        "content": "1. Place three safe objects where children can see them, such as a cup, spoon and soft ball. Name each one.\n2. Hold up one object at a time and say its name. Let children explore it safely.\n3. Ask children to find an object: “Where is the cup?” Start with two choices.\n4. Explain each object's use: “We drink from a cup”; “We roll a ball.”\n5. Invite children to name, point to, hold or demonstrate the use of an object.\n6. Return the objects to their places and review their names.",
        "examples": "Materials: large safe cup, blunt-edged spoon, soft ball, book and school bag. Avoid small swallowable items, sharp objects, breakable glass and unknown substances.",
        "key_points": "Objects have names.\nWe can identify an object when someone names it.\nObjects have different uses.\nWe handle classroom materials safely.",
        "activity": "FIND THE OBJECT: Put two or three objects on a mat. Ask each child to point to or bring the named object. Invite them to show what it is used for.",
        "practical": "ASSESSMENT: Check whether the child identifies at least two familiar objects from a small selection and communicates the name or use of one. Accept pointing, matching, gesture or speech.\nHOME LINK: Name familiar safe objects during an everyday routine, such as a cup at snack time.",
    },
    {
        "title": "Handling Books Gently",
        "description": "Children become familiar with books and practise caring for them while enjoying pictures.",
        "objectives": "The child should be able to: (1) recognise a book; (2) hold or turn pages with gentle support; (3) look at a picture and communicate something noticed.",
        "content": "1. Show a sturdy picture book and explain that books have pages and pictures.\n2. Model clean hands and gentle handling. Show how to hold the book and turn one page carefully.\n3. Give children turns with durable, age-appropriate books. Support without taking over.\n4. Look at one page together. Point to a picture and name it. Invite children to point to something familiar.\n5. Demonstrate returning the book to its shelf or basket.\n6. Finish with a short picture walk through the book.",
        "examples": "Materials: durable board books or washable picture books with large illustrations; a low, accessible book basket or shelf. Avoid loose book parts that could be swallowed.",
        "key_points": "Books have pages and pictures.\nWe handle books gently.\nWe can look at pictures and talk about what we see.\nWe return books to their place after use.",
        "activity": "BOOK CARE PRACTICE: Each child chooses a book, turns one or two pages with support, points to a picture and returns the book to the basket.",
        "practical": "ASSESSMENT: Observe whether the child recognises a book, attempts gentle page turning and attends to or points at a picture.\nHOME LINK: Share a short picture book or picture story with a caregiver and return it carefully after use.",
    },
    {
        "title": "Revision and Language Play",
        "description": "Children revisit familiar sounds, names, pictures, rhymes, greetings and object words through play.",
        "objectives": "The child should be able to: (1) demonstrate recognition of some familiar sounds, people, pictures or objects; (2) join a rhyme, action song or greeting; (3) communicate a choice or response using developing language skills.",
        "content": "1. Welcome children using the greeting routine from the term.\n2. Set up three short activity stations: listening to gentle familiar sounds; looking at people, animal and object pictures; and enjoying a rhyme or action song.\n3. Invite small groups to explore each station for a few minutes. Demonstrate and let children choose how to participate.\n4. Revisit name recognition with the soft-ball game.\n5. Read a short picture book and invite children to point to a familiar person or object.\n6. Close with a favourite rhyme or action song. Praise effort, curiosity and communication.",
        "examples": "Materials: familiar sound objects, picture cards, child photo/name cards, safe everyday objects, durable picture books and a soft ball.",
        "key_points": "We practised listening, responding to names, recognising people and animals, enjoying rhymes, greeting others, naming objects and caring for books.\nChildren communicate in different ways.\nPractice should be playful, encouraging and pressure-free.",
        "activity": "MY FAVOURITE LANGUAGE GAME: Offer two familiar activities and let each child choose by pointing, looking, gesturing or speaking. Support the child to take part and share the activity with a friend.",
        "practical": "ASSESSMENT: Use an observation record for each child: responds to a familiar sound; responds to own name; indicates a familiar person or animal; joins a rhyme or action; responds to a greeting; identifies a familiar object; handles a book with support. Mark “observed”, “developing” or “not yet observed”. This is not a pass/fail test.\nHOME LINK: Encourage caregivers to talk, sing, name everyday objects and share picture books during ordinary routines.",
    },
]


def seed_playgroup_language_literacy(apps, schema_editor):
    Week = apps.get_model("learning", "Week")
    Lesson = apps.get_model("learning", "Lesson")
    db = schema_editor.connection.alias

    weeks = Week.objects.using(db).filter(
        term__term_type="first",
        term__subject__name="Language and Literacy",
        term__subject__school_class__name__iexact="Playgroup",
        term__subject__school_class__education_level__level_type="nursery",
    )

    for week_number, lesson_data in enumerate(LESSONS, start=1):
        week = weeks.filter(number=week_number).first()
        if week is None:
            continue

        Lesson.objects.using(db).update_or_create(
            week_id=week.id,
            order=1,
            defaults={
                **lesson_data,
                "published": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0004_seed_playgroup_weekly_scheme"),
        ("learning", "0014_curriculummaterial"),
    ]

    operations = [
        migrations.RunPython(
            seed_playgroup_language_literacy,
            migrations.RunPython.noop,
        ),
    ]
