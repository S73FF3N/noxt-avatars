"""Where avatars are stored.

- ``AvatarProfile``: the look (face, hair, build, animal …), one per person, shown in every app.
- ``AvatarStyle``: what the avatar wears in one app (``context``, e.g. "buzzinga").
- ``WardrobeItem``: pieces a person owns ("top:hoodie"), wherever they were bought; each app
  decides which pieces its own shop sells and with which currency.
"""

from django.conf import settings
from django.db import models


class AvatarProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="avatar_profile")
    look = models.JSONField("Aussehen", default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Avatar"
        verbose_name_plural = "Avatare"

    def __str__(self):
        return f"Avatar von {self.user}"


class AvatarStyle(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="avatar_styles")
    context = models.CharField("Bereich", max_length=20)
    outfit = models.JSONField("Outfit", default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "context")
        verbose_name = "Avatar-Outfit"
        verbose_name_plural = "Avatar-Outfits"

    def __str__(self):
        return f"{self.user} ({self.context})"


class WardrobeItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wardrobe")
    code = models.CharField("Teil", max_length=40, help_text='"slot:key", z. B. "top:hoodie"')
    acquired_via = models.CharField("Herkunft", max_length=30, help_text='z. B. "kicker_shop"')
    acquired_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "code")
        ordering = ["acquired_at", "id"]
        verbose_name = "Kleiderschrank-Teil"
        verbose_name_plural = "Kleiderschrank"

    def __str__(self):
        return f"{self.user}: {self.code}"
