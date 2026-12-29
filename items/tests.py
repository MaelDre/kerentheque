from django.core import mail
from unittest import mock

from django.template.loader import render_to_string
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from accounts.factories import make_category, make_item, make_neighborhood, make_user
from contacts.models import ContactRequest
from contacts.services import refuse, send_request

from .milestones import MilestoneProgress, milestone_progress
from .models import Category, Item
from .neighborhood_map import build_map, counts_for_queryset, load_map
from .search import normalize


class NormalizeTests(TestCase):
    def test_lowercase_and_strip_accents(self):
        self.assertEqual(normalize("Échelle Télescopique"), "echelle telescopique")


class MilestoneProgressTests(SimpleTestCase):
    def test_no_item(self):
        self.assertEqual(milestone_progress(0), MilestoneProgress(target=25, percent=0, missing=25, is_close=False))

    def test_one_missing(self):
        self.assertEqual(milestone_progress(24).missing, 1)

    def test_milestone_just_reached_targets_the_next_one(self):
        progress = milestone_progress(25)
        self.assertEqual((progress.target, progress.percent), (50, 50))

    def test_close_to_milestone(self):
        self.assertEqual(milestone_progress(87), MilestoneProgress(target=100, percent=87, missing=13, is_close=True))

    def test_far_from_milestone(self):
        self.assertEqual(milestone_progress(120), MilestoneProgress(target=200, percent=60, missing=80, is_close=False))

    def test_last_milestone_still_ahead(self):
        self.assertEqual(milestone_progress(999).target, 1000)

    def test_no_milestone_from_1000(self):
        self.assertIsNone(milestone_progress(1000))
        self.assertIsNone(milestone_progress(1500))


class ItemManagementTests(TestCase):
    def setUp(self):
        self.owner = make_user()
        self.category = make_category()
        self.client.force_login(self.owner)

    def test_create_item(self):
        response = self.client.post(
            reverse("items:create"), {"name": "Scie sauteuse", "category": self.category.pk, "description": ""}
        )
        item = Item.objects.get()
        self.assertRedirects(response, item.get_absolute_url())
        self.assertEqual(item.owner, self.owner)
        self.assertTrue(Item.objects.available().filter(pk=item.pk).exists())

    def test_required_fields(self):
        response = self.client.post(reverse("items:create"), {"name": "", "category": ""})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Item.objects.exists())

    def test_inactive_category_refused(self):
        inactive = make_category(is_active=False)
        self.client.post(reverse("items:create"), {"name": "Scie", "category": inactive.pk})
        self.assertFalse(Item.objects.exists())

    def test_anonymous_redirected_to_login(self):
        self.client.logout()
        response = self.client.get(reverse("items:create"))
        self.assertRedirects(response, reverse("accounts:login") + "?next=" + reverse("items:create"))

    def test_mine_lists_only_own_items(self):
        mine = make_item(owner=self.owner, name="Ma tente")
        make_item(name="Tente du voisin")
        deleted = make_item(owner=self.owner, name="Vieux vélo")
        deleted.deleted_at = deleted.created_at
        deleted.save()
        response = self.client.get(reverse("items:mine"))
        self.assertContains(response, mine.name)
        self.assertNotContains(response, "Tente du voisin")
        self.assertNotContains(response, "Vieux vélo")

    def test_edit_item(self):
        item = make_item(owner=self.owner, category=self.category)
        self.client.post(
            reverse("items:edit", args=[item.pk]),
            {"name": item.name, "category": self.category.pk, "description": "Avec deux batteries"},
        )
        item.refresh_from_db()
        self.assertEqual(item.description, "Avec deux batteries")
        self.assertIn("batteries", item.search_text)

    def test_edit_by_other_user_forbidden(self):
        item = make_item()
        self.assertEqual(self.client.get(reverse("items:edit", args=[item.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("items:delete", args=[item.pk])).status_code, 404)

    def test_delete_item_cancels_pending_requests_silently(self):
        item = make_item(owner=self.owner)
        pending = send_request(make_user(), item)
        refused = send_request(make_user(), item)
        refuse(refused, self.owner)
        mail.outbox.clear()

        response = self.client.post(reverse("items:delete", args=[item.pk]))
        self.assertRedirects(response, reverse("items:mine"))
        item.refresh_from_db()
        self.assertIsNotNone(item.deleted_at)
        pending.refresh_from_db()
        refused.refresh_from_db()
        self.assertEqual(pending.status, ContactRequest.Status.CANCELLED)
        self.assertEqual(refused.status, ContactRequest.Status.REFUSED)
        self.assertEqual(mail.outbox, [])

        # La demande annulée reste visible, avec le nom de l'objet, chez le demandeur.
        self.client.force_login(pending.requester)
        response = self.client.get(reverse("contacts:sent"))
        self.assertContains(response, item.name)
        self.assertContains(response, "Annulée")


class CatalogTests(TestCase):
    def setUp(self):
        self.centre = make_neighborhood("Centre")
        self.port = make_neighborhood("Port")
        self.bricolage = make_category("Outillage")
        self.jardin = make_category("Jardin")
        self.alice = make_user(pseudo="Alice", neighborhood=self.centre, email="alice@example.com", phone="0611111111")
        self.bob = make_user(pseudo="Bob", neighborhood=self.port)

    def catalog(self, **params):
        return self.client.get(reverse("items:catalog"), params)

    def assertCounter(self, response, number, label):
        self.assertContains(response, f'<p class="item-counter-number">{number}</p>')
        self.assertContains(response, f'<p class="item-counter-label">{label} à emprunter</p>')

    def test_anonymous_sees_catalog(self):
        make_item(owner=self.alice, name="Perceuse")
        response = self.catalog()
        self.assertContains(response, "Perceuse")
        self.assertContains(response, "Centre")
        self.assertNotContains(response, "Alice")

    def test_member_sees_owner_in_catalog(self):
        make_item(owner=self.alice, name="Perceuse")
        self.client.force_login(self.bob)
        response = self.catalog()
        self.assertContains(response, "Alice")
        self.assertContains(response, "Centre")

    def test_no_private_data_exposed(self):
        item = make_item(owner=self.alice)
        for url in [reverse("items:catalog"), item.get_absolute_url()]:
            response = self.client.get(url)
            self.assertNotContains(response, "alice@example.com")
            self.assertNotContains(response, "0611111111")

    def test_deleted_and_suspended_items_hidden(self):
        deleted = make_item(owner=self.alice, name="Objet supprimé")
        deleted.deleted_at = deleted.created_at
        deleted.save()
        make_item(owner=self.bob, name="Objet de Bob")
        self.bob.is_active = False
        self.bob.save()
        response = self.catalog()
        self.assertNotContains(response, "Objet supprimé")
        self.assertNotContains(response, "Objet de Bob")
        self.assertEqual(self.client.get(deleted.get_absolute_url()).status_code, 404)

    def test_search_ignores_case_and_accents(self):
        make_item(owner=self.alice, name="Échelle", description="Trois mètres")
        make_item(owner=self.alice, name="Ponceuse")
        response = self.catalog(q="echelle")
        self.assertContains(response, "Échelle")
        self.assertNotContains(response, "Ponceuse")
        self.assertContains(self.catalog(q="METRES"), "Échelle")

    def test_search_without_result(self):
        self.assertContains(self.catalog(q="introuvable"), "Aucun objet ne correspond")

    def test_combined_filters(self):
        make_item(owner=self.alice, name="Scie circulaire", category=self.bricolage)
        make_item(owner=self.bob, name="Scie égoïne", category=self.bricolage)
        make_item(owner=self.alice, name="Scie à branches", category=self.jardin)
        response = self.catalog(q="scie", category=self.bricolage.pk, neighborhood=self.centre.pk)
        self.assertContains(response, "Scie circulaire")
        self.assertNotContains(response, "Scie égoïne")
        self.assertNotContains(response, "Scie à branches")

    @override_settings(CATALOG_PAGE_SIZE=2)
    def test_pagination_keeps_filters(self):
        for i in range(3):
            make_item(owner=self.alice, name=f"Outil {i}")
        response = self.catalog(q="outil")
        self.assertContains(response, "q=outil&amp;page=2")

    def test_counter_excludes_unavailable_items(self):
        make_item(owner=self.alice, name="Perceuse")
        make_item(owner=self.alice, name="Ponceuse")
        deleted = make_item(owner=self.alice)
        deleted.deleted_at = deleted.created_at
        deleted.save()
        make_item(owner=self.bob)
        self.bob.is_active = False
        self.bob.save()
        self.assertCounter(self.catalog(), 2, "objets disponibles")

    def test_counter_ignores_search_and_filters(self):
        make_item(owner=self.alice, name="Perceuse", category=self.bricolage)
        make_item(owner=self.alice, name="Ponceuse", category=self.bricolage)
        response = self.catalog(q="introuvable", category=self.jardin.pk)
        self.assertContains(response, "Aucun objet ne correspond")
        self.assertCounter(response, 2, "objets disponibles")

    def test_counter_is_singular_for_zero_and_one(self):
        self.assertCounter(self.catalog(), 0, "objet disponible")
        make_item(owner=self.alice)
        self.assertCounter(self.catalog(), 1, "objet disponible")

    @mock.patch("items.milestones.MILESTONES", (10,))
    def test_close_badge_shown_from_80_percent(self):
        for i in range(5):
            make_item(owner=self.alice, name=f"Outil {i}")
        response = self.catalog()
        self.assertContains(response, "Prochain palier : 10 objets")
        self.assertContains(response, "<progress")
        self.assertNotContains(response, "Bientôt atteint")
        for i in range(5, 9):
            make_item(owner=self.alice, name=f"Outil {i}")
        self.assertContains(self.catalog(), "Bientôt atteint")

    @mock.patch("items.milestones.MILESTONES", (1,))
    def test_milestone_hidden_after_last_one(self):
        make_item(owner=self.alice)
        response = self.catalog()
        self.assertNotContains(response, "Prochain palier")
        self.assertNotContains(response, "<progress")
        self.assertContains(response, "Ajouter un objet")

    def test_add_button_targets_form_for_member(self):
        self.client.force_login(self.bob)
        self.assertContains(self.catalog(), f'href="{reverse("items:create")}" role="button">Ajouter un objet')

    def test_add_button_targets_login_for_anonymous(self):
        self.assertContains(self.catalog(), f'href="{reverse("accounts:login")}" role="button">Ajouter un objet')

    def test_detail_for_anonymous_invites_login(self):
        item = make_item(owner=self.alice)
        response = self.client.get(item.get_absolute_url())
        self.assertContains(response, "Se connecter pour contacter le prêteur")
        self.assertContains(response, "Centre")
        self.assertNotContains(response, "Alice")

    def test_detail_for_member_shows_owner(self):
        item = make_item(owner=self.alice)
        self.client.force_login(self.bob)
        response = self.client.get(item.get_absolute_url())
        self.assertContains(response, "Prêté par <strong>Alice</strong>")
        self.assertContains(response, "Centre")

    def test_detail_for_owner_has_no_request_form(self):
        item = make_item(owner=self.alice)
        self.client.force_login(self.alice)
        response = self.client.get(item.get_absolute_url())
        self.assertNotContains(response, "Envoyer ma demande")
        self.assertContains(response, reverse("items:edit", args=[item.pk]))

    def test_detail_for_member_shows_request_form_and_shared_contact(self):
        item = make_item(owner=self.alice)
        self.client.force_login(self.bob)
        response = self.client.get(item.get_absolute_url())
        self.assertContains(response, "Envoyer ma demande")
        self.assertContains(response, self.bob.email)


class ErrorPagesTests(TestCase):
    def test_404_uses_site_template(self):
        response = self.client.get("/objets/999/")
        self.assertContains(response, "Page ou objet introuvable", status_code=404)

    def test_500_template_renders(self):
        from django.template.loader import render_to_string

        self.assertIn("Une erreur est survenue", render_to_string("500.html"))


class DesignSystemTests(TestCase):
    """The design system must be loaded, in light theme, on regular and standalone pages."""

    def assert_design_system(self, html):
        self.assertIn("design-system/tokens.css", html)
        self.assertIn("css/theme.css", html)
        self.assertIn('data-theme="light"', html)

    def test_base_layout_loads_design_system(self):
        self.assert_design_system(self.client.get(reverse("items:catalog")).content.decode())

    def test_500_page_loads_design_system(self):
        from django.template.loader import render_to_string

        self.assert_design_system(render_to_string("500.html"))


class CategoryIconTests(TestCase):
    """Each original category has its own icon; any other category falls back to "Autre"."""

    def test_each_original_category_has_its_own_icon(self):
        from .templatetags.category_icons import CATEGORY_ICONS, category_icon

        names = list(Category.objects.order_by("position").values_list("name", flat=True))
        self.assertEqual(names, list(CATEGORY_ICONS))  # the 12 categories created by migration 0002
        filenames = [filename for filename, _ in CATEGORY_ICONS.values()]
        self.assertEqual(len(set(filenames)), 12)
        for name in names:
            icon = category_icon(Category.objects.get(name=name))
            self.assertTrue(icon["src"].endswith(CATEGORY_ICONS[name][0]))
            self.assertIn(icon["tint"], {"tint-brand", "tint-accent", "tint-coral", "tint-lagoon"})

    def test_icon_files_exist(self):
        from django.contrib.staticfiles import finders

        from .templatetags.category_icons import CATEGORY_ICONS, ICON_DIR

        for filename, _ in CATEGORY_ICONS.values():
            self.assertIsNotNone(finders.find(ICON_DIR + filename), filename)

    def test_unknown_category_falls_back_to_autre(self):
        from .templatetags.category_icons import category_icon

        icon = category_icon(make_category("Musique"))
        self.assertTrue(icon["src"].endswith("autre.svg"))
        self.assertEqual(icon["tint"], "tint-lagoon")

    def test_neighbouring_categories_have_different_tints(self):
        from .templatetags.category_icons import CATEGORY_ICONS

        tints = [tint for _, tint in CATEGORY_ICONS.values()]
        for previous, current in zip(tints, tints[1:]):
            self.assertNotEqual(previous, current)
        self.assertEqual(len(set(tints)), 4)


class CategoryThumbnailTests(TestCase):
    def test_catalog_entry_shows_category_icon_and_name(self):
        make_item(name="Sécateur", category=Category.objects.get(name="Jardinage"))
        response = self.client.get(reverse("items:catalog"))
        self.assertContains(response, 'class="thumb tint-lagoon"')
        self.assertContains(response, 'jardinage.svg" alt=""')
        # The category name stays written as text, on the same tint as the thumbnail.
        self.assertContains(response, '<span class="tag tint-lagoon">Jardinage</span>')

    def test_category_without_dedicated_icon_shows_autre(self):
        make_item(category=make_category("Musique"))
        response = self.client.get(reverse("items:catalog"))
        self.assertContains(response, 'autre.svg" alt=""')
        self.assertContains(response, '<span class="tag tint-lagoon">Musique</span>')

    def test_my_items_show_thumbnails(self):
        owner = make_user()
        make_item(owner=owner, name="Sécateur", category=Category.objects.get(name="Jardinage"))
        make_item(owner=owner, name="Perceuse", category=Category.objects.get(name="Bricolage"))
        self.client.force_login(owner)
        response = self.client.get(reverse("items:mine"))
        self.assertContains(response, 'class="thumb ', count=2)
        self.assertContains(response, 'jardinage.svg" alt=""')
        self.assertContains(response, 'bricolage.svg" alt=""')


class CategoryChipsTests(TestCase):
    """The category filter is a row of chips: "Toutes", then each active category."""

    def setUp(self):
        self.jardinage = Category.objects.get(name="Jardinage")

    def chips(self, **params):
        html = self.client.get(reverse("items:catalog"), params).content.decode()
        return html.split('<nav class="chips"')[1].split("</nav>")[0]

    def test_one_chip_per_active_category(self):
        make_category("Archivée", is_active=False)
        chips = self.chips()
        self.assertEqual(chips.count('class="chip '), Category.objects.filter(is_active=True).count() + 1)
        self.assertNotIn("Archivée", chips)
        self.assertIn('class="chip tint-lagoon"', chips)
        self.assertIn('jardinage.svg" alt=""', chips)

    def test_all_chip_is_current_without_category(self):
        chips = self.chips()
        self.assertIn('href="/" class="chip chip-all" aria-current="page">Toutes', chips)
        self.assertEqual(chips.count("aria-current"), 1)

    def test_selected_category_chip_is_current(self):
        chips = self.chips(category=self.jardinage.pk)
        self.assertIn(f'href="?category={self.jardinage.pk}" class="chip tint-lagoon" aria-current="page"', chips)
        self.assertEqual(chips.count("aria-current"), 1)

    def test_chips_keep_search_and_neighbourhood_but_not_page(self):
        centre = make_neighborhood("Centre")
        chips = self.chips(q="scie", neighborhood=centre.pk, category=self.jardinage.pk, page=2)
        self.assertIn(f'href="?q=scie&amp;neighborhood={centre.pk}&amp;category={self.jardinage.pk}"', chips)
        self.assertIn(f'href="?q=scie&amp;neighborhood={centre.pk}" class="chip chip-all"', chips)
        self.assertNotIn("page=", chips)

    def test_search_form_keeps_selected_category(self):
        response = self.client.get(reverse("items:catalog"), {"category": self.jardinage.pk})
        self.assertContains(response, f'<input type="hidden" name="category" value="{self.jardinage.pk}"', html=False)
        self.assertNotContains(response, '<select name="category"')

    def test_search_form_without_category_has_no_hidden_field(self):
        self.assertNotContains(self.client.get(reverse("items:catalog")), 'name="category"')


class HeaderLogoTests(TestCase):
    """The header link shows the wave (hidden from screen readers) followed by the app name."""

    def assert_logo(self, html):
        link = html.split('class="brand title">')[1].split("</a>")[0]
        self.assertIn('class="wave wave-logo"', link)
        self.assertIn('aria-hidden="true"', link)
        self.assertTrue(link.endswith("Kerentheque"))

    def test_logo_on_regular_page(self):
        self.assert_logo(self.client.get(reverse("items:catalog")).content.decode())

    def test_logo_on_404_page(self):
        response = self.client.get("/objets/999/")
        self.assertEqual(response.status_code, 404)
        self.assert_logo(response.content.decode())

    def test_logo_on_500_page(self):
        from django.template.loader import render_to_string

        self.assert_logo(render_to_string("500.html"))


class NeighborhoodMapTests(TestCase):
    """Zones of the map, their numbers and links, and the text equivalent."""

    def setUp(self):
        self.centre = make_neighborhood("Centre-ville", map_key="56121_01", position=10)
        self.queven = make_neighborhood("Quéven", map_key="56185", position=20)

    def build(self, counts=None, selected=None):
        return build_map(counts or {}, url_for=lambda neighborhood: f"/?neighborhood={neighborhood.pk}", selected=selected)

    def zone(self, data, key):
        return next(zone for zone in data["zones"] if zone["key"] == key)

    def entry(self, data, neighborhood):
        return next((entry for entry in data["entries"] if entry["neighborhood"] == neighborhood), None)

    def test_data_file_has_the_ten_zones(self):
        keys = [zone["key"] for zone in load_map()["zones"]]
        self.assertEqual(
            sorted(keys),
            ["56036", "56098", "56107", "56121_01", "56121_02", "56121_03", "56121_04", "56121_05", "56162", "56185"],
        )

    def test_mapped_zone_shows_zero_and_stays_a_link(self):
        zone = self.zone(self.build({self.centre.pk: 3}), "56185")
        self.assertEqual((zone["count"], zone["url"]), (0, f"/?neighborhood={self.queven.pk}"))
        self.assertEqual(zone["title"], "Quéven")

    def test_unmapped_zone_has_no_number_and_no_link(self):
        zone = self.zone(self.build(), "56036")
        self.assertIsNone(zone["count"])
        self.assertIsNone(zone["url"])
        self.assertEqual(zone["title"], "Caudan")

    def test_neighborhood_without_zone_is_only_in_the_list(self):
        port = make_neighborhood("Port")
        data = self.build({port.pk: 2})
        self.assertEqual(self.entry(data, port)["count"], 2)
        self.assertNotIn(port, [zone["neighborhood"] for zone in data["zones"]])

    def test_inactive_neighborhood_has_a_number_but_no_link(self):
        self.queven.is_active = False
        self.queven.save()
        zone = self.zone(self.build({self.queven.pk: 4}), "56185")
        self.assertEqual((zone["count"], zone["url"]), (4, None))
        entry = self.entry(self.build({self.queven.pk: 4}), self.queven)
        self.assertEqual((entry["count"], entry["url"]), (4, None))

    def test_inactive_neighborhood_without_items_is_not_listed(self):
        self.queven.is_active = False
        self.queven.save()
        self.assertIsNone(self.entry(self.build(), self.queven))

    def test_list_follows_the_neighborhood_order(self):
        early = make_neighborhood("Lanester", position=1)
        names = [entry["neighborhood"].name for entry in self.build()["entries"]]
        self.assertLess(names.index("Lanester"), names.index("Centre-ville"))
        self.assertLess(names.index("Centre-ville"), names.index("Quéven"))
        self.assertTrue(early.is_active)

    def test_selected_zone_is_flagged_and_drawn_last(self):
        data = self.build(selected=self.centre)
        self.assertEqual(data["zones"][-1]["neighborhood"], self.centre)
        self.assertTrue(data["zones"][-1]["selected"])
        self.assertEqual([zone["selected"] for zone in data["zones"]].count(True), 1)
        self.assertTrue(self.entry(data, self.centre)["selected"])

    def test_counts_for_queryset_groups_by_neighborhood(self):
        owner = make_user(neighborhood=self.centre)
        make_item(owner=owner)
        make_item(owner=owner, name="Scie")
        make_item(owner=make_user(neighborhood=self.queven))
        counts = counts_for_queryset(Item.objects.available())
        self.assertEqual((counts[self.centre.pk], counts[self.queven.pk]), (2, 1))

    def test_rendered_map(self):
        html = render_to_string(
            "items/neighborhood_map.html", {"map": self.build({self.centre.pk: 3}, selected=self.centre), "caption": "Légende"}
        )
        self.assertIn('aria-hidden="true" focusable="false"', html)
        self.assertIn(f'<a href="/?neighborhood={self.centre.pk}" tabindex="-1">', html)
        self.assertIn("<title>Centre-ville</title>", html)
        self.assertIn(f'<a href="/?neighborhood={self.centre.pk}" aria-current="page">Centre-ville</a>&nbsp;: 3 objets <strong>(sélectionné)</strong>', html)
        self.assertIn("Quéven</a>&nbsp;: 0 objet\n", html)
        self.assertIn("Contours : Ville de Lorient, IGN — Licence Ouverte 2.0", html)
        self.assertNotIn("http", html)
        self.assertNotIn("<script", html)


class CatalogMapTests(TestCase):
    """Map under the catalogue: items of the current page, every filter applied, filtering by click."""

    def setUp(self):
        self.centre = make_neighborhood("Centre-ville", map_key="56121_01")
        self.lanester = make_neighborhood("Lanester", map_key="56098")
        self.ploemeur = make_neighborhood("Ploemeur", map_key="56162")
        self.bricolage = Category.objects.get(name="Bricolage")
        centre_owner = make_user(neighborhood=self.centre)
        for _ in range(3):
            make_item(owner=centre_owner, name="Scie", category=self.bricolage)
        for _ in range(2):
            make_item(owner=make_user(neighborhood=self.lanester), name="Tente")

    def map_html(self, **params):
        html = self.client.get(reverse("items:catalog"), params).content.decode()
        if '<figure class="neighborhood-map">' not in html:
            return None
        return html.split('<figure class="neighborhood-map">')[1].split("</figure>")[0]

    def test_map_under_the_list_counts_the_page(self):
        response = self.client.get(reverse("items:catalog"))
        html = response.content.decode()
        self.assertLess(html.index('class="item-list'), html.index('<figure class="neighborhood-map">'))
        context_map = response.context["neighborhood_map"]
        counts = {entry["neighborhood"].name: entry["count"] for entry in context_map["entries"]}
        self.assertEqual((counts["Centre-ville"], counts["Lanester"], counts["Ploemeur"]), (3, 2, 0))
        self.assertEqual(sum(counts.values()), len(response.context["page"].object_list))
        self.assertIn("Répartition des objets de cette page", self.map_html())

    @override_settings(CATALOG_PAGE_SIZE=2)
    def test_map_limited_to_the_current_page(self):
        # Most recent first: page 1 holds the 2 tents of Lanester, page 2 two saws of the centre.
        response = self.client.get(reverse("items:catalog"), {"page": 2})
        counts = {entry["neighborhood"]: entry["count"] for entry in response.context["neighborhood_map"]["entries"]}
        self.assertEqual((counts[self.centre], counts[self.lanester]), (2, 0))

    def test_zone_link_filters_and_keeps_search_and_category(self):
        html = self.map_html(q="scie", category=self.bricolage.pk, page=1)
        expected = f'href="?q=scie&amp;category={self.bricolage.pk}&amp;neighborhood={self.ploemeur.pk}"'
        self.assertIn(expected + ' tabindex="-1"', html)
        self.assertIn(expected + ">Ploemeur</a>", html)
        self.assertNotIn("page=", html)

    def test_selected_zone_link_removes_the_neighborhood_filter(self):
        response = self.client.get(reverse("items:catalog"), {"q": "scie", "category": self.bricolage.pk, "neighborhood": self.centre.pk})
        html = response.content.decode().split('<figure class="neighborhood-map">')[1]
        self.assertIn(f'href="?q=scie&amp;category={self.bricolage.pk}" aria-current="page">Centre-ville</a>', html)
        zone = next(zone for zone in response.context["neighborhood_map"]["zones"] if zone["selected"])
        self.assertEqual(zone["neighborhood"], self.centre)

    def test_selected_link_without_other_filter_goes_back_to_the_catalogue(self):
        html = self.map_html(neighborhood=self.centre.pk)
        self.assertIn('href="/" aria-current="page">Centre-ville</a>', html)

    def test_map_follows_the_neighborhood_filter(self):
        response = self.client.get(reverse("items:catalog"), {"neighborhood": self.centre.pk})
        zones = {zone["key"]: zone for zone in response.context["neighborhood_map"]["zones"]}
        self.assertEqual((zones["56121_01"]["count"], zones["56098"]["count"]), (3, 0))
        self.assertTrue(zones["56121_01"]["selected"])

    def test_no_map_without_results(self):
        response = self.client.get(reverse("items:catalog"), {"q": "introuvable"})
        self.assertContains(response, "Aucun objet ne correspond")
        self.assertIsNone(self.map_html(q="introuvable"))
