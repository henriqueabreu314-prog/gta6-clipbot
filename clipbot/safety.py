"""Keep titles advertiser-friendly: detect and remove sensitive words."""
import re

# Words that get Shorts age-restricted, demonetised or flagged. Matched as whole words, any case.
SENSITIVE = [
    r"naked", r"nude\w*", r"nsfw", r"sex\w*", r"porn\w*", r"horny", r"boob\w*", r"tits?", r"titties",
    r"ass", r"asses", r"cheeks", r"dick\w*", r"cock\w*", r"puss(y|ies)", r"cum\w*", r"strip(per|club)?s?",
    r"lap ?dances?", r"twerk\w*", r"thots?", r"hoes?", r"bitch\w*", r"f+u+c+k\w*", r"fk", r"wtf", r"shit\w*",
    r"damn", r"hell", r"bastard", r"slut\w*", r"whore\w*", r"rap(e|ed|ing)", r"nigg\w*", r"fag\w*",
    r"retard\w*", r"kill (him|her|you)self", r"kys", r"suicid\w*", r"drugs?", r"cocaine", r"weed",
]
_RX = re.compile(r"(?i)(?<![\w])(" + "|".join(SENSITIVE) + r")(?![\w])")


def is_sensitive(text):
    return bool(_RX.search(text or ""))


def clean(text):
    """Remove sensitive words; returns the cleaned text (may be empty)."""
    out = _RX.sub("", text or "")
    out = re.sub(r"\(\s*\)|\[\s*\]", "", out)
    return " ".join(out.split()).strip(" -|,.:;")


# Pure emphasis words: removing them keeps the sentence readable
_INTENSIFIERS = re.compile(r"(?i)(?<![\w])(f+u+c+k+(ing|in|in')?|freaking|wtf|damn|shit(ty)?|lmao|lmfao)(?![\w])")
_PHRASES = [(re.compile(r"(?i)what the (hell|f+u+c+k+|heck|f)\b"), "what"),
            (re.compile(r"(?i)\bholy (shit|crap)\b"), "wow"),
            (re.compile(r"(?i)^\s*wtf\b"), "What")]


def safe_hook(text, streamer):
    """A clean hook; falls back to a neutral one when removing words would break the sentence."""
    if not is_sensitive(text):
        return text
    fixed = text
    for rx, repl in _PHRASES:
        fixed = rx.sub(repl, fixed)
    fixed = " ".join(_INTENSIFIERS.sub("", fixed).split())
    fixed = re.sub(r"\s+([?!,.])", r"\1", fixed).strip(" -|,.:;")
    fixed = re.sub(r"\(\s*\)", "", fixed).strip()
    if not is_sensitive(fixed) and len(re.sub(r"[^A-Za-z0-9]", "", fixed)) >= 6:
        return fixed
    return f"{streamer} in GTA 6 😳"
