import re
import unicodedata

_DIGIT_TABLE = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"
)


def digits_only(text):
    return re.sub(r"\D", "", str(text).translate(_DIGIT_TABLE))


def normalize_phone(raw):
    d = digits_only(raw)
    if d.startswith("0098"):
        d = "0" + d[4:]
    elif d.startswith("98") and len(d) == 12:
        d = "0" + d[2:]
    elif len(d) == 10 and d.startswith("9"):
        d = "0" + d
    return d if re.fullmatch(r"09\d{9}", d) else None


_LETTERS = str.maketrans({"ي": "ی", "ك": "ک"})      # Arabic -> Persian
_UNSAFE = re.compile(r"""[<>"'`&\\]""")               # HTML / script characters
ZWNJ = "\u200c"                                       # Persian half-space


def clean_text(value, limit=60):
    """One canonical form for every stored or searched text."""
    text = str(value if value is not None else "").translate(_LETTERS)
    text = "".join(
        " " if c.isspace() else c
        for c in text
        if c.isspace() or c == ZWNJ or not unicodedata.category(c).startswith("C")
    )
    return " ".join(_UNSAFE.sub("", text).split())[:limit].strip()
