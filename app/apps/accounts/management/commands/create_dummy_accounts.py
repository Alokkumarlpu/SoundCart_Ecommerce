from django.core.management.base import BaseCommand
from apps.accounts.models import User


class Command(BaseCommand):
    help = 'Create dummy test accounts for quick login'

    def handle(self, *args, **options):
        test_accounts = [
            {
                'email': 'admin@soundkart.com',
                'password': 'admin123',
                'user_type': User.USER_TYPE_ADMIN,
            },
            {
                'email': 'shopkeeper@soundkart.com',
                'password': 'shop123',
                'user_type': User.USER_TYPE_SHOPKEEPER,
            },
            {
                'email': 'user@soundkart.com',
                'password': 'user123',
                'user_type': User.USER_TYPE_USER,
            },
        ]

        for account_data in test_accounts:
            user, created = User.objects.get_or_create(
                email=account_data['email'],
                defaults={
                    'user_type': account_data['user_type'],
                    'is_active': True,
                }
            )

            if created:
                user.set_password(account_data['password'])
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f"✓ Created {account_data['user_type']}: {account_data['email']} (password: {account_data['password']})"
                    )
                )
            else:
                user.user_type = account_data['user_type']
                user.is_active = True
                user.set_password(account_data['password'])
                user.save(update_fields=['user_type', 'is_active', 'password'])
                self.stdout.write(
                    self.style.SUCCESS(
                        f"✓ Updated {account_data['email']} (password reset)"
                    )
                )

        self.stdout.write(self.style.SUCCESS('\n✅ Dummy accounts setup complete!'))
