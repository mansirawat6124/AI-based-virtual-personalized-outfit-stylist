GREETINGS = {"hello", "hi", "hey", "hii", "hy"}

OCCASIONS = {
    "casual": {"casual", "college", "daily", "everyday"},
    "office": {"office", "formal", "work", "interview", "meeting"},
    "party": {"party", "club", "night", "concert"},
    "date": {"date", "dinner", "coffee date"},
    "traditional": {"ethnic", "traditional", "festive", "wedding", "saree", "kurta"},
    "travel": {"travel", "vacation", "trip", "airport"},
    "sporty": {"gym", "workout", "athleisure", "running"},
}

WEATHER = {
    "hot": {"summer", "hot", "humid", "sunny"},
    "cold": {"winter", "cold", "chilly"},
    "rainy": {"rain", "rainy", "monsoon"},
}

VIBES = {
    "minimal": {"minimal", "clean", "simple"},
    "street": {"street", "edgy", "oversized", "urban"},
    "soft": {"cute", "soft", "feminine"},
    "bold": {"bold", "statement", "dramatic"},
}

COLORS = (
    "black",
    "white",
    "blue",
    "navy",
    "grey",
    "gray",
    "beige",
    "brown",
    "green",
    "olive",
    "red",
    "maroon",
    "pink",
    "purple",
    "yellow",
    "orange",
)

LOOKS = {
    "casual": {
        "default": ("relaxed tee", "straight jeans", "light overshirt", "clean sneakers", "a simple watch"),
        "hot": ("breathable cotton tee", "linen trousers", "open short-sleeve shirt", "white sneakers", "a canvas tote"),
        "cold": ("solid knit sweater", "dark denim", "structured jacket", "ankle boots", "a neutral scarf"),
    },
    "office": {
        "default": ("crisp shirt", "tailored trousers", "structured blazer", "loafers", "a slim belt"),
        "hot": ("lightweight shirt", "tapered chinos", "unlined blazer", "penny loafers", "a minimal watch"),
        "cold": ("fine-knit turtleneck", "wool trousers", "long coat", "leather boots", "a classic tote"),
    },
    "party": {
        "default": ("statement top", "black trousers", "sharp outer layer", "sleek shoes", "one bold accessory"),
        "hot": ("satin shirt", "relaxed tailored pants", "optional light layer", "low-profile sneakers", "a chain or cuff"),
        "cold": ("dark fitted top", "coated denim", "biker or bomber jacket", "chelsea boots", "a metallic watch"),
    },
    "date": {
        "default": ("fitted knit top", "straight denim", "soft overshirt", "clean sneakers", "subtle fragrance"),
        "hot": ("light shirt", "cropped trousers", "optional linen layer", "minimal loafers", "a slim bracelet"),
        "cold": ("textured sweater", "smart trousers", "mid-length coat", "suede boots", "a neat scarf"),
    },
    "traditional": {
        "default": ("elegant kurta or blouse", "matching bottom", "festive layer", "comfortable ethnic footwear", "balanced jewelry"),
        "hot": ("light cotton kurta set", "airy bottom", "light dupatta or stole", "juttis or sandals", "minimal jewelry"),
        "cold": ("silk blend set", "fitted bottom", "embroidered shawl", "closed-toe ethnic footwear", "statement earrings"),
    },
    "travel": {
        "default": ("soft hoodie", "joggers or cargos", "utility layer", "cushioned sneakers", "a crossbody bag"),
        "hot": ("oversized tee", "light cargos", "zip hoodie for transit", "running sneakers", "a cap"),
        "cold": ("thermal base", "stretch denim", "puffer jacket", "water-resistant sneakers", "a backpack"),
    },
    "sporty": {
        "default": ("dry-fit tee", "training joggers", "light zip jacket", "trainer shoes", "a sport watch"),
        "hot": ("sleeveless dry-fit top", "shorts", "breathable layer", "running shoes", "a sweatband"),
        "cold": ("full-sleeve active top", "track pants", "insulated jacket", "grip trainers", "a beanie"),
    },
}


def _tokens(text: str) -> set[str]:
    cleaned = str(text or "").lower()
    for char in ",.!?;:/\\|()[]{}\"'`-_":
        cleaned = cleaned.replace(char, " ")
    return {word for word in cleaned.split() if word}


def _matches(text: str, token_set: set[str], keyword: str) -> bool:
    return keyword in text if " " in keyword else keyword in token_set


def _find_tag(text: str, mapping: dict[str, set[str]], default: str | None = None) -> str | None:
    token_set = _tokens(text)
    for tag, keywords in mapping.items():
        if any(_matches(text, token_set, keyword) for keyword in keywords):
            return tag
    return default


def _palette(text: str) -> str:
    token_set = _tokens(text)
    found = [color for color in COLORS if _matches(text, token_set, color)]
    if len(found) >= 2:
        return f"{found[0]} + {found[1]}"
    if found:
        return f"{found[0]} with neutrals"
    return "black, white, beige, or navy"


def _budget(text: str) -> str | None:
    if not any(signal in text for signal in ("budget", "under", "within", "max", "inr", "rs", "$")):
        return None

    amounts: list[int] = []
    current = ""
    for char in text:
        if char.isdigit() or char == ",":
            current += char
            continue
        if current:
            digits = current.replace(",", "")
            if len(digits) >= 3:
                amounts.append(int(digits))
            current = ""
    if current:
        digits = current.replace(",", "")
        if len(digits) >= 3:
            amounts.append(int(digits))

    if not amounts:
        return None
    amount = min(amounts)
    if amount <= 2500:
        return "budget-friendly"
    if amount <= 7000:
        return "mid-range"
    return "premium"


def _history_text(history: list) -> str:
    return " ".join(
        str(item.get("text", "")).strip().lower()
        for item in history[-8:]
        if isinstance(item, dict)
        and str(item.get("role", "")).strip().lower() in {"user", "human"}
        and str(item.get("text", "")).strip()
    )


def build_local_stylist_reply(user_text: str, history: list) -> str:
    text = str(user_text or "").strip().lower()
    context = f"{_history_text(history)} {text}".strip()
    token_set = _tokens(text)

    if text in GREETINGS or (len(text) <= 12 and any(word in token_set for word in GREETINGS)):
        return "Hey! I can build a complete outfit in seconds. What is the occasion: casual, office, party, date, or wedding?"

    occasion = _find_tag(context, OCCASIONS, "casual") or "casual"
    weather = _find_tag(context, WEATHER, "default")
    vibe = _find_tag(context, VIBES, "minimal")
    palette = _palette(context)
    budget = _budget(context)

    top, bottom, layer, shoes, accessory = LOOKS[occasion]["default" if weather not in {"hot", "cold"} else weather]
    reply = (
        f"Try this {occasion} {vibe} look: {top}, {bottom}, {layer}, and {shoes}. "
        f"Color direction: {palette}. Finish with {accessory}."
    )
    if budget:
        reply += f" Keep it {budget}."

    if _find_tag(text, OCCASIONS) is None:
        return f"{reply} Is this for casual, office, party, date, or traditional wear?"
    if _find_tag(text, WEATHER) is None:
        return f"{reply} Should I optimize this for hot, rainy, or cold weather?"
    if not any(color in token_set for color in COLORS):
        return f"{reply} Do you want bright tones, monochrome, or earthy colors?"
    return reply
