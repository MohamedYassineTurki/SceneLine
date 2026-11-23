"""SceneLine · conseils au producteur avant diffusion (étape 4).

Pour chaque placement intégré, des repères sur la loi et la santé du public, calculés par des règles fixes à
partir de la fiche produit, de la scène et du lieu déclaré. Aucun modèle n'intervient : chaque conseil cite sa
raison et, quand elle existe, sa source. Ces repères sont indicatifs et ne remplacent pas l'avis d'un juriste.

broadcast.json : choix du producteur sur la mention santé proposée (affichée ou non dans le lecteur).
"""

import re
import threading
from datetime import datetime, timezone

from integration.render import renders
from producer_review.decisions import read
from product_matcher.catalog import effective, load_catalog
from video_analyzer.review import replace_json

LOCK = threading.RLock()

HEALTH_NOTE = "Pour votre santé, évitez de manger trop gras, trop sucré, trop salé."
DISCLAIMER = "Repères indicatifs, à vérifier avec un juriste avant diffusion."

SWEET = ["gazeus", "soda", "sucr", "sirop", "jus", "nectar", "chocolat", "bonbon", "confiserie", "biscuit",
         "gâteau", "gateau", "pâtisserie", "patisserie", "glace", "énergisant", "energisant", "cola", "limonade"]
WATER = [r"\beau\b", r"\beaux\b", "water", "minérale", "minerale"]
ALCOHOL_WORDS = ["cidre", "bière", "biere", "vin", "whisky", "vodka", "rhum", "liqueur", "champagne", "apéritif", "aperitif"]
MINORS = ["enfant", "child", "kid", "bébé", "bebe", "baby", "élève", "eleve", "écolier", "ecolier", "adolescent", "teen", "mineur"]
SPORT_HEALTH = ["sport", "gym", "match", "course", "entraînement", "entrainement", "hôpital", "hopital", "clinique",
                "médecin", "medecin", "santé", "sante", "régime", "regime"]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def has(text, words):
    return any(re.search(w, text) if w.startswith("\\b") else w in text for w in words)


def item(level, title, text, source=""):
    return {"level": level, "title": title, "text": text, "source": source}


def scene_of(folder, start_ms):
    data = read(folder, "sceneline.json", {})
    for scene in data.get("scenes", []):
        if scene.get("start_ms", 0) <= start_ms < scene.get("end_ms", 0):
            return scene
    return {}


def product_advice(product, scene, location):
    """Conseils pour un produit placé dans une scène. Renvoie une liste ordonnée, du plus strict au plus léger."""
    attrs = effective(product)
    category, flags = attrs["category"], set(attrs["flags"])
    text = (product.get("name", "") + " " + product.get("description", "")).lower()
    scene_text = " ".join(str(scene.get(k, "")) for k in ("summary", "location", "tone", "cultural_cues")).lower()
    minors = has(scene_text, MINORS)
    items = []

    if category == "tabac" or "tabac" in flags:
        items.append(item("interdit", "Tabac : placement à retirer",
                          "La publicité en faveur du tabac est interdite en France et en Tunisie, y compris de façon "
                          "indirecte. SceneLine déconseille ce placement.",
                          "France : loi Évin (1991) · Tunisie : loi n° 98-17 du 23 février 1998"))
    if category == "boisson_alcoolisee" or "alcool" in flags:
        items.append(item("encadre", "Alcool : publicité très encadrée",
                          "En France, la loi Évin limite strictement la publicité pour l'alcool et l'interdit à la "
                          "télévision. Vérifiez les règles du pays de diffusion avant de garder ce placement."
                          + (" La scène semble montrer des mineurs : SceneLine déconseille ce placement." if minors else ""),
                          "France : loi Évin (1991), Code de la santé publique"))
    if category == "pharmacie_sante" or "sante" in flags:
        items.append(item("encadre", "Produit de santé : règles particulières",
                          "La publicité pour les médicaments est soumise à des règles propres à chaque pays. "
                          "Vérifiez qu'un placement est autorisé pour ce produit."))

    food = category in ("alimentaire", "boisson_sans_alcool")
    if food and has(text, SWEET) and not has(text, WATER):
        detail = ("Ne le montrez pas consommé par un enfant, ni dans une scène de sport ou de santé, et évitez une "
                  "consommation excessive à l'écran.")
        if minors:
            detail = "La scène semble montrer des enfants : SceneLine déconseille d'y placer ce produit. " + detail
        elif has(scene_text, SPORT_HEALTH):
            detail = "La scène évoque le sport ou la santé : le message serait contradictoire. " + detail
        items.append(item("conseil", "Produit sucré : à montrer avec mesure", detail))
        items.append(item("mention", "Mention santé proposée",
                          "SceneLine propose d'afficher une courte mention pendant le placement, pour ne pas "
                          "encourager la surconsommation. En France, elle est obligatoire sur la publicité de ces "
                          "produits ; pour un placement, c'est un choix du producteur.",
                          "France : décret n° 2007-263 du 27 février 2007"))

    if category != "boisson_alcoolisee" and "alcool" not in flags and has(text, ALCOHOL_WORDS):
        items.append(item("conseil", "Nom qui évoque l'alcool",
                          "Le nom du produit peut faire penser à une boisson alcoolisée. Vérifiez que la scène ne "
                          "laisse pas croire que les personnages boivent de l'alcool."))
    return items


def load_choices(folder):
    return read(folder, "broadcast.json", {"health_note": {}})


def set_health_note(folder, proposal_id, enabled, by=""):
    with LOCK:
        if proposal_id not in renders(folder):
            raise KeyError(proposal_id)
        store = load_choices(folder)
        store.setdefault("health_note", {})[proposal_id] = {"enabled": bool(enabled), "text": HEALTH_NOTE,
                                                            "by": str(by)[:80], "at": now()}
        replace_json(folder / "broadcast.json", store)
    return store


def advice(folder, location=""):
    """Conseils avant diffusion pour chaque placement intégré, avec le choix du producteur sur la mention santé."""
    products = {p["id"]: p for p in load_catalog(folder)["products"]}
    choices = load_choices(folder).get("health_note", {})
    out = {}
    for pid, record in renders(folder).items():
        product = products.get(record["product_id"])
        items = [item("ok", "Placement signalé à l'écran",
                      "Le pictogramme « P » apparaît pendant toute la durée du placement.")]
        if product:
            items += product_advice(product, scene_of(folder, record["source_interval"]["start_ms"]), location)
        proposed = any(i["level"] == "mention" for i in items)
        choice = choices.get(pid, {})
        out[pid] = {"items": items, "health_note": {"proposed": proposed, "text": HEALTH_NOTE,
                                                    "enabled": proposed and bool(choice.get("enabled")),
                                                    "at": choice.get("at")},
                    "disclaimer": DISCLAIMER}
    return out


__all__ = ["HEALTH_NOTE", "advice", "product_advice", "set_health_note"]
