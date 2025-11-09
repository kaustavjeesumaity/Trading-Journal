# Generated manually on 2025-11-04

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('trades', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='trade',
            name='risk_amount',
            field=models.DecimalField(blank=True, decimal_places=2, help_text='Amount risked on this trade (for R-multiple calculation)', max_digits=10, null=True),
        ),
    ]
