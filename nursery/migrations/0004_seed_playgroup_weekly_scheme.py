
from django.db import migrations


# Format: Subject: [First Term, Second Term, Third Term]
# Each term contains 12 weekly topics.
SCHEMES = {
    "Language and Literacy": [
        "Listening to familiar sounds|Responding to own name|Environmental sounds|Recognising familiar people|Picture talk: people|Picture talk: animals|Enjoying rhymes|Action songs|Simple greetings|Naming familiar objects|Handling books gently|Revision and language play",
        "Listening to short stories|Words for family members|Naming common foods|Naming body parts|Animal names and sounds|Everyday action words|Repeating simple phrases|Rhythm and rhyme|Looking at pictures|Turning book pages|Making marks freely|Story and song revision",
        "Naming clothes|Things at home|Things at school|Transport words|Weather words|Please and thank you|Answering simple questions|Retelling familiar events|Recognising own picture|Recognising own name card|Purposeful scribbling|Language celebration",
    ],
    "Numeracy": [
        "Big and small|One and many|Matching identical objects|Sorting by colour|Sorting by size|Empty and full|Putting objects in and out|More and less|Recognising one object|Recognising two objects|Stacking and building|Number play revision",
        "Counting one object|Counting two objects|One-to-one matching|Long and short|Tall and short|Heavy and light|Sorting by shape|Circle shape|Square shape|Simple patterns|Putting objects in order|Practical numeracy revision",
        "Counting to three|Finding one more|Finding one less|Matching objects to pictures|Round objects|Straight and curved|Near and far|Up and down|Inside and outside|Grouping similar objects|Building patterns|Number and shape celebration",
    ],
    "Basic Science and Discovery": [
        "Exploring the five senses|Things that make sounds|Soft and hard objects|Hot and cold awareness|Exploring water|Exploring sand and soil|Living things|Domestic animals|Plants around us|Day and night|Moving objects|Discovery revision",
        "Parts of the body|Keeping our body clean|Healthy foods|Fruits around us|Vegetables around us|Uses of water|Air and wind|Sunlight and shade|Rain and puddles|Our home environment|Caring for plants|Discovery revision",
        "Farm animals|Wild animals|Birds around us|Insects around us|Things that grow|Seeds and seedlings|Floating and sinking|Rolling and sliding|Push and pull|Clean environment|Reusing safe materials|Discovery exhibition",
    ],
    "Social and Emotional Development": [
        "Knowing myself|Recognising my name|Feeling happy|Feeling sad|Trusted adults|Playing beside others|Sharing toys with help|Taking turns with help|Greeting people|Asking for help|Joining group time|Class community",
        "Feeling angry and calm|Calming down with help|Making simple choices|Playing together|Waiting for a turn|Using gentle hands|Personal space|Family members|Classroom helpers|Packing away toys|Caring for others|Cooperative play revision",
        "Confidence to try|Expressing wants|Recognising others' feelings|Taking turns in games|Group routines|Solving disagreements with help|Kindness to friends|Pride in effort|Trying new activities|Asking questions|Working together|Friendship celebration",
    ],
    "Health, Hygiene and Safety": [
        "Washing hands|Keeping the body clean|Using a clean towel|Clean fingernails|Brushing teeth with help|Safe drinking water|Clean food|Toilet habits with support|Clean toys|Trusted adults and personal safety|Moving safely in class|Healthy habits revision",
        "Washing before meals|Covering coughs|Using a tissue|Clean clothes and shoes|Healthy snacks|Rest and sleep|Avoiding sharp objects|Avoiding hot surfaces|Walking safely indoors|Outdoor play safety|Reporting injuries|Healthy habits revision",
        "Personal hygiene|Tidy classroom|Safe play equipment|Holding an adult's hand near roads|Staying with trusted adults|Avoiding unknown substances|Food cleanliness|Drinking water|Sun and rain protection|Recognising danger|Classroom safety rules|Healthy habits celebration",
    ],
    "Creative Arts and Music": [
        "Exploring colours|Finger painting|Crayon marks|Tearing and pasting paper|Clapping to a beat|Familiar songs|Moving to music|Loud and soft sounds|Sounds from safe objects|Modelling dough|Free drawing|Art and music play",
        "Primary colours|Printing with safe objects|Sponge painting|Paper collage|Shapes with dough|Action songs|Fast and slow music|Keeping a beat|High and low sounds|Dancing with scarves|Drawing familiar objects|Creative revision",
        "Mixing colours|Broad-stroke painting|Picture collage|Decorating paper shapes|Exploring textures|Rhythm patterns|Group singing|Moving like animals|Art from safe recycled materials|Pretend play|Displaying artwork|Creative celebration",
    ],
    "Physical Development": [
        "Moving arms and legs|Walking with balance|Stopping and starting|Crawling and climbing safely|Rolling a soft ball|Throwing a soft ball|Kicking a soft ball|Picking up objects|Finger movements|Stacking large blocks|Action dancing|Movement revision",
        "Walking along a path|Stepping over low obstacles|Bending and stretching|Jumping with support|Rolling and chasing a ball|Pushing and pulling toys|Moving to rhythm|Balancing with support|Grasping and turning pages|Large peg and block play|Squeezing dough|Movement revision",
        "Walking in different directions|Running short distances safely|Jumping forward|Climbing low equipment safely|Catching a large ball with help|Kicking towards a target|Following movement instructions|Balancing on a marked path|Threading large safe beads|Using chunky crayons|Hand-eye coordination|Movement celebration",
    ],
    "Moral and Religious Education": [
        "Polite greetings|Saying please|Saying thank you|Being gentle|Caring for toys|Listening to others|Respecting caregivers|Kindness to friends|Keeping surroundings clean|Appreciating family|Words of gratitude|Kindness revision",
        "Telling the truth|Saying sorry|Forgiving with guidance|Sharing with others|Helping at home|Respecting elders|Caring for animals|Appreciating nature|Waiting patiently|Simple moral stories|Showing gratitude|Good behaviour revision",
        "Being helpful|Being honest|Being fair|Respecting differences|Caring for younger children|Using kind words|Taking care of toys|Respect during quiet time or prayer|Community helpers|Good manners|Choosing kind actions|Values celebration",
    ],
    "Early Digital Awareness": [
        "Everyday devices|Recognising a mobile phone|Recognising a television|Recognising a computer|Computer screen|Computer keyboard|Computer mouse|Listening to device audio|Watching an adult use a device|Caring for devices|Screen-time routines|Device awareness revision",
        "Recognising a tablet|Touchscreen with adult guidance|Simple learning app with help|Digital story listening|Pictures on a screen|Icons as pictures|Mouse use with support|Pressing a large key|Keeping devices away from water|Asking before device use|Taking turns with devices|Digital awareness revision",
        "Matching objects to screen pictures|Play and pause symbols|Recorded songs|Taking a picture with adult help|Devices show information|Using devices gently|Keeping devices clean and dry|Balancing screen and active play|Following device instructions|Asking trusted adults for help|Device-care revision|Technology discovery celebration",
    ],
}


TERM_TYPES = ("first", "second", "third")


def seed_playgroup_scheme(apps, schema_editor):
    EducationLevel = apps.get_model("learning", "EducationLevel")
    SchoolClass = apps.get_model("learning", "SchoolClass")
    Subject = apps.get_model("learning", "Subject")
    Term = apps.get_model("learning", "Term")
    Week = apps.get_model("learning", "Week")

    db = schema_editor.connection.alias

    nursery = EducationLevel.objects.using(db).filter(
        level_type="nursery"
    ).first()

    if not nursery:
        return

    playgroup = SchoolClass.objects.using(db).filter(
        education_level_id=nursery.id,
        name__iexact="Playgroup",
    ).first()

    if not playgroup:
        return

    for subject_name, term_topics in SCHEMES.items():
        subject = Subject.objects.using(db).filter(
            school_class_id=playgroup.id,
            name=subject_name,
        ).first()

        if not subject:
            continue

        for term_index, term_type in enumerate(TERM_TYPES):
            term = Term.objects.using(db).filter(
                subject_id=subject.id,
                term_type=term_type,
            ).first()

            if not term:
                continue

            topics = term_topics[term_index].split("|")

            for number, topic in enumerate(topics, start=1):
                Week.objects.using(db).update_or_create(
                    term_id=term.id,
                    number=number,
                    defaults={
                        "title": topic,
                        "overview": (
                            f"Children will explore {topic.lower()} through "
                            "guided, age-appropriate, play-based experiences."
                        ),
                        "activities": (
                            f"Introduce {topic.lower()} with real objects, "
                            "pictures, songs and demonstrations. Allow children "
                            "to explore through talking, movement, sorting, "
                            "drawing or pretend play. Observe participation "
                            "and provide positive support."
                        ),
                    },
                )


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0003_create_nursery_curriculum"),
        ("learning", "0014_curriculummaterial"),
    ]

    operations = [
        migrations.RunPython(
            seed_playgroup_scheme,
            migrations.RunPython.noop,
        ),
    ]
