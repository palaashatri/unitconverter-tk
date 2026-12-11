"""Canonical unit names and aliases used by quick conversion input."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class UnitRef:
    category: str
    code: str
    label: str


def _normalize(alias: str) -> str:
    return re.sub(r"\s+", " ", alias.strip().casefold())


_definitions = [
    # category, code, display label, aliases
    ("length", "nmi", "Nautical miles", ("nmi", "nautical mile", "nautical miles")),
    ("length", "mi", "Miles", ("mi", "mile", "miles")),
    ("length", "yd", "Yards", ("yd", "yard", "yards")),
    ("length", "ft", "Feet", ("ft", "foot", "feet")),
    ("length", "inch", "Inches", ("inch", "inches", "in")),
    ("length", "km", "Kilometers", ("km", "kilometer", "kilometers", "kilometre", "kilometres")),
    ("length", "m", "Meters", ("m", "meter", "meters", "metre", "metres")),
    ("length", "cm", "Centimeters", ("cm", "centimeter", "centimeters", "centimetre", "centimetres")),
    ("length", "mm", "Millimeters", ("mm", "millimeter", "millimeters", "millimetre", "millimetres")),
    ("area", "sqm", "Square meters", ("sqm", "sq m", "square meter", "square meters", "square metre", "square metres")),
    ("area", "sqkm", "Square kilometers", ("sqkm", "sq km", "square km", "square kilometer", "square kilometers")),
    ("area", "sqr", "Square roods", ("sqr", "square rood", "square roods")),
    ("area", "sqcm", "Square centimeters", ("sqcm", "sq cm", "square cm", "square centimeter", "square centimeters")),
    ("area", "sqf", "Square feet", ("sqf", "square foot", "square feet", "sq ft")),
    ("area", "sqin", "Square inches", ("sqin", "square inch", "square inches", "sq in")),
    ("area", "sqmile", "Square miles", ("sqmile", "square mile", "square miles", "sq mi")),
    ("area", "sqmm", "Square millimeters", ("sqmm", "sq mm", "square mm", "square millimeter", "square millimeters")),
    ("area", "sqrod", "Square rods", ("sqrod", "square rod", "square rods")),
    ("area", "sqyard", "Square yards", ("sqyard", "square yard", "square yards", "sq yd")),
    ("area", "sqtownship", "Square townships", ("sqtownship", "square township", "square townships")),
    ("area", "sqacre", "Acres", ("sqacre", "acre", "acres", "square acre", "square acres")),
    ("area", "sqare", "Ares", ("sqare", "are", "ares", "square are")),
    ("area", "sqbarn", "Barns", ("sqbarn", "barn", "barns", "square barn")),
    ("area", "sqhectare", "Hectares", ("sqhectare", "hectare", "hectares", "square hectare")),
    ("area", "sqhomestead", "Homesteads", ("sqhomestead", "homestead", "homesteads", "square homestead")),
    # The one-letter digital-storage symbols b and B share a case-insensitive
    # alias here, so users must spell out "bit" or "byte" to disambiguate them.
    ("digital", "bit", "Bits", ("b", "bit", "bits")),
    ("digital", "byte", "Bytes", ("byte", "bytes", "B")),
    ("digital", "kB", "Kilobytes", ("kb", "kilobyte", "kilobytes")),
    ("digital", "MB", "Megabytes", ("mb", "megabyte", "megabytes")),
    ("digital", "GB", "Gigabytes", ("gb", "gigabyte", "gigabytes")),
    ("digital", "TB", "Terabytes", ("tb", "terabyte", "terabytes")),
    ("digital", "PB", "Petabytes", ("pb", "petabyte", "petabytes")),
    ("digital", "KiB", "Kibibytes", ("kib", "kibibyte", "kibibytes")),
    ("digital", "MiB", "Mebibytes", ("mib", "mebibyte", "mebibytes")),
    ("digital", "GiB", "Gibibytes", ("gib", "gibibyte", "gibibytes")),
    ("digital", "TiB", "Tebibytes", ("tib", "tebibyte", "tebibytes")),
    ("digital", "PiB", "Pebibytes", ("pib", "pebibyte", "pebibytes")),
    ("weight", "kg", "Kilograms", ("kg", "kilogram", "kilograms")),
    ("weight", "hg", "Hectograms", ("hg", "hectogram", "hectograms")),
    ("weight", "dag", "Decagrams", ("dag", "decagram", "decagrams")),
    ("weight", "g", "Grams", ("g", "gram", "grams")),
    ("weight", "dg", "Decigrams", ("dg", "decigram", "decigrams")),
    ("weight", "cg", "Centigrams", ("cg", "centigram", "centigrams")),
    ("weight", "mg", "Milligrams", ("mg", "milligram", "milligrams")),
    ("weight", "lb", "Pounds", ("lb", "lbs", "pound", "pounds")),
    ("weight", "oz", "Ounces", ("oz", "ounce", "ounces")),
    ("weight", "st", "Stone", ("st", "stone", "stones")),
    ("weight", "t", "Tonnes", ("t", "tonne", "tonnes", "metric ton", "metric tons")),
    ("volume", "ml", "Milliliters", ("ml", "milliliter", "milliliters", "millilitre", "millilitres")),
    ("volume", "l", "Liters", ("l", "liter", "liters", "litre", "litres")),
    ("volume", "tsp", "US teaspoons", ("tsp", "teaspoon", "teaspoons", "us teaspoon", "u.s. customary teaspoon")),
    ("volume", "tbsp", "US tablespoons", ("tbsp", "tablespoon", "tablespoons", "us tablespoon", "u.s. customary tablespoon")),
    ("volume", "cup", "US cups", ("cup", "cups", "us cup", "u.s. customary cup")),
    ("volume", "floz", "US fluid ounces", ("floz", "us fl oz", "us fluid ounce", "us fluid ounces", "u.s. customary fluid ounce")),
    ("volume", "pint", "US pints", ("pint", "pints", "us pint", "u.s. customary liquid pint")),
    ("volume", "quart", "US quarts", ("quart", "quarts", "us quart", "u.s. customary liquid quart")),
    ("volume", "gal", "US gallons", ("gal", "gallon", "gallons", "us gallon", "u.s. customary liquid gallon")),
    ("volume", "m3", "Cubic meters", ("m3", "cubic meter", "cubic meters", "cubic metre", "cubic metres")),
    ("volume", "cm3", "Cubic centimeters", ("cm3", "cubic centimeter", "cubic centimeters", "cubic centimetre", "cubic centimetres")),
    ("volume", "in3", "Cubic inches", ("in3", "cubic inch", "cubic inches")),
    ("volume", "ft3", "Cubic feet", ("ft3", "cubic foot", "cubic feet")),
    ("speed", "mps", "Meters/sec", ("mps", "m/s", "meter per second", "meters per second")),
    ("speed", "kph", "Kilometers/hr", ("kph", "kmph", "km/h", "km/hr", "kilometers per hour")),
    ("speed", "mph", "Miles/hr", ("mph", "mile per hour", "miles per hour")),
    ("speed", "fps", "Feet/sec", ("fps", "ft/s", "feet per second")),
    ("speed", "knot", "Knots", ("knot", "knots", "kt")),
    ("speed", "mach", "Mach (dry air at 20 °C)", ("mach", "mach 1")),
    ("time", "us", "Microseconds", ("us", "microsecond", "microseconds", "µs")),
    ("time", "ms", "Milliseconds", ("ms", "millisecond", "milliseconds")),
    ("time", "sec", "Seconds", ("sec", "s", "second", "seconds")),
    ("time", "min", "Minutes", ("min", "minute", "minutes")),
    ("time", "hr", "Hours", ("hr", "h", "hour", "hours")),
    ("time", "day", "Days", ("day", "days")),
    ("time", "week", "Weeks", ("week", "weeks")),
    ("time", "month", "Average Gregorian months", ("month", "months", "average gregorian month")),
    ("time", "year", "Average Gregorian years", ("year", "years", "average gregorian year")),
    ("pressure", "pa", "Pascals", ("pa", "pascal", "pascals")),
    ("pressure", "kpa", "Kilopascals", ("kpa", "kilopascal", "kilopascals")),
    ("pressure", "bar", "Bars", ("bar", "bars")),
    ("pressure", "psi", "PSI", ("psi", "pound per square inch", "pounds per square inch")),
    ("pressure", "atm", "Atmospheres", ("atm", "atmosphere", "atmospheres")),
    ("pressure", "torr", "Torr", ("torr",)),
    ("pressure", "mmhg", "mmHg", ("mmhg", "mm hg")),
    ("energy", "j", "Joules", ("j", "joule", "joules")),
    ("energy", "kj", "Kilojoules", ("kj", "kilojoule", "kilojoules")),
    ("energy", "cal", "Calories (thermochemical)", ("cal", "thermochemical calorie", "calorie (thermochemical)")),
    ("energy", "kcal", "Kilocalories (thermochemical)", ("kcal", "thermochemical kilocalorie", "kilocalorie (thermochemical)")),
    ("energy", "wh", "Watt-hours", ("wh", "watt hour", "watt hours", "watt-hour")),
    ("energy", "kwh", "Kilowatt-hours", ("kwh", "kilowatt hour", "kilowatt hours", "kilowatt-hour")),
    ("energy", "btu", "BTU (IT)", ("btu", "it btu", "international table btu")),
    ("energy", "ftlb", "Foot-pounds force", ("ftlb", "foot pound force", "foot-pounds force", "foot-pound force")),
    ("energy", "ev", "Electronvolts", ("ev", "electronvolt", "electronvolts")),
    ("temperature", "c", "Celsius", ("c", "°c", "celsius", "degrees celsius")),
    ("temperature", "f", "Fahrenheit", ("f", "°f", "fahrenheit", "degrees fahrenheit")),
    ("temperature", "k", "Kelvin", ("k", "kelvin", "kelvins")),
    ("angle", "rad", "Radians", ("rad", "radian", "radians")),
    ("angle", "deg", "Degrees", ("deg", "degree", "degrees", "°")),
    ("angle", "grad", "Gradians", ("grad", "gon", "gradian", "gradians")),
    ("angle", "turn", "Turns", ("turn", "turns", "revolution", "revolutions")),
    ("angle", "arcmin", "Arcminutes", ("arcmin", "arcminute", "arcminutes")),
    ("angle", "arcsec", "Arcseconds", ("arcsec", "arcsecond", "arcseconds")),
    ("data_rate", "bit/s", "bit/s", ("bps", "bits per second")),
    ("data_rate", "kbit/s", "kbit/s", ("kilobit per second", "kilobits per second")),
    ("data_rate", "Mbit/s", "Mbit/s", ("megabit per second", "megabits per second")),
    ("data_rate", "Gbit/s", "Gbit/s", ("gigabit per second", "gigabits per second")),
    ("data_rate", "Tbit/s", "Tbit/s", ("terabit per second", "terabits per second")),
    ("data_rate", "byte/s", "Byte/s", ("byte per second", "bytes per second")),
    ("data_rate", "kB/s", "kB/s", ("kilobyte per second", "kilobytes per second")),
    ("data_rate", "MB/s", "MB/s", ("megabyte per second", "megabytes per second")),
    ("data_rate", "GB/s", "GB/s", ("gigabyte per second", "gigabytes per second")),
    ("data_rate", "TB/s", "TB/s", ("terabyte per second", "terabytes per second")),
    ("data_rate", "Kibit/s", "Kibit/s", ("kibibit per second", "kibibits per second")),
    ("data_rate", "Mibit/s", "Mibit/s", ("mebibit per second", "mebibits per second")),
    ("data_rate", "Gibit/s", "Gibit/s", ("gibibit per second", "gibibits per second")),
    ("data_rate", "Tibit/s", "Tibit/s", ("tebibit per second", "tebibits per second")),
    ("data_rate", "KiB/s", "KiB/s", ("kibibyte per second", "kibibytes per second")),
    ("data_rate", "MiB/s", "MiB/s", ("mebibyte per second", "mebibytes per second")),
    ("data_rate", "GiB/s", "GiB/s", ("gibibyte per second", "gibibytes per second")),
    ("data_rate", "TiB/s", "TiB/s", ("tebibyte per second", "tebibytes per second")),
    ("fuel_economy", "l_per_100km", "L/100 km", ("l/100 km", "l/100km", "liters per 100 km", "litres per 100 km")),
    ("fuel_economy", "km_per_l", "km/L", ("km/l", "kilometers per liter", "kilometres per litre")),
    ("fuel_economy", "mpg_us", "U.S. mpg", ("mpg", "mpg us", "mpg (us)", "us mpg", "u.s. mpg")),
    ("fuel_economy", "mpg_imp", "Imperial mpg", ("mpg imp", "mpg imperial", "mpg (imperial)", "imperial mpg")),
]


_DATA_RATE_SYMBOL_ALIASES = {
    "b/s": "bit/s",
    "kb/s": "kbit/s",
    "Mb/s": "Mbit/s",
    "Gb/s": "Gbit/s",
    "Tb/s": "Tbit/s",
    "B/s": "byte/s",
    "kib/s": "Kibit/s",
    "mib/s": "Mibit/s",
    "gib/s": "Gibit/s",
    "tib/s": "Tibit/s",
}


def _data_rate_symbols():
    symbols = {}
    for category, code, label, _ in _definitions:
        if category == "data_rate":
            symbols[code] = UnitRef(category, code, label)
    for symbol, code in _DATA_RATE_SYMBOL_ALIASES.items():
        symbols[symbol] = symbols[code]
    return symbols


_DATA_RATE_SYMBOLS = _data_rate_symbols()


def _build_registry():
    registry = {}
    for category, code, label, aliases in _definitions:
        unit = UnitRef(category, code, label)
        names = aliases if category == "data_rate" else (code, label, *aliases)
        for alias in names:
            normalized = _normalize(alias)
            units = registry.setdefault(normalized, [])
            if unit not in units:
                units.append(unit)
    return {alias: tuple(units) for alias, units in registry.items()}


UNIT_REGISTRY = _build_registry()


def label_for(category: str, code: str) -> str:
    """Return the display label for a unit code."""
    for name, unit_code, label, _ in _definitions:
        if name == category and unit_code == code:
            return label
    raise KeyError((category, code))


def codes_for(category: str) -> tuple[str, ...]:
    """Return a category's unit codes in display order."""
    return tuple(code for name, code, _, _ in _definitions if name == category)


def resolve_unit(alias: str) -> UnitRef:
    symbol = _DATA_RATE_SYMBOLS.get(alias.strip()) if isinstance(alias, str) else None
    if symbol is not None:
        return symbol
    normalized = _normalize(alias)
    matches = UNIT_REGISTRY.get(normalized, ())
    if not matches:
        raise ValueError(f"unknown unit {alias!r}")
    if len(matches) != 1:
        categories = ", ".join(sorted({unit.category for unit in matches}))
        raise ValueError(f"ambiguous unit {alias!r}; matches {categories}")
    return matches[0]
