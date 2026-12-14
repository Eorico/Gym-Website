"""Pure macro maths, kept free of Django so it is trivial to test."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal


@dataclass(frozen=True)
class Macros:
    kcal: Decimal = Decimal(0)
    protein: Decimal = Decimal(0)
    carbs: Decimal = Decimal(0)
    fat: Decimal = Decimal(0)

    def __add__(self, other: "Macros") -> "Macros":
        return Macros(self.kcal + other.kcal, self.protein + other.protein,
                      self.carbs + other.carbs, self.fat + other.fat)

    def rounded(self) -> "Macros":
        def r(value: Decimal) -> Decimal:
            return value.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        return Macros(r(self.kcal), r(self.protein), r(self.carbs), r(self.fat))


class MacroCalculator:
    @staticmethod
    def for_portion(food, grams: Decimal) -> Macros:
        factor = Decimal(grams) / Decimal(100)
        return Macros(food.kcal * factor, food.protein * factor, food.carbs * factor, food.fat * factor)

    @classmethod
    def total(cls, portions) -> Macros:
        total = Macros()
        for food, grams in portions:
            total = total + cls.for_portion(food, grams)
        return total
