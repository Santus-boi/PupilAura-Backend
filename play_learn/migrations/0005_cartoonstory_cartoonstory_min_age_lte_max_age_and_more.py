
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('play_learn', '0004_playgame_url_name'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.AddConstraint(
                    model_name='cartoonstory',
                    constraint=models.CheckConstraint(
                        condition=models.Q(min_age__lte=models.F('max_age')),
                        name='cartoonstory_min_age_lte_max_age',
                    ),
                ),
                migrations.AddConstraint(
                    model_name='gameattempt',
                    constraint=models.CheckConstraint(
                        condition=models.Q(score__lte=models.F('max_score')),
                        name='gameattempt_score_lte_max_score',
                    ),
                ),
                migrations.AddConstraint(
                    model_name='playgame',
                    constraint=models.CheckConstraint(
                        condition=models.Q(min_age__lte=models.F('max_age')),
                        name='playgame_min_age_lte_max_age',
                    ),
                ),
            ],
        ),
    ]
