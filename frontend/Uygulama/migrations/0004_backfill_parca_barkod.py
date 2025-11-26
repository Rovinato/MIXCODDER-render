# -*- coding: utf-8 -*-
from django.db import migrations, connection, transaction, IntegrityError
import secrets


def ensure_column_and_index():
    """
    parca.barkod_no kolonunu ve unique index'i garanti eder.
    SQLite ve PostgreSQL uyumlu.
    """
    with connection.cursor() as cur:
        vendor = connection.vendor

        # Kolon var mı?
        if vendor == "sqlite":
            cur.execute("PRAGMA table_info('parca');")
            cols = [row[1] for row in cur.fetchall()]  # [cid, name, ...]
            if "barkod_no" not in cols:
                cur.execute("ALTER TABLE parca ADD COLUMN barkod_no TEXT;")
        else:
            # PostgreSQL
            cur.execute("ALTER TABLE parca ADD COLUMN IF NOT EXISTS barkod_no VARCHAR(32);")

        # Unique index
        cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_parca_barkod_no ON parca(barkod_no);")


def gen_barkod(length: int = 12, prefix: str = "") -> str:
    digits_needed = max(0, length - len(prefix))
    body = "".join(secrets.choice("0123456789") for _ in range(digits_needed))
    return f"{prefix}{body}"


def forwards(apps, schema_editor):
    ensure_column_and_index()

    # 1) Doldurulması gereken satırların id'lerini al
    ids = []
    with connection.cursor() as cur:
        cur.execute(
            "SELECT parca_id FROM parca WHERE barkod_no IS NULL OR barkod_no = ''"
        )
        ids = [row[0] for row in cur.fetchall()]

    # 2) Her satır için barkod üret ve UPDATE yap (çakışma olursa yeniden dene)
    with connection.cursor() as cur:
        for pk in ids:
            for _ in range(10):
                candidate = gen_barkod(12)
                try:
                    with transaction.atomic():
                        cur.execute(
                            """
                            UPDATE parca
                               SET barkod_no = %s
                             WHERE parca_id = %s
                               AND (barkod_no IS NULL OR barkod_no = '')
                            """,
                            [candidate, pk],
                        )
                    break  # başarılı
                except IntegrityError:
                    # Unique çakıştı; yeniden dene
                    continue
            # 10 deneme de olmadıysa bırakıyoruz; index ikinci tekrarına izin vermez.


def backwards(apps, schema_editor):
    # Geri alma yapmıyoruz.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("Uygulama", "0003_musteri_public_id"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
