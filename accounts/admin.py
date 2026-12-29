from django import forms
from django.contrib import admin, messages

from items.neighborhood_map import zone_choices
from moderation.services import reactivate_user, suspend_user

from .models import Neighborhood, User


class NeighborhoodAdminForm(forms.ModelForm):
    # A closed list of the drawn zones rather than free text, to avoid typos in the identifiers.
    map_key = forms.ChoiceField(
        label="Zone de la carte",
        required=False,
        help_text="La zone du plan qui représente ce quartier. Une zone ne peut servir qu'à un seul quartier.",
    )

    class Meta:
        model = Neighborhood
        fields = ["name", "position", "is_active", "map_key"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["map_key"].choices = [("", "Aucune zone")] + zone_choices()

    def clean_map_key(self):
        # Store NULL, not "", when no zone is chosen: several neighbourhoods may have no zone.
        return self.cleaned_data["map_key"] or None


@admin.register(Neighborhood)
class NeighborhoodAdmin(admin.ModelAdmin):
    form = NeighborhoodAdminForm
    list_display = ["name", "position", "is_active", "map_key"]
    list_editable = ["position", "is_active"]
    search_fields = ["name"]


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["email", "pseudo", "neighborhood", "status", "date_joined", "is_staff"]
    list_filter = ["is_active", "is_staff", "neighborhood"]
    search_fields = ["email", "pseudo"]
    ordering = ["-date_joined"]
    fields = [
        "email",
        "pseudo",
        "neighborhood",
        "phone",
        "share_email",
        "share_phone",
        "is_active",
        "is_staff",
        "is_superuser",
        "terms_accepted_at",
        "date_joined",
        "last_login",
        "deleted_at",
    ]
    # La suspension passe par les actions pour que les demandes en attente soient annulées.
    readonly_fields = ["is_active", "terms_accepted_at", "date_joined", "last_login", "deleted_at"]
    actions = ["suspend", "reactivate"]

    @admin.display(description="statut")
    def status(self, obj):
        if obj.deleted_at:
            return "Supprimé"
        return "Suspendu" if not obj.is_active else "Actif"

    def has_add_permission(self, request):
        return False  # les comptes se créent par le lien magique (ou `createsuperuser`)

    def has_delete_permission(self, request, obj=None):
        return False  # suppression uniquement par l'utilisateur lui-même (anonymisation)

    @admin.action(description="Suspendre les comptes sélectionnés")
    def suspend(self, request, queryset):
        for user in queryset.filter(is_active=True):
            suspend_user(user)
        self.message_user(request, "Comptes suspendus.", messages.SUCCESS)

    @admin.action(description="Réactiver les comptes sélectionnés")
    def reactivate(self, request, queryset):
        count = sum(reactivate_user(user) for user in queryset.filter(is_active=False))
        self.message_user(request, f"{count} compte(s) réactivé(s).", messages.SUCCESS)
