SUBSCRIPTION_CATEGORIES = {
    "entertainment": ["netflix", "hotstar", "spotify", "prime", "disney", "youtube", "sonyliv", "zee5", "apple music", "jiocinema"],
    "saas": ["adobe", "microsoft", "google", "dropbox", "canva", "notion", "chatgpt", "openai", "figma", "zoom"],
    "fitness": ["cult", "gym", "fit", "yoga"],
    "news_education": ["newspaper", "magazine", "udemy", "coursera", "byju", "unacademy", "kindle"],
}

NON_SUBSCRIPTION_KEYWORDS = [
    "rent", "emi", "loan", "insurance", "electricity", "water bill",
    "school fee", "tuition fee", "mutual fund", "sip", "credit card bill", "mortgage"
]

def categorize_merchant(cleaned_text):
    text_lower = cleaned_text.lower()

    for keyword in NON_SUBSCRIPTION_KEYWORDS:
        if keyword in text_lower:
            return "excluded", keyword

    for category, keywords in SUBSCRIPTION_CATEGORIES.items():
        for keyword in keywords:
            if keyword in text_lower:
                return category, keyword

    return "uncertain", None