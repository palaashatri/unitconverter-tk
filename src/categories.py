"""The factor-based converter tabs, defined in one place.

Unit codes, labels and aliases live in unit_registry; factors live in the
convert_* modules. This module only says which units each tab shows.
"""

from dataclasses import dataclass
from types import ModuleType

from . import (
    convert_angle, convert_area, convert_data_rate, convert_digital,
    convert_energy, convert_fuel_economy, convert_length, convert_pressure,
    convert_speed, convert_time, convert_volume, convert_weight,
)
from .unit_registry import codes_for, label_for


@dataclass(frozen=True)
class Category:
    key: str
    tab: str
    title: str
    converter: ModuleType
    default_pair: tuple[str, str]
    registry_name: str
    codes: tuple[str, ...] = ()

    def unit_labels(self) -> dict[str, str]:
        """Map each display label to its unit code, in display order."""
        codes = self.codes or codes_for(self.registry_name)
        return {label_for(self.registry_name, code): code for code in codes}


CATEGORIES = (
    Category("length", "Length", "Length Converter", convert_length, ("km", "mi"), "length"),
    Category("area", "Area", "Area Converter", convert_area, ("sqm", "sqf"), "area"),
    Category("digital", "Digital", "Digital Storage Converter", convert_digital,
             ("GB", "MB"), "digital"),
    Category("weight", "Weight", "Weight Converter", convert_weight, ("kg", "lb"), "weight"),
    Category("volume", "Volume", "Volume Converter", convert_volume, ("l", "gal"), "volume",
             ("ml", "l", "cup", "floz", "pint", "quart", "gal", "m3", "cm3", "in3", "ft3")),
    Category("speed", "Speed", "Speed Converter", convert_speed, ("kph", "mph"), "speed"),
    Category("time", "Time", "Time Converter", convert_time, ("hr", "min"), "time"),
    Category("pressure", "Pressure", "Pressure Converter", convert_pressure,
             ("bar", "psi"), "pressure"),
    Category("energy", "Energy", "Energy Converter", convert_energy, ("kcal", "kj"), "energy"),
    Category("angle", "Angle", "Angle Converter", convert_angle, ("deg", "rad"), "angle"),
    Category("data_rate", "Data rate", "Data Rate Converter", convert_data_rate,
             ("Mbit/s", "MB/s"), "data_rate"),
    Category("fuel_economy", "Fuel economy", "Fuel Economy Converter",
             convert_fuel_economy, ("l_per_100km", "mpg_us"), "fuel_economy"),
    Category("cooking", "Cooking", "Cooking Volume Converter", convert_volume,
             ("cup", "ml"), "volume",
             ("ml", "l", "tsp", "tbsp", "cup", "floz", "pint", "quart", "gal")),
)

BY_KEY = {category.key: category for category in CATEGORIES}
