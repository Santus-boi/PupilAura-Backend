
from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0009_remove_legacy_learning_dependencies"),
    ]

    operations = [
        migrations.AddField(
            model_name="nurseryclass",
            name="price",
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                help_text=(
                    "Enrollment fee in Nigerian Naira. "
                    "Use 0 for free enrollment."
                ),
                max_digits=10,
            ),
        ),
        migrations.AddConstraint(
            model_name="nurseryclass",
            constraint=models.CheckConstraint(
                condition=Q(price__gte=0),
                name="nursery_class_price_nonnegative",
            ),
        ),
    ]
