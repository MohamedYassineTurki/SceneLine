"""Conseils avant diffusion : règles fixes, sans modèle."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from producer_review.broadcast import product_advice  # noqa: E402


def product(name, description, category):
    return {"name": name, "description": description,
            "declared": {"category": category, "modes": [], "size_class": "petit", "exclusions": ""}}


def levels(items):
    return [i["level"] for i in items]


class BroadcastAdviceTest(unittest.TestCase):
    def test_tobacco_is_to_be_removed(self):
        items = product_advice(product("Cigare", "Cigare cubain", "tabac"), {}, "")
        self.assertEqual(levels(items)[0], "interdit")

    def test_sugary_drink_gets_advice_and_health_note(self):
        items = product_advice(product("Soda pomme", "Boisson gazeuse au goût de pomme", "boisson_sans_alcool"), {}, "")
        self.assertIn("conseil", levels(items))
        self.assertIn("mention", levels(items))

    def test_water_gets_no_sugar_advice(self):
        items = product_advice(product("Eau gazeuse", "Eau minérale naturelle pétillante", "boisson_sans_alcool"), {}, "")
        self.assertNotIn("mention", levels(items))

    def test_children_in_scene_are_flagged(self):
        items = product_advice(product("Soda", "Boisson gazeuse sucrée", "boisson_sans_alcool"),
                               {"summary": "Deux enfants goûtent dans la cuisine"}, "")
        sweet = next(i for i in items if i["level"] == "conseil")
        self.assertIn("enfants", sweet["text"])

    def test_alcohol_sounding_name_is_flagged(self):
        items = product_advice(product("Boisson Cidre", "Boisson gazeuse sans alcool", "boisson_sans_alcool"), {}, "")
        self.assertTrue(any("alcool" in i["title"] for i in items))

    def test_alcohol_is_regulated(self):
        items = product_advice(product("Vin rouge", "Vin de table", "boisson_alcoolisee"), {}, "")
        self.assertEqual(levels(items)[0], "encadre")


if __name__ == "__main__":
    unittest.main()
