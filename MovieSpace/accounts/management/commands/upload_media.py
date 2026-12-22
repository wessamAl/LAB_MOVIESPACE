from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Copy the local media folder to Cloudflare R2, keeping the file names.'

    def handle(self, *args, **options):
        if not settings.STORAGES['default']['BACKEND'].startswith('storages.'):
            raise CommandError('Fill in the R2_ values in .env first.')

        root = Path(settings.MEDIA_ROOT)
        files = sorted(path for path in root.rglob('*') if path.is_file())
        if not files:
            raise CommandError(f'No files found in {root}')

        uploaded = skipped = 0
        for path in files:
            name = path.relative_to(root).as_posix()
            if default_storage.exists(name):
                skipped += 1
                continue
            with path.open('rb') as source:
                default_storage.save(name, File(source))
            uploaded += 1
            self.stdout.write(f'Uploaded {name}')

        self.stdout.write(self.style.SUCCESS(
            f'Done: {uploaded} uploaded, {skipped} already there.'
        ))
