from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.factories import make_item, make_neighborhood, make_user

PROJECT_LINK = f'href="{reverse("project")}"'
BANNER = 'class="project-banner"'


class ProjectPageTests(TestCase):
    def test_accessible_anonymously(self):
        response = self.client.get("/le-projet/")
        self.assertEqual(response.status_code, 200)

    def test_accessible_when_logged_in(self):
        self.client.force_login(make_user())
        response = self.client.get(reverse("project"))
        self.assertContains(response, "Mon compte")

    def test_sections_in_order(self):
        content = self.client.get(reverse("project")).content.decode()
        titles = ["Pourquoi ?", "Comment ça marche ?", "Qui sommes-nous ?", "Les prochaines étapes"]
        positions = [content.index(f"<h2>{title}</h2>") for title in titles]
        self.assertEqual(positions, sorted(positions))


class ProjectMapTests(TestCase):
    """Map of the available items per neighbourhood, on the page "Le projet"."""

    def setUp(self):
        self.centre = make_neighborhood("Centre-ville", map_key="56121_01")
        self.queven = make_neighborhood("Quéven", map_key="56185")
        self.lanester = make_neighborhood("Lanester", map_key="56098")
        centre_owner = make_user(pseudo="alicecentre", neighborhood=self.centre)
        for _ in range(12):
            make_item(owner=centre_owner)
        make_item(owner=centre_owner, deleted_at=timezone.now())
        for _ in range(4):
            make_item(owner=make_user(neighborhood=self.queven))
        make_item(owner=make_user(neighborhood=self.queven, is_active=False))

    def counts(self, response):
        return {entry["neighborhood"]: entry["count"] for entry in response.context["neighborhood_map"]["entries"]}

    def test_map_in_how_it_works_section(self):
        content = self.client.get(reverse("project")).content.decode()
        position = content.index('<figure class="neighborhood-map">')
        self.assertLess(content.index("<h2>Comment ça marche ?</h2>"), position)
        self.assertLess(position, content.index("<h2>Qui sommes-nous ?</h2>"))
        self.assertIn("Où se trouvent les objets déjà proposés", content)

    def test_totals_exclude_deleted_items_and_suspended_owners(self):
        counts = self.counts(self.client.get(reverse("project")))
        self.assertEqual((counts[self.centre], counts[self.queven], counts[self.lanester]), (12, 4, 0))

    def test_zones_link_to_the_filtered_catalogue(self):
        response = self.client.get(reverse("project"))
        expected = f'href="{reverse("items:catalog")}?neighborhood={self.lanester.pk}"'
        self.assertContains(response, expected + ' tabindex="-1"')
        self.assertContains(response, expected + ">Lanester</a>")
        self.assertNotContains(response, 'aria-current="page">Lanester')

    def test_same_numbers_for_members_and_no_pseudo_for_visitors(self):
        anonymous = self.client.get(reverse("project"))
        self.assertNotContains(anonymous, "alicecentre")
        self.client.force_login(make_user(neighborhood=self.lanester))
        self.assertEqual(self.counts(self.client.get(reverse("project"))), self.counts(anonymous))


class ProjectLinksTests(TestCase):
    def assert_header_and_footer_links(self):
        content = self.client.get(reverse("accounts:legal")).content.decode()
        header = content.split("</header>")[0]
        footer = content.split("<footer")[1]
        self.assertIn(PROJECT_LINK, header)
        self.assertIn(PROJECT_LINK, footer)

    def test_links_for_anonymous_visitor(self):
        self.assert_header_and_footer_links()

    def test_links_for_member_outside_account_menu(self):
        self.client.force_login(make_user())
        self.assert_header_and_footer_links()
        content = self.client.get(reverse("accounts:legal")).content.decode()
        account_menu = content.split('<details class="dropdown">')[1].split("</details>")[0]
        self.assertNotIn(PROJECT_LINK, account_menu)


class ProjectBannerTests(TestCase):
    def test_banner_on_home_for_everyone(self):
        for user in [None, make_user()]:
            if user:
                self.client.force_login(user)
            response = self.client.get(reverse("items:catalog"))
            self.assertContains(response, BANNER)
            banner = response.content.decode().split(BANNER)[1].split("</aside>")[0]
            self.assertIn(PROJECT_LINK, banner)
            # Gold call button on the brand banner, not the primary style: "Ajouter un objet" stays the primary action.
            self.assertIn('role="button" class="call"', banner)
            self.assertNotIn('class="secondary"', banner)
            # Decorative wave at the bottom, hidden from assistive technologies.
            self.assertIn('class="wave wave-band"', banner)
            self.assertIn('aria-hidden="true"', banner)

    def test_no_banner_elsewhere(self):
        item = make_item()
        for url in [reverse("project"), item.get_absolute_url()]:
            self.assertNotContains(self.client.get(url), BANNER)
