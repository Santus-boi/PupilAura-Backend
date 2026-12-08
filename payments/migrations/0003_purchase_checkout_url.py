
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("payments", "0002_alter_purchase_gateway"),
    ]

    operations = [
        migrations.AddField(
            model_name="purchase",
            name="checkout_url",
            field=models.URLField(
                blank=True,
                max_length=1000,
            ),
        ),
    ]
