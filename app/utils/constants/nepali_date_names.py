"""
Centralized constants for Nepali month and weekday names, including common variants.
"""

# Primary names for verbalization (12-month standard)
NEPALI_MONTHS_PRIMARY = [
    "बैशाख", "जेठ", "असार", "श्रावण", "भाद्र", "आश्विन",
    "कार्तिक", "मंसिर", "पुस", "माघ", "फाल्गुन", "चैत"
]

# Mapping of all variants to their 1-12 month index
NEPALI_MONTH_MAP = {
    "बैशाख": 1,
    "जेठ": 2, "जेष्ठ": 2,
    "असार": 3,
    "श्रावण": 4, "साउन": 4,
    "भाद्र": 5, "भदौ": 5,
    "आश्विन": 6, "असोज": 6, "आशोज": 6,
    "कार्तिक": 7,
    "मंसिर": 8, "मङ्सिर": 8,
    "पुस": 9, "पुष": 9,
    "माघ": 10,
    "फाल्गुन": 11, "फागुन": 11,
    "चैत": 12, "चैत्र": 12
}

# Gregorian Month Names in Nepali
NEPALI_MONTHS_GREGORIAN = [
    "जनवरी", "फेब्रुअरी", "मार्च", "अप्रिल", "मे", "जुन",
    "जुलाई", "अगस्त", "सेप्टेम्बर", "अक्टोबर", "नोभेम्बर", "डिसेम्बर"
]

# Primary weekdays
NEPALI_WEEKDAYS_PRIMARY = [
    "आइतबार", "सोमबार", "मङ्गलबार", "बुधबार", "बिहिबार", "शुक्रबार", "शनिबार"
]

# Weekday variants for expansion
NEPALI_WEEKDAY_VARIANTS = {
    "आइत": "आइतबार",
    "सोम": "सोमबार",
    "मंगल": "मङ्गलबार",
    "मङ्गल": "मङ्गलबार",
    "मङ्गलवार": "मङ्गलबार",
    "बुध": "बुधबार",
    "बिही": "बिहिबार",
    "बिहीबार": "बिहिबार",
    "शुक्र": "शुक्रबार",
    "शनि": "शनिबार"
}