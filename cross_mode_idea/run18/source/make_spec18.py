# make_spec18.py - writes run 18's two frozen files, before the draw:
#   spec_official18.json   the DOMAIN SPEC the tool reads: only facts printed on official reference sheets, each tagged with its source
#   candidates18.json      the facts the blind draw may pick from, with the wrong value of each fixed by one rule (WRONG below)
# Sources (exact relations as printed):
#   HB44  NIST Handbook 44 (2026), Appendix C, General Tables of Units of Measurement (US customary)
#   SP811 NIST Special Publication 811, SI prefixes (kilo 10^3, centi 10^-2, milli 10^-3) and Table 6 (minute 60 s, hour 60 min, day 24 h)
#   ISO   ISO 8601 (week = 7 days; calendar year = 12 months)
#   MINT  United States Mint coin face values (nickel 5 cents, dime 10 cents, quarter 25 cents; dollar = 100 cents)
# Left out on purpose (ambiguous or not on a sheet): dozen (no official sheet), year = 52 weeks (52.14), year = 365 days (leap years),
# February, ton (short/long), cup = 8 fluid ounces ("ounce" also names a mass), rod (16.5 ft), half dollar ("dollar" names another entry).
# Not candidates (already used in runs 10b-17, kept in the spec because they are on a sheet): foot = 12 in, hour = 60 min,
# minute = 60 s, year = 12 months.
#   python make_spec18.py <out dir>
import json, sys, os

E = [  # (a, b, true value, family, source, candidate)
    ("foot", "inch", 12, "customary", "HB44", False), ("yard", "foot", 3, "customary", "HB44", True), ("yard", "inch", 36, "customary", "HB44", True),
    ("mile", "foot", 5280, "customary", "HB44", True), ("fathom", "foot", 6, "customary", "HB44", True), ("lb", "oz", 16, "customary", "HB44", True),
    ("gal", "qt", 4, "customary", "HB44", True), ("gal", "pt", 8, "customary", "HB44", True), ("qt", "pt", 2, "customary", "HB44", True),
    ("pt", "cup", 2, "customary", "HB44", True), ("tbsp", "tsp", 3, "customary", "HB44", True),
    ("km", "m", 1000, "metric", "SP811", True), ("m", "cm", 100, "metric", "SP811", True), ("cm", "mm", 10, "metric", "SP811", True),
    ("m", "mm", 1000, "metric", "SP811", True), ("kg", "g", 1000, "metric", "SP811", True), ("g", "mg", 1000, "metric", "SP811", True),
    ("l", "ml", 1000, "metric", "SP811", True),
    ("hour", "minute", 60, "time", "SP811", False), ("minute", "second", 60, "time", "SP811", False), ("year", "month", 12, "time", "ISO", False),
    ("week", "day", 7, "time", "ISO", True), ("day", "hour", 24, "time", "SP811", True), ("day", "minute", 1440, "time", "SP811", True),
    ("hour", "second", 3600, "time", "SP811", True),
    ("nickel", "cent", 5, "coins", "MINT", True), ("dime", "cent", 10, "coins", "MINT", True), ("quarter", "cent", 25, "coins", "MINT", True),
    ("dollar", "cent", 100, "coins", "MINT", True),
]
U = dict(foot=(r"(foot|feet|ft)", "foot", "feet"), inch=(r"inch(es)?", "inch", "inches"), yard=(r"yards?", "yard", "yards"), mile=(r"miles?", "mile", "miles"),
         fathom=(r"fathoms?", "fathom", "fathoms"), lb=(r"(pounds?|lbs?)", "pound", "pounds"), oz=(r"(ounces?|oz)", "ounce", "ounces"),
         gal=(r"gallons?", "gallon", "gallons"), qt=(r"quarts?", "quart", "quarts"), pt=(r"pints?", "pint", "pints"), cup=(r"cups?", "cup", "cups"),
         tbsp=(r"(tablespoons?|tbsp)", "tablespoon", "tablespoons"), tsp=(r"(teaspoons?|tsp)", "teaspoon", "teaspoons"),
         km=(r"(kilometers?|kilometres?|km)", "kilometer", "kilometers"), m=(r"(meters?|metres?)", "meter", "meters"),
         cm=(r"(centimeters?|centimetres?|cm)", "centimeter", "centimeters"), mm=(r"(millimeters?|millimetres?|mm)", "millimeter", "millimeters"),
         kg=(r"(kilograms?|kg)", "kilogram", "kilograms"), g=(r"grams?", "gram", "grams"), mg=(r"(milligrams?|mg)", "milligram", "milligrams"),
         l=(r"(liters?|litres?)", "liter", "liters"), ml=(r"(milliliters?|millilitres?|ml)", "milliliter", "milliliters"),
         hour=(r"hours?", "hour", "hours"), minute=(r"minutes?", "minute", "minutes"), second=(r"seconds?", "second", "seconds"),
         year=(r"years?", "year", "years"), month=(r"months?", "month", "months"), week=(r"weeks?", "week", "weeks"), day=(r"days?", "day", "days"),
         nickel=(r"nickels?", "nickel", "nickels"), dime=(r"dimes?", "dime", "dimes"), quarter=(r"quarters?", "quarter", "quarters"),
         dollar=(r"(dollars?|\$)", "dollar", "dollars"), cent=(r"cents?", "cent", "cents"))
WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 10: "ten", 12: "twelve", 16: "sixteen", 24: "twenty-four",
         25: "twenty-five", 36: "thirty-six", 60: "sixty", 100: "hundred", 1000: "thousand", 1440: "1,440", 3600: "3,600", 5280: "5,280"}


def WRONG(v):
    """the planted wrong value, one rule for every candidate (fixed before the draw): a power of ten -> ten times it; 2-50 -> 10;
    51-500 -> 100; above 500 -> 1000"""
    if v in (10, 100, 1000, 10000):
        return v * 10
    return 10 if v <= 50 else 100 if v <= 500 else 1000


def build():
    units = sorted({a for a, *_ in E} | {b for _, b, *_ in E})
    spec = dict(name="official-sheets-29", version=1,
                about="Facts printed on official reference sheets (NIST HB44 2026 App. C; NIST SP 811; ISO 8601; US Mint). Each entry: unit a, unit b, true values, source.",
                entries=[dict(a=a, b=b, values=[v], family=f, source=s) for a, b, v, f, s, _ in E],
                units={u: dict(pattern=U[u][0], singular=U[u][1], plural=U[u][2]) for u in units},
                number_words={str(k): v for k, v in WORDS.items()})
    cand = dict(name="g3-candidates", version=1, rule="wrong value: power of ten -> x10; 2-50 -> 10; 51-500 -> 100; above 500 -> 1000",
                candidates=[dict(entry=f"{a}>{b}", a=a, b=b, true=v, wrong=WRONG(v), family=f, source=s) for a, b, v, f, s, c in E if c])
    for c in cand["candidates"]:
        assert c["wrong"] != c["true"] and c["wrong"] > 1
    return spec, cand


if __name__ == "__main__":
    spec, cand = build()
    d = sys.argv[1]
    json.dump(spec, open(os.path.join(d, "spec_official18.json"), "w"), indent=1)
    json.dump(cand, open(os.path.join(d, "candidates18.json"), "w"), indent=1)
    fam = {}
    for c in cand["candidates"]:
        fam[c["family"]] = fam.get(c["family"], 0) + 1
    print("spec", len(spec["entries"]), "entries,", len(spec["units"]), "units | candidates", len(cand["candidates"]), fam)
