import pandas as pd
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from subscriptions.models import UsageLog


class Command(BaseCommand):
    help = "Load synthetic usage CSV for a user"

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("csv_path")

    def handle(self, *args, **opts):
        user = User.objects.get(username=opts["username"])
        df = pd.read_csv(opts["csv_path"])

        # delete old synthetic rows so running twice doesn't duplicate data
        UsageLog.objects.filter(user=user, source="synthetic").delete()

        UsageLog.objects.bulk_create([
            UsageLog(
                user=user,
                merchant_name=r.merchant,
                month=r.month,
                hours_used=r.hours_used,
            )
            for r in df.itertuples()
        ])
        self.stdout.write(f"Loaded {len(df)} rows for {user.username}")