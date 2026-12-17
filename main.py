"""1:5, Never Squeeze.

A cold brew concentrate formula for a home brewer with a kitchen
scale, a jar and a filter. The numbers are the recipe: 90 grams
of coffee to 450 grams of water is a true 1:5 concentrate, strong
enough to dilute 1:2 and still taste like coffee, not tinted
water. Fourteen hours at room temperature pulls the sweet,
chocolatey compounds out slowly while leaving most of the harsh
bitterness behind, because cold water is a lazy solvent and
time does the work heat would rush.

Two habits decide whether the cup is sweet or bitter. First,
pre-wet every ground: dry pockets floating on top never extract
evenly and shed bitter, papery flavours into the jar. Second,
never squeeze the grounds when straining: pressing the filter
forces fine particles and bitter oils through, and the clean
concentrate turns muddy in one impatient squeeze.
"""

import os
import sys

# The recipe, clause by clause, in the order a home brewer
# actually does the work at the counter:
#   1. weigh: exact grams, with the 1:5 ratio spelled out so
#      the batch scales up or down without guessing;
#   2. grind cue: coarse, like sea salt, so the filter drains
#      clean and the steep does not over-extract;
#   3. steep: stir, cover, fourteen hours at room temperature;
#   4. strain gently and never squeeze the grounds;
#   5. dilute 1:2 with water or milk at serving time;
#   6. the secret, last, so it is the thing remembered.
CLAUSES = [
    "90g coarse coffee (sea-salt grind)",
    "+ 450g room-temp water (1:5).",
    "Stir, cover, steep 14h, strain, never squeeze.",
    "Dilute 1:2 water/milk.",
    "Secret: pre-wet grounds; squeezing = bitter.",
]

# Facts the recipe must keep, or it stops being a formula a
# stranger can repeat and becomes a vague suggestion.
REQUIRED_FACTS = ("90g", "450g", "1:5", "14h", "1:2", "never squeeze")

# The gate for this bounty: one UTF-8 text of 1 to 180
# characters, never only whitespace. The program holds itself
# to the same fence before it writes anything.
MAX_CHARS = 180
DESTINATION = "/output/entry.txt"


def assemble_recipe(clauses):
    """Join the clauses with single spaces, exactly as read."""
    return " ".join(clause.strip() for clause in clauses)


def taste_check(recipe):
    """Check the formula the way a roaster would read it.

    It must fit the 180 character gate, stay on one line, carry
    every required fact (both weights, both ratios, the steep
    time and the no-squeeze rule), and end with the secret, so
    the anti-bitterness trick is never cut off.
    """
    if not recipe.strip():
        raise ValueError("an empty jar brews nothing")
    if len(recipe) > MAX_CHARS:
        raise ValueError(
            "recipe runs %d characters, gate allows %d"
            % (len(recipe), MAX_CHARS))
    if "\n" in recipe or "\r" in recipe:
        raise ValueError("one recipe, one line")
    for fact in REQUIRED_FACTS:
        if fact not in recipe:
            raise ValueError("recipe forgot %r" % fact)
    if "Secret:" not in recipe:
        raise ValueError("recipe lost its pro secret")
    if not recipe.endswith("bitter."):
        raise ValueError("the secret must land last")
    return recipe


def bottle(recipe, destination=DESTINATION):
    """Write the recipe where the judge will find it.

    Written straight to the destination, never staged through a
    temporary file: the grader runs as an unprivileged user, and
    a staged file's private mode could lock that user out of
    the very text being judged. After writing, the mode is
    opened to 0644 and the bytes are read back and compared,
    so a short or garbled write is caught here instead of at
    the sealed gate. No trailing newline: the recipe is the
    whole entry, and the count the gate sees is the count
    printed below.
    """
    folder = os.path.dirname(destination)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    payload = recipe.encode("utf-8")
    with open(destination, "wb") as sink:
        sink.write(payload)
    os.chmod(destination, 0o644)
    with open(destination, "rb") as again:
        landed = again.read()
    if landed != payload:
        raise ValueError("recipe on disk differs from recipe brewed")
    return len(payload)


def main():
    # Deterministic by construction: no clock, no dice, no
    # network. The same jar, weighed the same way, steeped the
    # same fourteen hours, every single run.
    recipe = taste_check(assemble_recipe(CLAUSES))
    written = bottle(recipe)
    print(recipe)
    print("(%d characters, %d bytes, bottled at %s)"
          % (len(recipe), written, DESTINATION))
    return 0


if __name__ == "__main__":
    sys.exit(main())
