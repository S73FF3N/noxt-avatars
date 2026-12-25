from django.contrib.auth.models import User
from django.test import TestCase

from avatars import drawing, services
from avatars.models import AvatarProfile, AvatarStyle


class DrawingTests(TestCase):
    def test_every_option_renders(self):
        for key, (_, opts) in drawing.OPTIONS.items():
            for value, _, _ in opts:
                for full in (False, True):
                    svg = drawing.render({key: value}, full=full)
                    self.assertTrue(svg.startswith("<svg") and svg.endswith("</svg>"), (key, value, full))

    def test_unknown_values_fall_back(self):
        self.assertEqual(drawing.clean({"hair": "<script>"})["hair"], drawing.DEFAULT["hair"])

    def test_look_and_outfit_cover_every_option(self):
        self.assertEqual(set(services.LOOK_KEYS) | set(services.OUTFIT_KEYS), set(drawing.DEFAULT))
        self.assertFalse(set(services.LOOK_KEYS) & set(services.OUTFIT_KEYS))


class ServiceTests(TestCase):
    def setUp(self):
        self.anna = User.objects.create(username="anna")

    def test_no_avatar_without_look(self):
        self.assertIsNone(services.look_of(self.anna))
        self.assertIsNone(services.config_for(self.anna, "quiz"))
        self.assertEqual(services.portraits([self.anna], "quiz"), {})

    def test_look_is_shared_outfit_is_per_context(self):
        services.save_look(self.anna, {"hair": "afro", "top": "hoodie"})
        services.save_outfit(self.anna, "kicker", {"top": "jersey", "hair": "bald"})
        services.save_outfit(self.anna, "quiz", {"top": "tux"})
        self.assertEqual(AvatarProfile.objects.get().look["hair"], "afro")
        self.assertNotIn("top", AvatarProfile.objects.get().look)
        self.assertNotIn("hair", AvatarStyle.objects.get(context="kicker").outfit)
        self.assertEqual(services.config_for(self.anna, "kicker")["top"], "jersey")
        self.assertEqual(services.config_for(self.anna, "quiz")["top"], "tux")
        self.assertEqual(services.config_for(self.anna, "quiz")["hair"], "afro")
        self.assertEqual(services.config_for(self.anna, "other")["top"], drawing.DEFAULT["top"])

    def test_clear_look(self):
        services.save_look(self.anna, {"hair": "afro"})
        services.clear_look(self.anna)
        self.assertIsNone(services.look_of(self.anna))

    def test_own_look_per_context(self):
        services.save_look(self.anna, {"hair": "afro"})
        self.assertTrue(services.shares_look(self.anna, "quiz"))
        services.save_look(self.anna, {"hair": "bald", "species": "panda"}, "quiz", shared=False)
        self.assertFalse(services.shares_look(self.anna, "quiz"))
        self.assertEqual(services.look_of(self.anna, "quiz")["hair"], "bald")
        self.assertEqual(services.look_of(self.anna, "kicker")["hair"], "afro")
        self.assertEqual(services.look_of(self.anna)["hair"], "afro")
        # changing the shared look leaves the quiz alone
        services.save_look(self.anna, {"hair": "bun"}, "kicker")
        self.assertEqual(services.config_for(self.anna, "quiz")["hair"], "bald")
        self.assertEqual(services.configs([self.anna], "quiz")[self.anna.pk]["species"], "panda")
        self.assertEqual(services.configs([self.anna], "kicker")[self.anna.pk]["hair"], "bun")
        # back to the shared look
        services.save_look(self.anna, {"hair": "mohawk"}, "quiz", shared=True)
        self.assertTrue(services.shares_look(self.anna, "quiz"))
        self.assertEqual(services.look_of(self.anna, "kicker")["hair"], "mohawk")

    def test_own_look_without_shared_one(self):
        services.save_look(self.anna, {"hair": "afro"}, "quiz", shared=False)
        self.assertIsNone(services.look_of(self.anna, "kicker"))
        self.assertEqual(set(services.portraits([self.anna], "quiz")), {self.anna.pk})
        with self.assertRaises(ValueError):
            services.save_look(self.anna, {}, shared=False)

    def test_clear_look_in_one_context(self):
        services.save_look(self.anna, {"hair": "afro"})
        services.save_outfit(self.anna, "quiz", {"top": "tux"})
        services.clear_look(self.anna, "quiz")
        self.assertIsNone(services.config_for(self.anna, "quiz"))
        self.assertEqual(services.configs([self.anna], "quiz"), {})
        self.assertEqual(services.look_of(self.anna, "kicker")["hair"], "afro")
        self.assertEqual(services.outfit_of(self.anna, "quiz")["top"], "tux")  # outfit kept
        services.save_look(self.anna, {"hair": "bun"}, "quiz")  # building it again shares it
        self.assertEqual(services.look_of(self.anna, "quiz")["hair"], "bun")

    def test_wardrobe_and_allowed(self):
        services.add_to_wardrobe(self.anna, "top:hoodie", "kicker_shop")
        services.add_to_wardrobe(self.anna, "top:hoodie", "buzzinga_shop")  # owned once
        owned = services.wardrobe(self.anna)
        self.assertEqual(owned, {"top:hoodie"})
        self.assertTrue(services.allowed(owned, "top", "hoodie"))
        self.assertTrue(services.allowed(owned, "top", drawing.DEFAULT["top"]))
        self.assertTrue(services.allowed(owned, "acc_neck", "necklace"))
        self.assertTrue(services.allowed(owned, "hair", "afro"))  # looks are free
        self.assertFalse(services.allowed(owned, "top", "tux"))
        self.assertFalse(services.allowed(owned, "species", "panda"))
        self.assertEqual(services.wearable({"top": "tux", "bottom": "kilt"}, owned)["top"], drawing.DEFAULT["top"])

    def test_portraits_in_two_queries(self):
        users = [User.objects.create(username=f"u{i}") for i in range(5)]
        for user in users:
            services.save_look(user, {"hair": "bun"})
        with self.assertNumQueries(2):
            result = services.portraits(users + [self.anna], "quiz")
        self.assertEqual(set(result), {u.pk for u in users})


class BrandShirtTests(TestCase):
    """The standard shirt in an organisation's colour with its short name."""

    def test_default_stays_neon(self):
        svg = drawing.render({"top": "noxt_shirt"}, full=True)
        self.assertIn("#39ff14", svg)

    def test_brand_colour_and_text(self):
        class Org:
            primary_color, short_name = "#1d4ed8", "Familie"

        config = drawing.with_brand({"top": "noxt_shirt"}, Org())
        svg = drawing.render(config, full=True)
        self.assertIn('fill="#1d4ed8"', svg)
        self.assertIn(">Familie</text>", svg)
        self.assertIn('fill="#f8fafc">Familie', svg)  # light ink on a dark shirt
        self.assertIn("#1d4ed8", drawing.render(config))  # the portrait too

    def test_unsafe_values_are_dropped(self):
        cleaned = drawing.clean({"brand_color": "red; x", "brand_text": "<script>"})
        self.assertNotIn("brand_color", cleaned)
        self.assertNotIn("brand_text", cleaned)
        self.assertNotIn("brand_color", drawing.clean({}))
        self.assertEqual(drawing.clean({"brand_text": "a" * 30})["brand_text"], "a" * 12)

    def test_not_saved(self):
        look, outfit = services.split({"top": "noxt_shirt", "brand_color": "#1d4ed8"})
        self.assertNotIn("brand_color", {**look, **outfit})

    def test_without_org_or_avatar(self):
        self.assertEqual(drawing.with_brand({"top": "noxt_shirt"}, None), {"top": "noxt_shirt"})
        self.assertIsNone(drawing.with_brand(None, object()))
