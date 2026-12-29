from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from sesame.utils import get_query_string

from accounts.factories import make_item, make_neighborhood, make_user
from accounts.models import Neighborhood, User
from accounts.services import delete_account
from contacts.models import ContactRequest
from contacts.services import send_request
from items.models import Item

from .models import Report
from .services import platform_stats


class ReportTests(TestCase):
    def setUp(self):
        self.owner = make_user()
        self.item = make_item(owner=self.owner)
        self.member = make_user()
        self.client.force_login(self.member)

    def test_report_item(self):
        response = self.client.post(
            reverse("moderation:report", args=[self.item.pk]), {"target": "item", "reason": "Objet interdit"}
        )
        self.assertRedirects(response, self.item.get_absolute_url())
        report = Report.objects.get()
        self.assertEqual(report.item, self.item)
        self.assertEqual(report.author, self.member)

    def test_report_owner(self):
        self.client.post(reverse("moderation:report", args=[self.item.pk]), {"target": "user", "reason": "Spam"})
        self.assertEqual(Report.objects.get().user, self.owner)

    def test_reason_required(self):
        response = self.client.post(reverse("moderation:report", args=[self.item.pk]), {"target": "item", "reason": ""})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Report.objects.exists())

    def test_cannot_report_own_item(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("moderation:report", args=[self.item.pk]), {"target": "item", "reason": "x"})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Report.objects.exists())


class AdminModerationTests(TestCase):
    def setUp(self):
        self.admin = make_user(is_staff=True, is_superuser=True)
        self.owner = make_user()
        self.item = make_item(owner=self.owner)
        self.requester = make_user()
        self.client.force_login(self.admin)

    def admin_action(self, model_url, action, pks):
        return self.client.post(
            reverse(model_url), {"action": action, "_selected_action": [str(pk) for pk in pks]}
        )

    def test_member_cannot_access_admin(self):
        self.client.force_login(self.requester)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)

    def test_suspend_and_reactivate_user(self):
        received = send_request(self.requester, self.item)
        self.admin_action("admin:accounts_user_changelist", "suspend", [self.owner.pk])
        self.owner.refresh_from_db()
        received.refresh_from_db()
        self.assertFalse(self.owner.is_active)
        self.assertEqual(received.status, ContactRequest.Status.CANCELLED)
        self.assertFalse(Item.objects.available().filter(pk=self.item.pk).exists())

        self.client.logout()
        token = get_query_string(self.owner).split("sesame=")[1]
        self.assertEqual(self.client.post(reverse("accounts:magic_link"), {"sesame": token}).status_code, 400)

        self.client.force_login(self.admin)
        self.admin_action("admin:accounts_user_changelist", "reactivate", [self.owner.pk])
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.is_active)
        self.assertTrue(Item.objects.available().filter(pk=self.item.pk).exists())

    def test_remove_item(self):
        req = send_request(self.requester, self.item)
        self.admin_action("admin:items_item_changelist", "remove_items", [self.item.pk])
        self.item.refresh_from_db()
        req.refresh_from_db()
        self.assertIsNotNone(self.item.deleted_at)
        self.assertEqual(req.status, ContactRequest.Status.CANCELLED)

    def test_bulk_delete_disabled(self):
        response = self.admin_action("admin:items_item_changelist", "delete_selected", [self.item.pk])
        self.assertTrue(Item.objects.filter(pk=self.item.pk).exists())
        self.assertIn(response.status_code, (200, 302))

    def test_reports_list_and_mark_handled(self):
        report = Report.objects.create(author=self.requester, item=self.item, reason="Suspect")
        response = self.client.get(reverse("admin:moderation_report_changelist"))
        self.assertRedirects(response, reverse("admin:moderation_report_changelist") + "?handled=no")
        response = self.client.get(reverse("admin:moderation_report_changelist") + "?handled=no")
        self.assertContains(response, "Suspect")
        self.admin_action("admin:moderation_report_changelist", "mark_handled", [report.pk])
        report.refresh_from_db()
        self.assertIsNotNone(report.handled_at)

    def test_admin_pages_render(self):
        for name in [
            "admin:accounts_user_changelist",
            "admin:accounts_neighborhood_changelist",
            "admin:items_category_changelist",
            "admin:items_item_changelist",
            "admin:contacts_contactrequest_changelist",
        ]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        self.assertEqual(self.client.get(reverse("admin:accounts_user_change", args=[self.owner.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:items_item_change", args=[self.item.pk])).status_code, 200)


class NeighborhoodMapKeyAdminTests(TestCase):
    """Association of a neighbourhood with a zone of the map, in the admin."""

    def setUp(self):
        self.client.force_login(make_user(is_staff=True, is_superuser=True))
        self.lanester = make_neighborhood("Lanester")

    def save(self, neighborhood, **data):
        values = {"name": neighborhood.name, "position": neighborhood.position, "is_active": "on", "map_key": ""}
        values.update(data)
        return self.client.post(reverse("admin:accounts_neighborhood_change", args=[neighborhood.pk]), values)

    def test_zone_is_chosen_from_the_drawn_zones(self):
        response = self.client.get(reverse("admin:accounts_neighborhood_change", args=[self.lanester.pk]))
        self.assertContains(response, '<option value="56098">56098 — Lanester</option>', html=True)
        self.assertContains(response, '<option value="56121_01">56121_01 — Centre-ville</option>', html=True)

    def test_associate_zone(self):
        response = self.save(self.lanester, map_key="56098")
        self.assertRedirects(response, reverse("admin:accounts_neighborhood_changelist"))
        self.lanester.refresh_from_db()
        self.assertEqual(self.lanester.map_key, "56098")

    def test_unknown_zone_refused(self):
        response = self.save(self.lanester, map_key="99999")
        self.assertEqual(response.status_code, 200)
        self.lanester.refresh_from_db()
        self.assertIsNone(self.lanester.map_key)

    def test_zone_already_used_refused(self):
        other = make_neighborhood("Autre", map_key="56098")
        response = self.save(self.lanester, map_key="56098")
        self.assertContains(response, "Cette zone de la carte est déjà associée à un autre quartier.")
        self.lanester.refresh_from_db()
        self.assertIsNone(self.lanester.map_key)
        other.refresh_from_db()
        self.assertEqual(other.map_key, "56098")

    def test_several_neighborhoods_without_zone(self):
        other = make_neighborhood("Autre")
        self.assertRedirects(self.save(self.lanester), reverse("admin:accounts_neighborhood_changelist"))
        self.assertRedirects(self.save(other), reverse("admin:accounts_neighborhood_changelist"))
        without_zone = Neighborhood.objects.filter(pk__in=[self.lanester.pk, other.pk], map_key__isnull=True)
        self.assertEqual(without_zone.count(), 2)

    def test_remove_association(self):
        self.lanester.map_key = "56098"
        self.lanester.save()
        self.save(self.lanester, map_key="")
        self.lanester.refresh_from_db()
        self.assertIsNone(self.lanester.map_key)

    def test_rename_keeps_zone(self):
        self.save(self.lanester, map_key="56098")
        self.save(self.lanester, name="Lanester (ville)", map_key="56098")
        self.lanester.refresh_from_db()
        self.assertEqual((self.lanester.name, self.lanester.map_key), ("Lanester (ville)", "56098"))


class PlatformStatsTests(TestCase):
    def test_items_exclude_deleted_but_keep_suspended_owners(self):
        make_item()
        make_item(owner=make_user(is_active=False))  # owner suspended: still counted
        make_item(deleted_at=timezone.now())
        self.assertEqual(platform_stats()["items"], 2)

    def test_members_are_active_with_complete_profile(self):
        make_user()  # counted
        make_user(complete=False)
        # One missing profile criterion each (the factory would fill them in at creation).
        for missing in [{"pseudo": None}, {"pseudo": ""}, {"neighborhood": None}, {"terms_accepted_at": None}]:
            User.objects.filter(pk=make_user().pk).update(**missing)
        make_user(is_active=False)  # suspended
        delete_account(make_user())
        self.assertEqual(platform_stats()["members"], 1)

    def test_requests_counted_by_status(self):
        item = make_item()
        for status in ContactRequest.Status.values:
            ContactRequest.objects.create(item=item, requester=make_user(), item_name=item.name, status=status)
        stats = platform_stats()
        self.assertEqual(stats["requests"], 4)
        self.assertEqual(stats["accepted_requests"], 1)


class AdminDashboardTests(TestCase):
    LABELS = ["Objets", "Membres inscrits", "Demandes de prêt", "Mises en relation acceptées"]

    def test_superuser_sees_indicators_and_app_list(self):
        self.client.force_login(make_user(is_staff=True, is_superuser=True))
        make_item()
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Indicateurs de la plateforme")
        for label in self.LABELS:
            self.assertContains(response, label)
        self.assertContains(response, '<span class="kt-value">1</span>', html=True)  # one item
        self.assertContains(response, 'id="content-main"')  # default app list still rendered

    def test_staff_without_superuser_sees_no_indicators(self):
        self.client.force_login(make_user(is_staff=True))
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Indicateurs de la plateforme")
