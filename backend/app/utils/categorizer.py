"""
Rule-based smart categorization for expenses.
Falls back gracefully when no rule matches.
"""
from typing import Optional

CATEGORY_RULES: dict[str, list[str]] = {
    "Food & Dining": [
        "restaurant", "cafe", "coffee", "pizza", "burger", "food", "lunch", "dinner",
        "breakfast", "snack", "grocery", "supermarket", "bakery", "sushi", "dine",
        "meal", "eat", "kfc", "mcdonald", "starbucks", "subway", "swiggy", "zomato",
        "uber eats", "doordash", "takeout", "takeaway",
    ],
    "Transport": [
        "uber", "lyft", "taxi", "bus", "metro", "train", "fuel", "petrol", "gas station",
        "parking", "toll", "cab", "ride", "ola", "rapido", "transport", "fare", "ticket",
        "flight", "airport", "railway",
    ],
    "Shopping": [
        "amazon", "flipkart", "daraz", "walmart", "target", "ebay", "clothes", "shoes",
        "shopping", "mall", "store", "purchase", "buy", "order", "delivery", "apparel",
        "fashion", "electronics", "gadget",
    ],
    "Utilities": [
        "electricity", "water", "internet", "wifi", "broadband", "phone bill", "mobile",
        "bill", "utility", "nea", "ntc", "ncell", "netflix", "spotify", "subscription",
        "insurance", "maintenance", "repair",
    ],
    "Health & Medical": [
        "hospital", "clinic", "doctor", "medicine", "pharmacy", "medical", "health",
        "dental", "eye", "prescription", "lab", "test", "vaccine", "gym", "fitness",
        "therapy",
    ],
    "Entertainment": [
        "movie", "cinema", "concert", "show", "event", "game", "steam", "xbox",
        "playstation", "netflix", "party", "bar", "pub", "club", "bowling", "sport",
        "fun", "leisure",
    ],
    "Travel": [
        "hotel", "airbnb", "booking", "trip", "travel", "vacation", "tour", "resort",
        "hostel", "visa", "passport", "luggage",
    ],
    "Education": [
        "tuition", "school", "college", "university", "course", "book", "library",
        "udemy", "coursera", "class", "training", "workshop", "seminar", "exam",
        "certification",
    ],
    "Housing & Rent": [
        "rent", "house", "apartment", "flat", "landlord", "mortgage", "lease",
        "property", "room", "accommodation",
    ],
    "Personal Care": [
        "salon", "haircut", "barber", "spa", "beauty", "cosmetic", "skincare",
        "personal", "hygiene", "laundry",
    ],
    "Investment": [
        "investment", "stock", "mutual fund", "crypto", "bitcoin", "savings",
        "deposit", "fund", "portfolio",
    ],
}


def categorize_expense(title: str, description: Optional[str] = None) -> str:
    """Return the best-matching category for an expense based on keywords."""
    text = f"{title} {description or ''}".lower()

    best_category = "Other"
    best_score = 0

    for category, keywords in CATEGORY_RULES.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > best_score:
            best_score = score
            best_category = category

    return best_category
