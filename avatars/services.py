"""The look shared by all apps, the outfit per app, and the wardrobe.

"Ein Gesicht, zwei Outfits, ein Kleiderschrank":

- The **look** (``LOOK_KEYS``) is one per person. Changing it in one app changes it everywhere.
- The **outfit** (``OUTFIT_KEYS``) is per app: you can wear the jersey in the Kickerliga and
  something else in the quiz. Apps that store the outfit themselves (the Kickerliga keeps it on
  its player) only use the look from here.
- The **wardrobe** holds the pieces a person owns, whichever app sold them. Wearing a piece needs
  it in the wardrobe, unless it is a standard piece (:func:`allowed`).
"""

from . import drawing
from .models import AvatarProfile, AvatarStyle, WardrobeItem

LOOK_KEYS = ("hair", "hair_color", "skin", "build", "headwear", "glasses", "face", "eye_color", "species")
OUTFIT_KEYS = ("top", "bottom", "shoes", "acc_hand", "acc_neck", "acc_body", "acc_pet", "number")
# Pieces that need to be owned (bought or earned); the first choice of every slot is free.
OWNED_SLOTS = ("top", "bottom", "shoes", "acc_hand", "acc_neck", "acc_body", "acc_pet", "species")
FREE_PIECES = {("acc_neck", "necklace")}


def split(config):
    """``(look, outfit)`` of a full avatar config."""
    clean = drawing.clean(config)
    return ({k: clean[k] for k in LOOK_KEYS}, {k: clean[k] for k in OUTFIT_KEYS})


# ------------------------------------------------------------------------------------- look
def look_of(user):
    """The shared look, or ``None`` if the person has not built an avatar."""
    return look_by_user_id(user.pk) if user is not None and user.pk else None


def look_by_user_id(user_id):
    look = AvatarProfile.objects.filter(user_id=user_id).values_list("look", flat=True).first()
    return split(look)[0] if look else None


def save_look(user, config):
    """Store the look part of ``config`` (other keys are ignored)."""
    look, _ = split(config)
    AvatarProfile.objects.update_or_create(user=user, defaults={"look": look})
    return look


def clear_look(user):
    """Remove the avatar everywhere (initials are shown again)."""
    AvatarProfile.objects.filter(user=user).delete()


# ------------------------------------------------------------------------------------- outfit
def outfit_of(user, context):
    style = AvatarStyle.objects.filter(user=user, context=context).first()
    return split(style.outfit if style else {})[1]


def save_outfit(user, context, config):
    _, outfit = split(config)
    AvatarStyle.objects.update_or_create(user=user, context=context, defaults={"outfit": outfit})
    return outfit


def config_for(user, context):
    """Full config (look + this app's outfit), or ``None`` without an avatar."""
    look = look_of(user)
    if look is None:
        return None
    return drawing.clean({**outfit_of(user, context), **look})


# ------------------------------------------------------------------------------------- wardrobe
def wardrobe(user):
    """Codes of the pieces the person owns (``"top:hoodie"``)."""
    if user is None or not user.pk:
        return set()
    return set(WardrobeItem.objects.filter(user=user).values_list("code", flat=True))


def add_to_wardrobe(user, code, via):
    item, _ = WardrobeItem.objects.get_or_create(user=user, code=code, defaults={"acquired_via": via})
    return item


def allowed(owned, slot, key):
    """May someone owning ``owned`` (codes) wear ``key`` in ``slot``?"""
    if slot not in OWNED_SLOTS:
        return True
    return key == drawing.DEFAULT[slot] or (slot, key) in FREE_PIECES or f"{slot}:{key}" in owned


def wearable(config, owned):
    """``config`` with every piece the person may not wear replaced by the standard piece."""
    clean = drawing.clean(config)
    for slot in OWNED_SLOTS:
        if not allowed(owned, slot, clean[slot]):
            clean[slot] = drawing.DEFAULT[slot]
    return clean


# ------------------------------------------------------------------------------------- pages
def configs(users, context):
    """Full config per user id for everyone in ``users`` who has an avatar (two queries in total)."""
    ids = {u.pk for u in users if u is not None and u.pk}
    looks = {p.user_id: p.look for p in AvatarProfile.objects.filter(user_id__in=ids) if p.look}
    outfits = {s.user_id: s.outfit for s in AvatarStyle.objects.filter(user_id__in=looks, context=context)}
    return {uid: drawing.clean({**split(outfits.get(uid, {}))[1], **split(look)[0]}) for uid, look in looks.items()}


def portraits(users, context, full=False):
    """SVG per user id for everyone in ``users`` who has an avatar (two queries in total)."""
    return {uid: drawing.render(config, full=full) for uid, config in configs(users, context).items()}
