"""The look, shared or per app, the outfit per app, and the wardrobe.

- The **look** (``LOOK_KEYS``) is shared by default: changing it in one app changes it in every
  app that shares it. An app (``context``) may get a **look of its own** instead
  (``save_look(..., context, shared=False)``); then the shared look no longer affects it, and the
  person can look completely different in the Kickerliga and the quiz. ``shared=True`` switches
  back to the shared look.
- The **outfit** (``OUTFIT_KEYS``) is per app. Apps that store the outfit themselves (the
  Kickerliga keeps it on its player) only use the look from here.
- The **wardrobe** holds the pieces a person owns, whichever app sold them. Wearing a piece needs
  it in the wardrobe, unless it is a standard piece (:func:`allowed`).

Removing the avatar in an app (``clear_look(user, context)``) only removes it there.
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
def _own_look(user_id, context):
    """The app's own look: a dict ({} = no avatar there), or ``None`` if it uses the shared one."""
    if not context:
        return None
    return AvatarStyle.objects.filter(user_id=user_id, context=context).values_list("look", flat=True).first()


def look_of(user, context=None):
    """The look shown in ``context`` (or the shared look), ``None`` without an avatar."""
    return look_by_user_id(user.pk, context) if user is not None and user.pk else None


def look_by_user_id(user_id, context=None):
    own = _own_look(user_id, context)
    if own is not None:
        return split(own)[0] if own else None
    look = AvatarProfile.objects.filter(user_id=user_id).values_list("look", flat=True).first()
    return split(look)[0] if look else None


def shares_look(user, context):
    """Does ``context`` show the shared look (the default)?"""
    return user is None or not user.pk or _own_look(user.pk, context) is None


def save_look(user, config, context=None, shared=True):
    """Store the look part of ``config`` (other keys are ignored).

    ``shared=True`` stores the shared look; with ``context`` that app uses the shared look from now
    on. ``shared=False`` stores a look for ``context`` alone and leaves the shared one untouched.
    """
    look, _ = split(config)
    if shared:
        AvatarProfile.objects.update_or_create(user=user, defaults={"look": look})
        if context:
            AvatarStyle.objects.filter(user=user, context=context).update(look=None)
    else:
        if not context:
            raise ValueError("A look of its own needs a context.")
        AvatarStyle.objects.update_or_create(user=user, context=context, defaults={"look": look})
    return look


def clear_look(user, context=None):
    """Remove the avatar (initials are shown again): with ``context`` only in that app, without it
    the shared look (every app that shares it)."""
    if context:
        AvatarStyle.objects.update_or_create(user=user, context=context, defaults={"look": {}})
    else:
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
    """Full config (this app's look + outfit), or ``None`` without an avatar here."""
    look = look_of(user, context)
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
    """Full config per user id for everyone in ``users`` who has an avatar in ``context``
    (two queries in total)."""
    ids = {u.pk for u in users if u is not None and u.pk}
    styles = {s.user_id: s for s in AvatarStyle.objects.filter(user_id__in=ids, context=context)}
    shared = {p.user_id: p.look for p in AvatarProfile.objects.filter(user_id__in=ids) if p.look}
    out = {}
    for uid in ids:
        style = styles.get(uid)
        look = style.look if style is not None and style.look is not None else shared.get(uid)
        if look:
            outfit = style.outfit if style is not None else {}
            out[uid] = drawing.clean({**split(outfit)[1], **split(look)[0]})
    return out


def portraits(users, context, full=False):
    """SVG per user id for everyone in ``users`` who has an avatar (two queries in total)."""
    return {uid: drawing.render(config, full=full) for uid, config in configs(users, context).items()}
