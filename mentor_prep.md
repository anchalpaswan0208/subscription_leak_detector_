# Subscription Leak Detector — Mentor Presentation Prep

## 1. The One-Line Pitch (say this first)

"It's an AI/ML-powered web app that reads a user's bank statement, automatically detects recurring subscriptions — even when merchant names are messy — flags which ones are likely being wasted with an explainable risk score, tracks silent price increases, and learns from user feedback over time."

---

## 2. Problem Statement

**Say it like this:**

"Bank statements list transactions in short, inconsistent text — the same Netflix subscription might appear as 'NETFLIX.COM 8829 CA' one month and 'NETFLIX*STREAM' the next. This makes it genuinely hard for a person to manually spot which charges are recurring, which have quietly increased in price, or which they're no longer using. Existing budgeting apps only show total spending by category — none of them tell you 'you're paying for this but haven't used it in months' or 'this price went up 20% without you noticing.' So there's a real, unaddressed gap: no tool combines recurring-charge detection, price-creep tracking, and explainable cancel recommendations, built directly from a person's own bank statement."

**Supporting stats (if asked "why does this matter"):**
- 42% of consumers have forgotten about a subscription while still being charged (West Monroe/Canopy, 2025)
- Americans waste $15.5B annually on forgotten subscriptions (SubStop, 2026)
- 89% of consumers underestimate their own subscription spending (West Monroe, 2025)

---

## 3. Literature Review — Research Papers, Authors, and What You Took From Each

Be ready to name these clearly. For each: **who**, **what they did**, **what you specifically borrowed**, **what they didn't cover (the gap)**.

### Paper 1: Toran et al. (2023)
**Title:** "Scalable and Weakly Supervised Bank Transaction Classification" (arXiv:2305.18430)
- **What they did:** Used weak supervision + NLP embeddings + deep neural networks to classify bank transactions without needing large labeled datasets.
- **What you took:** The core idea that you don't need heavy labeled datasets or deep learning to handle messy transaction text — lightweight NLP techniques are enough. This shaped your decision to use fuzzy matching instead of a neural classifier.
- **Gap:** Stops at general categorization — no recurrence or subscription detection.

### Paper 2: Aluffi et al. (2025)
**Title:** "Categorising SME Bank Transactions with Machine Learning and Synthetic Data Generation" (arXiv:2508.05425)
- **What they did:** Used synthetic data generation to train transaction classifiers for business (SME) transactions, since labeled real data was scarce.
- **What you took:** Directly inspired your synthetic bank-statement generator (built with Faker) — since you don't have access to real bank statements either, generating realistic fake data with known ground truth is a legitimate, research-backed testing approach.
- **Gap:** Built for business transactions, not personal consumer subscriptions.

### Paper 3: "How Early Is Early Enough? Observation-Window Sufficiency in Subscription Churn Prediction" (2026, arXiv:2607.00473)
- **What they did:** Studied how much transaction history is needed before a churn/cancellation prediction becomes reliable.
- **What you took:** This shaped your decision to require at least 3 transactions before flagging something as "recurring" — avoiding false positives from a single coincidental charge. (Also explains why your system currently under-detects annual subscriptions — only 2 data points in 18 months isn't enough by this same logic.)
- **Gap:** Assumes access to the subscription provider's internal usage data, not a third-party bank statement.

### Paper 4: "Explainability, Risk Modeling, and Segmentation-Based Churn Prediction" (2025, arXiv:2510.11604)
- **What they did:** Proposed explainable, interpretable risk-scoring models instead of black-box churn predictions.
- **What you took:** The core philosophy behind your risk score — instead of a plain yes/no flag, you give a confidence percentage plus a human-readable reason (e.g., "price increased 27% over time; confirmed recurring pattern"). This is directly modeled on their explainability-first approach.
- **Gap:** Built for the subscription provider's retention team, not for the consumer to self-diagnose their own spending.

### Paper 5: "Machine Learning as a Tool for Assessment and Management of Fraud Risk in Banking Transactions" (2025, MDPI)
- **What they did:** Surveyed ML models (XGBoost, Random Forest, SVM) for fraud/anomaly detection in banking transactions.
- **What you took:** General background on how classical ML models (not deep learning) are commonly and successfully applied to banking transaction data — reinforced your choice of Logistic Regression/rule-based scoring over a neural network.
- **Gap:** Focused on fraud detection, not recurring-charge or subscription identification.

### Paper 6: García-Méndez et al.
**Title:** "Identifying Banking Transaction Descriptions via Support Vector Machine Short-Text Classification Based on a Specialized Labelled Corpus" (arXiv:2404.08664)
- **What they did:** Used SVM with a Jaccard-distance similarity detector to classify short, cryptic bank transaction text.
- **What you took:** Final confirmation that classical ML (not deep learning) is the right, defensible choice for short/cryptic transaction text — directly validated your fuzzy-matching + classical-classifier approach.
- **Gap:** Classifies into general spending categories only — no recurrence detection, no price tracking.

**The one-sentence summary tying it together (say this after listing the papers):**
"Each paper solved one piece of the puzzle — text classification, synthetic data, churn windows, or explainability — but none combined them into one system. We took the best idea from each and integrated them into a single pipeline, which is exactly the gap we identified."

---

## 4. Research Gap (the "why does this project need to exist")

Two categories of prior work exist:
1. **Transaction classification studies** — good at categorizing text, but don't detect recurrence or subscriptions at all.
2. **Churn/risk-prediction studies** — good at explainable risk scores, but built from the company's side (e.g., Netflix predicting who'll cancel), not from the consumer's own bank statement.

**Nobody combines:** merchant name resolution + recurrence detection + price-creep tracking + explainable consumer-facing risk scoring + a savings simulator, built entirely from a person's own transaction data. That's your project.

---

## 5. Objectives

1. Automatically detect recurring subscriptions from raw bank statement data
2. Resolve inconsistent/messy merchant names into a single clean entity
3. Track silent price increases over time per subscription
4. Generate an explainable, confidence-scored "cancel-risk" flag
5. Provide an interactive savings simulator for hypothetical cancellations
6. Improve accuracy over time via a user feedback loop (active learning)

---

## 6. Proposed Solution / Methodology (the actual pipeline)

Explain it as 5 steps:

1. **Data Ingestion & Cleaning** — user uploads CSV; text is normalized (lowercase, strip IDs/codes, remove generic words)
2. **Merchant Entity Resolution** — fuzzy matching (RapidFuzz) groups messy name variants ("NETFLIX.COM" / "NETFLIX*STREAM") into one canonical merchant
3. **Recurrence Detection** — statistical analysis of transaction date gaps and amount stability determines if a merchant is a genuine subscription
4. **Explainable Risk Scoring** — a rule-based scoring system (price stability, price increase %, days since last charge) generates a 0–1 risk score with a plain-English reason
5. **Dashboard + Feedback Loop** — results are shown with a price-history chart and savings simulator; user feedback (confirm/cancel) adjusts future risk scores for that merchant

**If asked "is this actually working, not just a plan":** Yes — say so directly. "This isn't just a proposal, it's a working prototype. I've built and tested the full pipeline end-to-end: Django backend, MySQL database, the ML pipeline, a REST API, a working frontend with authentication, and I've validated it against a synthetic dataset with known ground truth."

---

## 7. Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Frontend | HTML5, CSS3, JavaScript, Chart.js | Lightweight, no heavy framework needed for this scope |
| Backend | Python, Django, Django REST Framework | Fast to build, strong ORM, built-in admin panel and auth |
| Database | MySQL | Relational structure fits well (users → subscriptions → transactions → price history) |
| ML/NLP | Pandas, RapidFuzz, Scikit-learn, NumPy | Classical ML — explainable, doesn't need large training data |
| Prototyping | Jupyter Notebook | Used to build and validate the ML pipeline before moving it into Django |
| Testing Data | Faker (synthetic data generation) | No access to real bank statements; synthetic data with known ground truth lets us measure precision/recall |

---

## 8. Why No Deep Learning? (be ready for this question)

**Say this confidently, it's a strength not a gap:**

"We deliberately chose classical ML over deep learning for two reasons. First, our data per user is small — one person's bank statement, not millions of rows — deep learning needs much more data to outperform simpler methods. Second, explainability was a core requirement; we need to *tell* the user why something is flagged, and classical models like rule-based scoring or logistic regression are far easier to explain than a neural network's internal weights. This is also backed by our literature review — the García-Méndez and Toran papers both confirm classical ML works well for exactly this kind of short, messy transaction text."

**If pushed further:** "Deep learning-based merchant name embeddings are listed in our future scope as a natural next step once we have more real-world data."

---

## 9. Advantages of This Project

1. Solves a genuinely underserved problem — no existing tool combines all these features for the consumer
2. Explainable, not a black box — every risk score comes with a plain-English reason
3. Works with just a CSV — no complex bank integration needed to get value
4. Learns over time — feedback loop measurably improves future scoring
5. Validated, not just theoretical — tested against ground-truth data with real precision/recall numbers
6. Multi-user, secure — proper authentication and data isolation per user

---

## 10. Limitations (own these confidently — panels respect honesty here)

1. **Manual CSV upload only** — no live bank API integration yet; user has to export and upload the file themselves
2. **Can't verify actual usage** — the system infers "you're probably not using this" from payment patterns, but doesn't know for certain (no way to check app usage, login activity, etc.)
3. **Annual/low-frequency subscriptions are harder to detect** — with only 18 months of data, an annual subscription only shows 2 charges, which isn't statistically enough to confidently confirm a pattern (this is directly informed by the churn-window research paper)
4. **Merchant abbreviations rely on a small manual dictionary** — e.g. "AMZN" → "Amazon" is hardcoded, not learned automatically
5. **Feedback loop is per-merchant, per-user** — it doesn't yet generalize learned patterns across different users

---

## 11. Future Scope

1. Direct bank API integration (e.g., Account Aggregator/Plaid-style) for automatic, real-time tracking instead of manual CSV upload
2. Deep learning–based merchant name embeddings for smarter matching, replacing fuzzy string matching
3. Mobile app with push notifications for price increases
4. Multi-user/family account support — detect duplicate subscriptions across linked accounts
5. Crowdsourced, anonymized price benchmarking ("most people pay ₹199 for this, you pay ₹249")
6. Generalizing the feedback loop into a properly trained classifier (Logistic Regression/Random Forest) across all users' feedback, not just per-merchant rule adjustments

---

## 12. Evaluation Results (have these numbers ready)

Tested against a synthetic dataset (6 known recurring merchants, ~177 total transactions):
- **Precision: 100%** — zero false positives among 71 total merchant clusters
- **Recall: ~83%** — 5 of 6 known subscriptions correctly detected; the one miss was the annual subscription (explained above, a known and explainable limitation)
- **Feedback loop validated** — after marking a subscription "want to cancel," its risk score measurably increased on the next upload, with the reasoning text reflecting the adjustment

---

## 13. Anticipated Tricky Questions + Ready Answers

**Q: "Why should I trust a fuzzy-matching threshold you picked yourself?"**
A: "We didn't pick it blindly — we iteratively tested different similarity scorers (token_sort_ratio, WRatio, partial_ratio) and thresholds against our known ground-truth data, and picked the combination that gave 100% precision on our validation set. It's an empirically tuned decision, not an arbitrary one."

**Q: "How is this different from apps like Walnut or Money Manager?"**
A: "Those apps show total spending by category. None of them specifically detect recurring subscriptions from messy transaction text, track silent price increases over time, or give an explainable reason for why something might be worth cancelling. We validated this gap directly through our literature review — no existing academic work or product combines all of these."

**Q: "Is this actually built, or just a plan?"**
A: "It's a fully working prototype — backend, database, ML pipeline, frontend, authentication, all functional and pushed to GitHub. I can demo it live right now if you'd like."

**Q: "What was the hardest technical challenge?"**
A: "Merchant name matching. Early on, our fuzzy matching either merged unrelated companies together or failed to merge real variants of the same subscription — like 'NETFLIX COM' and 'NETFLIX STREAM' not matching because they share only one word. We solved it by cleaning generic business words first, comparing primary brand tokens instead of full strings, and adding a small manual abbreviation dictionary for cases like 'AMZN' → 'Amazon' that no algorithm can infer on its own."

---

## 14. If He Asks for a Live Demo — Your Script

1. Show the login page → sign up/log in (mention authentication + multi-user data isolation)
2. Upload the synthetic CSV → narrate: "this simulates a real, messy bank statement"
3. Point at results → highlight risk scores and plain-English reasoning
4. Click a subscription card → show the price-history chart, call out the price increase specifically
5. Use the savings simulator → check boxes, show the live total updating
6. Click "Want to cancel" on a subscription
7. Re-upload the same CSV → show the risk score/reasoning changed, proving the feedback loop works
8. Briefly show the Django admin panel → proves real data persistence, not a mockup
