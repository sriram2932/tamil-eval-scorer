"""Word lists used by the checks.

These are small hand-written lists, not a dictionary. They cover the
markers that show up most often when a model drifts between formal
written Tamil, colloquial spoken Tamil and Tanglish (Tamil written in
Latin letters). A word missing from a list is simply not counted.
"""

# Formal written Tamil (senthamizh) markers: connectives, formal verb
# forms and polite pronouns.
FORMAL_WORDS = {
    "எனவே", "மேலும்", "ஆனால்", "ஏனெனில்", "ஏனென்றால்", "அதனால்",
    "இருப்பினும்", "முதலில்", "இறுதியாக", "குறிப்பாக", "எடுத்துக்காட்டாக",
    "உள்ளது", "உள்ளன", "ஆகும்", "ஆகின்றது", "செய்யப்பட்டது",
    "வழங்கப்பட்டது", "அவர்கள்", "இவர்கள்", "நீங்கள்", "உங்கள்",
    "உங்களை", "வேண்டும்", "முடியும்", "இருக்கிறது", "இருக்கின்றது",
    "இப்போது", "அப்போது", "எப்போது", "செய்கிறார்", "செய்கிறார்கள்",
    "கூறினார்", "தெரிவித்தார்", "மாறாக", "சுருக்கமாக", "அதேபோல்",
}

# Formal verb endings. A word ending in one of these is counted once,
# even if it is also in FORMAL_WORDS.
FORMAL_SUFFIXES = ("கிறது", "கிறார்", "கிறார்கள்", "கிறேன்", "கிறோம்",
                   "கின்றது", "கின்றன", "கின்றார்")

# Colloquial spoken Tamil markers: shortened verb forms and everyday
# spoken words that do not belong in formal writing.
COLLOQUIAL_WORDS = {
    "இருக்கு", "வேணும்", "வேணாம்", "பண்ணு", "பண்ணுங்க", "பண்ணிட்டேன்",
    "சொல்லு", "சொல்லுங்க", "பாருங்க", "ரொம்ப", "இப்போ", "அப்போ",
    "எப்போ", "போச்சு", "ஆச்சு", "வந்தாச்சு", "சாப்பிட்டாச்சு",
    "போடா", "வாடா", "சொல்லுடா", "போடி", "வாடி",
    "ஆமா", "இல்ல", "புரியுது", "வருது", "போகுது",
}

# Colloquial shortened verb endings, for example போகுது, வருது.
COLLOQUIAL_SUFFIXES = ("குது", "ருது")

# Connectives. A longer answer with none of these reads like a list of
# separate sentences instead of connected prose.
CONNECTORS = {
    "ஆனால்", "எனவே", "மேலும்", "ஏனெனில்", "ஏனென்றால்", "அதனால்",
    "அதன்பின்", "முதலில்", "இரண்டாவதாக", "இறுதியாக", "குறிப்பாக",
    "எடுத்துக்காட்டாக", "இருப்பினும்", "அதேபோல்", "மாறாக", "சுருக்கமாக",
    "அப்புறம்", "அதுக்கப்புறம்",
}

# Polite address against familiar address. Using both in one response
# usually means the model lost track of who it is talking to.
POLITE_WORDS = {"நீங்கள்", "உங்கள்", "உங்களை", "உங்களுக்கு"}
FAMILIAR_WORDS = {"நீ", "உன்", "உன்னை", "உனக்கு", "போடா", "வாடா",
                  "சொல்லுடா", "போடி", "வாடி"}

# Tanglish: Tamil words written in Latin letters. These are counted
# separately from ordinary English words because they are the clearest
# sign that a model slipped out of Tamil script mid-answer.
TANGLISH_WORDS = {
    "romba", "nalla", "nandri", "irukku", "iruku", "venum", "venaam",
    "panna", "pannu", "pannunga", "sollu", "sollunga", "enna", "eppadi",
    "ippo", "appo", "seri", "sari", "konjam", "paaru", "vaarunga",
    "saptiya", "puriyudhu", "theriyum", "theriyaadhu", "aama", "illa",
    "illai", "vaanga", "ponga", "seinga", "thaan", "dhaan", "kuda",
    "aprom", "apram", "inikki", "naalaikku", "nalaikku", "unga",
    "ungalukku", "aagum", "aagaadhu", "varum", "pannanum", "seyyanum",
    "kattalana", "la", "ku", "um", "thaan", "sollanum", "paakkanum",
}
