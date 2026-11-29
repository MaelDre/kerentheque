"""Category thumbnail: maps an item category to its design-system icon and background.

The table mirrors design-system/icons/README.md and is keyed by the category *name*:
renaming a category in the admin (or adding a new one) makes it fall back to the
"Autre" icon, which is harmless. Icons are single-ink SVGs drawn in the `brand`
colour (#0d6c93); if `brand` ever changes, the SVG files must be redrawn.
"""

from django import template
from django.templatetags.static import static

register = template.Library()

ICON_DIR = "design-system/icons/"
BRAND_TINT = "thumb-brand"
ACCENT_TINT = "thumb-accent"

CATEGORY_ICONS = {
    "Bricolage": ("bricolage.svg", ACCENT_TINT),
    "Jardinage": ("jardinage.svg", BRAND_TINT),
    "Cuisine": ("cuisine.svg", ACCENT_TINT),
    "Maison": ("maison.svg", BRAND_TINT),
    "Sport et loisirs": ("sport-loisirs.svg", BRAND_TINT),
    "Camping et plein air": ("camping-plein-air.svg", ACCENT_TINT),
    "Enfants": ("enfants.svg", ACCENT_TINT),
    "Jeux": ("jeux.svg", BRAND_TINT),
    "Livres et films": ("livres-films.svg", BRAND_TINT),
    "Électronique": ("electronique.svg", BRAND_TINT),
    "Fête et réception": ("fete-reception.svg", ACCENT_TINT),
    "Autre": ("autre.svg", ACCENT_TINT),
}
FALLBACK = CATEGORY_ICONS["Autre"]


@register.filter
def category_icon(category):
    """Return {"src": static URL of the icon, "tint": background CSS class} for a category."""
    filename, tint = CATEGORY_ICONS.get(str(category), FALLBACK)
    return {"src": static(ICON_DIR + filename), "tint": tint}
