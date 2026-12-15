
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('tech', '0003_techlesson_price_techlessonresource_price_and_more'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='TechCodeExample',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('title', models.CharField(max_length=200)),
                (
                    'language',
                    models.CharField(
                        choices=[
                            ('html', 'HTML'),
                            ('css', 'CSS'),
                            ('javascript', 'JavaScript'),
                            ('python', 'Python'),
                            ('sql', 'SQL'),
                            ('json', 'JSON'),
                            ('bash', 'Bash'),
                            ('other', 'Other'),
                        ],
                        default='javascript',
                        max_length=20,
                    ),
                ),
                ('description', models.TextField(blank=True)),
                ('code', models.TextField()),
                ('explanation', models.TextField(blank=True)),
                ('order', models.PositiveIntegerField(default=0)),
                ('published', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'lesson',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='code_examples',
                        to='tech.techlesson',
                    ),
                ),
            ],
            options={
                'ordering': ['order', 'id'],
            },
        ),

        migrations.CreateModel(
            name='TechPracticeExercise',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('title', models.CharField(max_length=200)),
                ('instructions', models.TextField()),
                (
                    'language',
                    models.CharField(
                        choices=[
                            ('html', 'HTML'),
                            ('css', 'CSS'),
                            ('javascript', 'JavaScript'),
                            ('python', 'Python'),
                            ('sql', 'SQL'),
                            ('json', 'JSON'),
                            ('bash', 'Bash'),
                            ('other', 'Other'),
                        ],
                        default='javascript',
                        max_length=20,
                    ),
                ),
                ('starter_code', models.TextField(blank=True)),
                ('expected_output', models.TextField(blank=True)),
                ('hint', models.TextField(blank=True)),
                ('solution_code', models.TextField(blank=True)),
                ('order', models.PositiveIntegerField(default=0)),
                ('published', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'lesson',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='practice_exercises',
                        to='tech.techlesson',
                    ),
                ),
            ],
            options={
                'ordering': ['order', 'id'],
            },
        ),

        migrations.CreateModel(
            name='TechStudentProject',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('title', models.CharField(max_length=200)),
                (
                    'language',
                    models.CharField(
                        choices=[
                            ('html', 'HTML'),
                            ('css', 'CSS'),
                            ('javascript', 'JavaScript'),
                            ('python', 'Python'),
                            ('sql', 'SQL'),
                            ('json', 'JSON'),
                            ('bash', 'Bash'),
                            ('other', 'Other'),
                        ],
                        default='javascript',
                        max_length=20,
                    ),
                ),
                ('code', models.TextField(blank=True)),
                ('description', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'lesson',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='student_projects',
                        to='tech.techlesson',
                    ),
                ),
                (
                    'student',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='tech_projects',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                'ordering': ['-updated_at'],
            },
        ),
    ]
