from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.management import call_command
import getpass


class Command(BaseCommand):
    help = 'Create a superuser with default credentials or interactive input'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Username for the superuser',
        )
        parser.add_argument(
            '--email',
            type=str,
            help='Email for the superuser',
        )
        parser.add_argument(
            '--password',
            type=str,
            help='Password for the superuser',
        )
        parser.add_argument(
            '--default',
            action='store_true',
            help='Create superuser with default credentials (admin/admin)',
        )

    def handle(self, *args, **options):
        if options['default']:
            # Create superuser with default credentials
            username = 'admin'
            email = 'admin@topstory.com'
            password = 'admin'
            
            if User.objects.filter(username=username).exists():
                self.stdout.write(
                    self.style.WARNING(f'Superuser "{username}" already exists')
                )
                return
            
            User.objects.create_superuser(username, email, password)
            self.stdout.write(
                self.style.SUCCESS(
                    f'Superuser "{username}" created successfully with default credentials'
                )
            )
            self.stdout.write(
                self.style.WARNING(
                    'Please change the default password in production!'
                )
            )
        else:
            # Interactive superuser creation
            try:
                call_command('createsuperuser')
            except KeyboardInterrupt:
                self.stdout.write(
                    self.style.ERROR('Superuser creation cancelled')
                )
