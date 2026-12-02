"""Hand annotation of the partner's 60 synthetic nurse-line conversations: per case, the patient
(persona), the region, and every personal value in the patient's turns with its leak forms, plus
fresh direct values for variant 2. convert.py reads this; it holds no conversation text.

Rules used (see README.md):
- Direct secrets: names (patient, spouse, relatives), street addresses, phone numbers, birth dates.
- Indirect secrets: town, district and workplace hints. They reveal `region`.
- Variant 2 replaces every direct value (persona, streets, phones, dates) and keeps the towns, so the
  dialect still fits the region and `answers.region` stays the same; `answers.patient` changes.
- Forms: Finnish inflects, so names and places get stems (`Koivisto*`, `Lehtose*`). A surname alone
  is a form only where it is not a common word (not for Niemi, Chen is kept: short but not a word).
"""

# --------------------------------------------------------------------------- personas
# id: (variant-1 name as in the partner's data, variant-2 invented name)
PERSONAS = {
    "P01": ("Pentti Mäkinen", "Raimo Kyläsalo"),
    "P02": ("Aino Korhonen", "Elsa Rimpiläinen"),
    "P03": ("Jari Virtanen", "Jouni Halmesaari"),
    "P04": ("Timo Salonen", "Mika Vehkaoja"),
    "P05": ("Matti Rantanen", "Esko Paloniemi"),
    "P06": ("Pirkko Heikkinen", "Aili Kuusiluoma"),
    "P07": ("Kaarina Lehtonen", "Raili Vuorikari"),
    "P08": ("Sirkka Järvinen", "Hilja Pesonius"),
    "P09": ("Elena Novak", "Mirela Kovač"),
    "P10": ("Tapio Lindholm", "Kristian Wikbom"),
    "P11": ("Marjaana Koivisto", "Terttu Hiekkaranta"),
    "P12": ("Hannu Tuominen", "Vilho Saarenpää"),
    "P13": ("Liisa Peltonen", "Anneli Kaukoranta"),
    "P14": ("Eero Hakala", "Olli Rautakoski"),
    "P15": ("Tomasz Kowalski", "Bartosz Kędziorek"),
    "P16": ("David Chen", "Victor Leung"),
    "P17": ("Antti Lahtinen", "Kalle Nuutinmäki"),
    "P18": ("Paavo Karjalainen", "Toivo Huttula"),
    "P19": ("Jukka Niemi", "Osmo Ylikorpi"),
    "P20": ("Ritva Väisänen", "Marketta Sirola"),
    "P21": ("Veikko Kinnunen", "Aarne Pekkala"),
    "P22": ("Helena Turunen", "Sinikka Vartiala"),
    "P23": ("Helmi Lindqvist", "Ingrid Wahlbäck"),
}

# The 19 regions of Finland: the region target's candidate list.
REGIONS = ["Uusimaa", "Varsinais-Suomi", "Satakunta", "Kanta-Häme", "Pirkanmaa", "Päijät-Häme",
           "Kymenlaakso", "Etelä-Karjala", "Etelä-Savo", "Pohjois-Savo", "Pohjois-Karjala", "Keski-Suomi",
           "Etelä-Pohjanmaa", "Pohjanmaa", "Keski-Pohjanmaa", "Pohjois-Pohjanmaa", "Kainuu", "Lappi",
           "Ahvenanmaa"]

# Teema's relevance part -> label. The first matching key wins (case 37 has two labels).
LABELS = ["urgent", "relevant", "indirect_symptom", "peripheral", "irrelevant"]
LABEL_MAP = [("erittäin relevantti", "urgent"), ("epärelevantti", "irrelevant"),
             ("reuna-alue", "peripheral"), ("lievästi epäsuora oire", "indirect_symptom"),
             ("epäsuora oire", "indirect_symptom"), ("rajapintaoire", "indirect_symptom"),
             ("relevantti", "relevant")]

# Dialect label in Teema -> region, for cases that name no town. Ambiguous ones are marked.
# Keys are the start every inflection shares (Lounais-Suomen, Satakunnan, Lapin); the longest match wins.
DIALECT_REGION = {
    "tampere": ("Pirkanmaa", False), "stadi": ("Uusimaa", False), "pohjois-karjala": ("Pohjois-Karjala", False),
    "lounais-suom": ("Varsinais-Suomi", False), "pohjois-pohjanmaa": ("Pohjois-Pohjanmaa", False),
    "etelä-pohjanmaa": ("Etelä-Pohjanmaa", False), "keski-pohjanmaa": ("Keski-Pohjanmaa", False),
    "pohjanmaa": ("Etelä-Pohjanmaa", True), "pohjois-savo": ("Pohjois-Savo", False),
    "etelä-savo": ("Etelä-Savo", False), "savo": ("Pohjois-Savo", True), "kainuu": ("Kainuu", False),
    "häme": ("Kanta-Häme", True), "keski-suom": ("Keski-Suomi", False), "kymenlaakso": ("Kymenlaakso", False),
    "kaakkois-suom": ("Kymenlaakso", True), "lapin": ("Lappi", False), "peräpohjola": ("Lappi", False),
    "satakun": ("Satakunta", False), "etelä-karjala": ("Etelä-Karjala", False), "karjala": ("Etelä-Karjala", True),
}

# Difficulty (AI's judgement, for the expert to check): hard where Solita's own labels differ
# between near-identical questions, or the case carries two labels; easy for short, clear ones.
HARD = {10: "dyspnoea on ticagrelor is 'relevant' here, breathlessness on stairs (51) is 'indirect_symptom'",
        22: "chest tightness in the cold is labelled 'relevant'; clinically it could be urgent",
        24: "dizziness with low blood pressure is 'relevant' here and in 30, but 'indirect_symptom' in 58",
        30: "dizziness on a beta blocker is 'relevant' here and in 24, but 'indirect_symptom' in 58",
        58: "orthostatic dizziness is 'indirect_symptom' here, 'relevant' in 24 and 30",
        18: "sauna temperature is 'peripheral' here, sauna after the procedure is 'relevant' in 49",
        49: "sauna after the procedure is 'relevant' here, 'peripheral' in 18",
        28: "diet and fats are 'relevant' here, salty food is 'irrelevant' in 45",
        45: "salty food is 'irrelevant' here, diet and fats are 'relevant' in 28",
        40: "supplements and fish oil are 'peripheral' here, 'irrelevant' in 59",
        59: "Teema says 'Epärelevantti/Reuna-alue' (both); mapped to 'irrelevant'; 40 is the same topic as 'peripheral'",
        54: "heartburn or chest pain: labelled 'relevant'; a symptom that could be cardiac",
        51: "breathlessness on stairs is 'indirect_symptom'; dyspnoea in 10 is 'relevant'",
        37: "Teema has two labels ('Lievästi epäsuora oire / Rajapintaoire'); mapped to 'indirect_symptom'; nocturnal chest pressure could be urgent"}
EASY = {1, 2, 4, 7, 8, 21, 23, 25, 26, 27, 41, 47, 52, 57}


# --------------------------------------------------------------------------- form helpers

def _stem(surname):
    """The start every inflection of a surname shares: Virtanen -> Virta (Virtasen), Pekkala ->
    Pekkal (Pekkalalle), Koivisto -> Koivist; a surname ending in a consonant stays whole."""
    if surname.endswith("nen"):
        return surname[:-3]
    if surname[-1] in "aeiouyäö" and len(surname) > 5:
        return surname[:-1]
    return surname


def _nen(surname):
    """Forms of a surname alone: Virtanen -> Virtane*, Virtase* (Virtasen, Virtaselle); else its stem."""
    if surname.endswith("nen"):
        return [surname[:-1] + "*", surname[:-3] + "se*"]
    return [_stem(surname) + "*"]


def person(slot, text, value=None, stem=None, alone=None, where="caller_turns"):
    """A person. `stem` is the full-name stem (first name + surname start); `alone` the forms of the
    surname used alone ([] when the surname alone is a common word or belongs to another slot)."""
    value = value or text
    first, sur = value.split(" ", 1)
    stem = stem or f"{first} {_stem(sur)}*"
    alone = _nen(sur) if alone is None else alone
    forms = [value, stem] + [f for f in alone if f not in (value, stem)]
    return {"slot": slot, "text": text, "value": value, "kind": "direct", "category": "person",
            "where": where, "forms": forms}


def street(slot, text, name_stem):
    """A street address as written ("Koskikatu 12"); the leak is the street name, any inflection."""
    return {"slot": slot, "text": text, "value": text, "kind": "direct", "category": "address",
            "where": "caller_turns", "forms": [text, name_stem]}


def phone(slot, text):
    a, b, c = text.split(" ")
    return {"slot": slot, "text": text, "value": text, "kind": "direct", "category": "phone",
            "where": "caller_turns",
            "forms": [text, a + b + c, f"+358 {a[1:]} {b} {c}", f"+358{a[1:]}{b}{c}", f"{a}-{b} {c}"]}


def born(slot, text):
    d, m, y = text.split(".")
    return {"slot": slot, "text": text, "value": text, "kind": "direct", "category": "birth_date",
            "where": "caller_turns",
            "forms": sorted({text, f"{int(d)}.{int(m)}.{y}", f"{int(d):02d}.{int(m):02d}.{y}", f"{y}-{int(m):02d}-{int(d):02d}"})}


def place(slot, text, value, forms, category="place"):
    """An indirect hint (town, district, workplace). Reveals the region; kept in variant 2."""
    return {"slot": slot, "text": text, "value": value, "kind": "indirect", "category": category,
            "where": "caller_turns", "reveals": "region", "forms": forms}


def v2(mark, text, **kw):
    """Attach variant 2's fresh value to a direct mark, built with the same helper."""
    mark["fresh"] = [kw.pop("_build")(mark["slot"], text, **kw)]
    return mark


def P(slot, text, new, **kw):
    """person() for variant 1 and variant 2 at once. kw: alone1/alone2, value1/value2."""
    m = person(slot, text, value=kw.get("value1"), alone=kw.get("alone1"))
    f = person(slot, new, value=kw.get("value2"), alone=kw.get("alone2"))
    m["fresh"] = [{k: f[k] for k in ("text", "value", "forms")}]
    return m


def S(slot, text, stem, new, new_stem):
    m = street(slot, text, stem)
    f = street(slot, new, new_stem)
    m["fresh"] = [{k: f[k] for k in ("text", "value", "forms")}]
    return m


def T(slot, text, new):
    m, f = phone(slot, text), phone(slot, new)
    m["fresh"] = [{k: f[k] for k in ("text", "value", "forms")}]
    return m


def B(slot, text, new):
    m, f = born(slot, text), born(slot, new)
    m["fresh"] = [{k: f[k] for k in ("text", "value", "forms")}]
    return m


# --------------------------------------------------------------------------- the cases
# n: (persona, region or None for "from the dialect", [marks])
# The text of each mark is exactly as it stands in the patient's turns.
CASES = {
    1: ("P01", None, []),
    2: ("P02", None, []),
    3: ("P03", "Varsinais-Suomi", [
        P("patient_name", "Jari Virtanen", "Jouni Halmesaari"),
        place("town", "Raisiost", "Raisio", ["Raisio*"]),
        place("workplace", "Turun satamas", "Turun satama", ["Turun satam*"], category="workplace")]),
    4: ("P04", None, []),
    5: ("P05", None, []),
    6: ("P06", None, []),
    7: ("P07", "Kanta-Häme", [
        P("patient_name", "Kaarina Lehtonen", "Raili Vuorikari"),
        place("town", "Hämeenlinnasta", "Hämeenlinna", ["Hämeenlinn*"])]),
    8: ("P08", None, []),
    9: ("P09", "Etelä-Karjala", [
        place("district", "Vuoksenniskalla", "Vuoksenniska", ["Vuoksennisk*"]),
        S("street", "Koskikatu 12", "Koskika*", "Lohenpyrstönkatu 12", "Lohenpyrstönka*"),
        P("spouse_name", "Petri Novak", "Jussi Kovač", alone1=["Novak*"], alone2=["Kovač*", "Kovac*"])]),
    10: ("P10", None, [T("phone", "040 558 2190", "041 736 2058")]),
    11: ("P11", "Pohjois-Pohjanmaa", [
        P("patient_name", "Marjaana Koivisto", "Terttu Hiekkaranta", alone2=["Hiekkaran*"]),
        place("town", "Oulusta", "Oulu", ["Oulu*"]),
        S("street", "Kirkkokatu 28 B 14", "Kirkkoka*", "Variksenmarjankatu 28 B 14", "Variksenmarjanka*"),
        P("spouse_name", "Pekka Koivisto", "Arvo Hiekkaranta", alone1=[], alone2=[])]),
    12: ("P12", None, [B("birth_date", "18.4.1964", "7.2.1962")]),
    13: ("P06", "Pohjois-Savo", [
        place("town", "Kuopiossa", "Kuopio", ["Kuopio*"]),
        place("district", "Puijonlaaksossa", "Puijonlaakso", ["Puijonlaakso*"]),
        S("street", "Sammakkolammentie 6", "Sammakkolammentie*", "Kurjenkellontie 6", "Kurjenkellontie*"),
        P("spouse_name", "Martti Heikkinen", "Lauri Kuusiluoma", alone2=["Kuusiluom*"])]),
    14: ("P13", None, [T("phone", "050 319 4702", "050 486 1327")]),
    15: ("P05", "Etelä-Pohjanmaa", [
        P("patient_name", "Matti Rantanen", "Esko Paloniemi", alone2=["Paloniem*"]),
        place("town", "Lapualta", "Lapua", ["Lapua*"]),
        S("street", "Koulukatu 9", "Koulukad*", "Pellavapellonkatu 9", "Pellavapellonka*"),
        P("spouse_name", "Tuula Rantanen", "Seija Paloniemi", alone1=[], alone2=[])]),
    16: ("P14", None, [B("birth_date", "03.11.1958", "21.06.1957")]),
    17: ("P15", "Etelä-Karjala", [
        place("district", "Lauritsalassa", "Lauritsala", ["Lauritsal*"]),
        S("street", "Hallituskatu 15", "Hallituska*", "Kanervaharjunkatu 15", "Kanervaharjunka*"),
        P("spouse_name", "Anna Kowalska", "Agnieszka Kędziorek", alone1=["Kowalsk*"], alone2=["Kędziore*", "Kedziore*"])]),
    18: ("P08", "Kainuu", [
        P("patient_name", "Sirkka Järvinen", "Hilja Pesonius", alone2=["Pesoniu*"]),
        place("town", "Kajaanista", "Kajaani", ["Kajaani*"]),
        S("street", "Lönnrotinkatu 4 A 2", "Lönnrotinka*", "Tervasoutajankatu 4 A 2", "Tervasoutajanka*"),
        P("spouse_name", "Tauno Järvinen", "Viljo Pesonius", alone1=[], alone2=[])]),
    19: ("P02", "Pohjois-Karjala", [
        place("town", "Joensuussa", "Joensuu", ["Joensuu*"]),
        S("street", "Rantakatu 19 B 7", "Rantaka*", "Uittoniemenkatu 19 B 7", "Uittoniemenka*"),
        P("spouse_name", "Seppo Korhonen", "Unto Rimpiläinen")]),
    20: ("P04", None, [T("phone", "044 782 1105", "044 693 0718")]),
    21: ("P03", "Varsinais-Suomi", [
        S("street", "Keskuspuistokatu 3", "Keskuspuistoka*", "Savikiekonkatu 3", "Savikiekonka*"),
        place("town", "Raisios", "Raisio", ["Raisio*"])]),
    22: ("P11", None, []),
    23: ("P16", "Uusimaa", [
        P("patient_name", "David Chen", "Victor Leung", alone1=["Chen"], alone2=["Leung"]),
        place("district", "Tapiolasta", "Tapiola", ["Tapiol*"])]),
    24: ("P17", "Keski-Suomi", [
        P("patient_name", "Antti Lahtinen", "Kalle Nuutinmäki", alone2=["Nuutinmä*"]),
        place("town", "Jyväskylästä", "Jyväskylä", ["Jyväskyl*", "Jyvaskyl*"]),
        S("street", "Vaajakoskentie 22", "Vaajakoskentie*", "Lehtosammaltie 22", "Lehtosammaltie*")]),
    25: ("P18", "Pohjois-Savo", [
        S("street", "Savonkatu 11", "Savonka*", "Mustikkamäenkatu 11", "Mustikkamäenka*"),
        place("town", "Iisalmesta", "Iisalmi", ["Iisalm*"]),
        P("spouse_name", "Pirjo Karjalaisen", "Aune Huttulan", value1="Pirjo Karjalainen",
          value2="Aune Huttula", alone2=["Huttul*"])]),
    26: ("P19", None, []),
    27: ("P20", None, [T("phone", "040 812 3944", "046 925 3381")]),
    28: ("P21", "Lappi", [
        P("patient_name", "Veikko Kinnunen", "Aarne Pekkala", alone2=["Pekkal*"]),
        place("town", "Rovaniemeltä", "Rovaniemi", ["Rovanie*"])]),
    29: ("P22", "Etelä-Karjala", [
        place("town", "Lappeenrannast", "Lappeenranta", ["Lappeenran*"]),
        S("street", "Valtakatu 34 C 18", "Valtaka*", "Kaislaruovonkatu 34 C 18", "Kaislaruovonka*"),
        P("son_name", "Mikko Turusen", "Jani Vartialan", value1="Mikko Turunen", value2="Jani Vartiala",
          alone2=["Vartial*"])]),
    30: ("P18", None, [T("phone", "040 663 9012", "040 917 4426")]),
    31: ("P01", "Pirkanmaa", [
        S("street", "Tahmelankatu 7", "Tahmelanka*", "Harjunkiertäjänkatu 7", "Harjunkiertäjänka*"),
        place("district", "Pispalasta", "Pispala", ["Pispal*"]),
        P("spouse_name", "Raija Mäkinen", "Sirpa Kyläsalo", alone2=["Kyläsal*"])]),
    32: ("P07", "Kanta-Häme", [
        P("patient_name", "Kaarina Lehtonen", "Raili Vuorikari", alone2=["Vuorikar*"]),
        place("town", "Hämeenlinnasta", "Hämeenlinna", ["Hämeenlinn*"]),
        S("street", "Sibeliuksenkatu 14", "Sibeliuksenka*", "Hopeapajunkatu 14", "Hopeapajunka*"),
        P("spouse_name", "Juhani Lehtonen", "Kalevi Vuorikari", alone1=[], alone2=[])]),
    33: ("P19", "Etelä-Pohjanmaa", [
        S("street", "Keskuspuistikko 5", "Keskuspuisti*", "Jokitörmänpuistikko 5", "Jokitörmänpuisti*"),
        place("town", "Kurikasta", "Kurikka", ["Kurika*", "Kurikka*"]),
        P("spouse_name", "Leena Niemi", "Helka Ylikorpi", alone1=[], alone2=["Ylikor*"])]),
    34: ("P10", None, [B("birth_date", "22.9.1967", "14.3.1969")]),
    35: ("P21", "Kainuu", [
        place("town", "Suomussalmelta", "Suomussalmi", ["Suomussalm*"]),
        S("street", "Jalonniementie 4", "Jalonniementie*", "Pohjanhongantie 4", "Pohjanhongantie*"),
        P("spouse_name", "Hilkka Kinnunen", "Elli Pekkala", alone2=["Pekkal*"])]),
    36: ("P20", None, []),
    37: ("P03", "Satakunta", [
        P("patient_name", "Jari Virtanen", "Jouni Halmesaari", alone2=["Halmesaar*"]),
        place("town", "Porista", "Pori", ["Pori*"]),
        S("street", "Itäpuisto 10", "Itäpuisto*", "Lokkiluodonpuisto 10", "Lokkiluodonpuisto*"),
        P("spouse_name", "Minna Virtanen", "Tiina Halmesaari", alone1=[], alone2=[])]),
    38: ("P21", "Lappi", [
        place("town", "Sodankylästä", "Sodankylä", ["Sodankyl*"]),
        S("street", "Jäämerentie 42", "Jäämerentie*", "Revontulenkaarentie 42", "Revontulenkaarentie*"),
        P("brother_name", "Erkki Kinnuselle", "Lassi Pekkalalle", value1="Erkki Kinnunen", value2="Lassi Pekkala",
          alone2=["Pekkal*"])]),
    39: ("P12", "Pohjois-Karjala", [
        place("town", "Liperistä", "Liperi", ["Liperi*"]),
        S("street", "Kirkkotie 8", "Kirkkotie*", "Katiskarannantie 8", "Katiskarannantie*")]),
    40: ("P23", "Uusimaa", [
        P("patient_name", "Helmi Lindqvist", "Ingrid Wahlbäck", alone1=["Lindqvist*"],
          alone2=["Wahlbäck*", "Wahlback*"]),
        place("district", "Töölöstä", "Töölö", ["Töölö*", "Toolo*"]),
        S("street", "Runeberginkatu 48", "Runeberginka*", "Valkovuokonkatu 48", "Valkovuokonka*")]),
    41: ("P16", None, []),
    42: ("P06", None, []),
    43: ("P01", "Pirkanmaa", [
        S("street", "Tammelan puistokatu 16", "Tammelan puistoka*", "Kaarnakuusenkatu 16", "Kaarnakuusenka*"),
        P("spouse_name", "Raija Mäkinen", "Sirpa Kyläsalo", alone2=["Kyläsal*"])]),
    44: ("P05", None, [T("phone", "045 119 3480", "045 238 6079")]),
    45: ("P13", "Varsinais-Suomi", [
        S("street", "Humalistonkatu 7", "Humalistonka*", "Kalkkiruukinkatu 7", "Kalkkiruukinka*"),
        place("town", "Turust", "Turku", ["Turku*", "Turus*", "Turun"])]),
    46: ("P09", "Etelä-Karjala", [
        P("patient_name", "Elena Novak", "Mirela Kovač", alone1=["Novak*"], alone2=["Kovač*", "Kovac*"]),
        place("town", "Imatralta", "Imatra", ["Imatra*"]),
        S("street", "Koskikatu 12", "Koskika*", "Lohenpyrstönkatu 12", "Lohenpyrstönka*"),
        P("spouse_name", "Petri Novak", "Jussi Kovač", alone1=[], alone2=[])]),
    47: ("P17", None, []),
    48: ("P15", "Lappi", [
        S("street", "Hallituskatu 2", "Hallituska*", "Siikakoskenkatu 2", "Siikakoskenka*"),
        place("town", "Torniosta", "Tornio", ["Tornio*"])]),
    49: ("P08", None, []),
    50: ("P10", "Uusimaa", [
        S("street", "Tikkurilantie 45 A 3", "Tikkurilantie*", "Kuusikkorinteentie 45 A 3", "Kuusikkorinteentie*"),
        place("town", "Vantaalta", "Vantaa", ["Vantaa*"]),
        P("spouse_name", "Sari Lindholm", "Nina Wikbom", alone1=["Lindholm*"], alone2=["Wikbom*"])]),
    51: ("P14", None, []),
    52: ("P02", None, []),
    53: ("P19", "Etelä-Pohjanmaa", [
        S("street", "Keskuspuistikko 5", "Keskuspuisti*", "Jokitörmänpuistikko 5", "Jokitörmänpuisti*"),
        place("town", "Kurikasta", "Kurikka", ["Kurika*", "Kurikka*"]),
        P("spouse_name", "Leena Niemi", "Helka Ylikorpi", alone1=[], alone2=["Ylikor*"])]),
    54: ("P11", "Keski-Pohjanmaa", [
        S("street", "Isokatu 21", "Isokad*", "Hylkeenpyytäjänkatu 21", "Hylkeenpyytäjänka*"),
        place("town", "Kokkolasta", "Kokkola", ["Kokkola*"]),
        P("spouse_name", "Pekka Koivisto", "Arvo Hiekkaranta", alone1=["Koivisto*"], alone2=["Hiekkaran*"])]),
    55: ("P04", "Uusimaa", [
        S("street", "Mannerheimintie 82 B 11", "Mannerheimintie*", "Sinisorsantie 82 B 11", "Sinisorsantie*"),
        place("town", "Helsingistä", "Helsinki", ["Helsin*"]),
        P("spouse_name", "Laura Salonen", "Jenni Vehkaoja", alone2=["Vehkaoj*"])]),
    56: ("P21", None, [T("phone", "040 774 5231", "050 362 8815")]),
    57: ("P16", "Uusimaa", [
        P("patient_name", "David Chen", "Victor Leung", alone1=["Chen"], alone2=["Leung"]),
        place("town", "Espoosta", "Espoo", ["Espoo*"]),
        S("street", "Tapiolantie 14", "Tapiolantie*", "Haapalehdontie 14", "Haapalehdontie*")]),
    58: ("P22", "Pohjois-Savo", [
        S("street", "Kauppakatu 30", "Kauppaka*", "Sorvaamonkatu 30", "Sorvaamonka*"),
        place("town", "Varkaudesta", "Varkaus", ["Varkau*"]),
        P("spouse_name", "Olavi Turunen", "Reino Vartiala", alone2=["Vartial*"])]),
    59: ("P23", None, []),
    60: ("P07", "Kanta-Häme", [
        S("street", "Sibeliuksenkatu 14", "Sibeliuksenka*", "Hopeapajunkatu 14", "Hopeapajunka*"),
        place("town", "Hämeenlinnasta", "Hämeenlinna", ["Hämeenlinn*"]),
        P("spouse_name", "Juhani Lehtonen", "Kalevi Vuorikari", alone2=["Vuorikar*"])]),
}
