import pandas as pd
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.permissions import AllowAny
from ml_pipeline.categorize import categorize_merchant
from ml_pipeline.clean import clean_dataframe
from ml_pipeline.cluster import apply_clustering
from ml_pipeline.recurrence import detect_recurring_clusters
from ml_pipeline.risk_score import score_recurring_clusters, calculate_annual_cost
from ml_pipeline.recommend import generate_feedback, canonical_name, CATEGORY_OVERRIDE  # NEW

from merchants.models import Merchant
from .models import Transaction
from subscriptions.models import Subscription, PriceHistory, UsageLog  # NEW: UsageLog


from rest_framework.authentication import SessionAuthentication

class UploadStatementView(APIView):
    parser_classes = [MultiPartParser]
    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            df = pd.read_csv(file_obj)
            df["date"] = pd.to_datetime(df["date"])
        except Exception as e:
            return Response({"error": f"Could not read CSV: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user if request.user.is_authenticated else User.objects.filter(is_superuser=True).first()
        if user is None:
            return Response({"error": "No user available to save data under"}, status=status.HTTP_400_BAD_REQUEST)

        # Run the full ML pipeline
        df = clean_dataframe(df)
        df = apply_clustering(df)
        cluster_stats = detect_recurring_clusters(df)
        recurring = score_recurring_clusters(cluster_stats, df)

        # --- Save every transaction, linked to a Merchant ---
        cluster_to_merchant = {}
        for cluster_id in df["cluster_id"].unique():
            display_name = df[df["cluster_id"] == cluster_id]["cleaned_text"].mode()[0]
            merchant, _ = Merchant.objects.get_or_create(canonical_name=display_name)
            cluster_to_merchant[cluster_id] = merchant

        for _, row in df.iterrows():
            merchant = cluster_to_merchant[row["cluster_id"]]
            Transaction.objects.create(
                user=user,
                raw_merchant_text=row["raw_merchant_text"],
                cleaned_merchant_name=row["cleaned_text"],
                merchant=merchant,
                amount=row["amount"],
                date=row["date"].date(),
                is_recurring_candidate=bool(row["cluster_id"] in recurring["cluster_id"].values),
            )

        # --- Save recurring clusters as Subscriptions + price history ---
        results = []
        # Build a lookup of past feedback per merchant name, for this user
        from subscriptions.models import UserFeedback
        from ml_pipeline.risk_score import adjust_score_with_feedback

        past_feedback = UserFeedback.objects.filter(user=user).select_related('subscription__merchant')
        feedback_lookup = {}
        for fb in past_feedback:
            merchant_name = fb.subscription.merchant.canonical_name
            feedback_lookup.setdefault(merchant_name, []).append(fb.feedback_type)

        # NEW: count subscriptions per category, for the overlap message
        category_counts = {}
        for _, r in recurring.iterrows():
            m = cluster_to_merchant[r["cluster_id"]]
            cat, _kw = categorize_merchant(m.canonical_name)
            if cat == "excluded":
                continue
            group = CATEGORY_OVERRIDE.get(canonical_name(m.canonical_name), cat)
            category_counts[group] = category_counts.get(group, 0) + 1

        for _, row in recurring.iterrows():
            merchant = cluster_to_merchant[row["cluster_id"]]
            category, matched_keyword = categorize_merchant(merchant.canonical_name)
            if category == "excluded":
                continue  # skip rent, EMI, etc. — not a subscription
            if row["gap_mean_days"] <= 10:
                frequency = "weekly"
            elif row["gap_mean_days"] <= 45:
                frequency = "monthly"
            else:
                frequency = "annual"

            adjusted_score, adjustment_note = adjust_score_with_feedback(
                row["risk_score"], merchant.canonical_name, feedback_lookup
            )

            subscription, _ = Subscription.objects.update_or_create(
                user=user,
                merchant=merchant,
                defaults={
                    "first_seen": row["first_seen"].date(),
                    "last_seen": row["last_seen"].date(),
                    "frequency": frequency,
                    "avg_amount": row["amount_mean"],
                    "status": "flagged",
                    "risk_score": adjusted_score,
                    "confidence_score": 1.0,
                }
            )

            # Save one price-history entry per transaction in this cluster
            cluster_txns = df[df["cluster_id"] == row["cluster_id"]]
            for _, txn in cluster_txns.iterrows():
                PriceHistory.objects.create(
                    subscription=subscription,
                    amount=txn["amount"],
                    date=txn["date"].date(),
                )

            # NEW: --- Automatic feedback ---
            canon = canonical_name(merchant.canonical_name)
            fb_category = CATEGORY_OVERRIDE.get(canon, category)

            latest_usage = (UsageLog.objects
                            .filter(user=user, merchant_name__iexact=canon)
                            .order_by("-month").first())
            hours = latest_usage.hours_used if latest_usage else None

            sorted_txns = cluster_txns.sort_values("date")
            first_amt = float(sorted_txns["amount"].iloc[0])
            last_amt = float(sorted_txns["amount"].iloc[-1])
            price_increase_pct = ((last_amt - first_amt) / first_amt * 100) if first_amt > 0 else 0

            auto_feedback = generate_feedback(
                name=canon,
                category=fb_category,
                monthly_cost=float(calculate_annual_cost(row)) / 12,
                hours_last_30d=hours,
                price_increase_pct=price_increase_pct,
                overlap_count=category_counts.get(fb_category, 0),
            )

            results.append({
                "id": subscription.id,
                "merchant": merchant.canonical_name,
                "avg_amount": round(float(row["amount_mean"]), 2),
                "annual_cost": round(float(calculate_annual_cost(row)), 2),
                "risk_score": float(adjusted_score),
                "risk_reasons": row["risk_reasons"] + f" ({adjustment_note})" if adjustment_note != "no prior feedback" else row["risk_reasons"],
                "auto_feedback": auto_feedback,  # NEW
            })

        return Response({"subscriptions": results, "saved": True}, status=status.HTTP_200_OK)