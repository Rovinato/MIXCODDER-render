# <uygulama_adı>/migrations/000X_parca_state_only.py
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ("Uygulama", "0005_alter_musteri_options"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],  # DB zaten ALTER edildi, SQL göndermiyoruz
            state_operations=[
                migrations.AddField(
                    model_name="parca",
                    name="oem_kodu",
                    field=models.CharField(max_length=50, null=True, blank=True, db_column="oem_kodu"),
                ),
                migrations.AddField(
                    model_name="parca",
                    name="model_uyumlulugu",
                    field=models.CharField(max_length=255, null=True, blank=True, db_column="model_uyumlulugu"),
                ),
                migrations.AddField(
                    model_name="parca",
                    name="uretim_ulkesi",
                    field=models.CharField(max_length=50, null=True, blank=True, db_column="uretim_ulkesi"),
                ),
                migrations.AddField(
                    model_name="parca",
                    name="minimum_stok_seviyesi",
                    field=models.IntegerField(default=5, db_column="minimum_stok_seviyesi"),
                ),
                migrations.AddField(
                    model_name="parca",
                    name="alis_fiyati",
                    field=models.DecimalField(max_digits=10, decimal_places=2, default=0, db_column="alis_fiyati"),
                ),
            ],
        ),
    ]
