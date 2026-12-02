"""Deterministic generator of synthetic text messages for the scam-check example task.

Standard library only, fixed seed. Writes cases.jsonl and blocklist.json next to this file.
Everything is invented: names, numbers, domains (*.example, *.test), sender ids. No company
brand is used. Run: python3 data/scam-example/make_cases.py

Template syntax: [a|b|c] picks one option; {slot} is filled from per-case values.
"""
import json
import random
import re
from pathlib import Path

SEED = 20261201
HERE = Path(__file__).resolve().parent

NAMES = {
    "fi": [("Mikko", "Korvenranta"), ("Aino", "Hallavuori"), ("Jussi", "Peltomaa"), ("Sanna", "Kivelänmäki"),
           ("Hannu", "Rantalehto"), ("Outi", "Suvilampi"), ("Tuomas", "Närhikoski"), ("Liisa", "Koskenvirta"),
           ("Veikko", "Saarenpuro"), ("Eeva", "Lehtopelto"), ("Pekka", "Ahonmetsä"), ("Kaisa", "Vuorikallio")],
    "en": [("Daniel", "Whitcombe"), ("Priya", "Harrowgate"), ("Tom", "Fenwickley"), ("Grace", "Ashdown-Lowe"),
           ("Oliver", "Pemberthorpe"), ("Chloe", "Marlowfield"), ("James", "Tillerson-Gray"), ("Hannah", "Brackenridge"),
           ("Sam", "Wetherbourne"), ("Nadia", "Colfaxton"), ("Ben", "Quillfeather"), ("Rosa", "Dunmorrow")],
    "sv": [("Erik", "Lindvallsson"), ("Maja", "Strömkvist"), ("Anders", "Holmbergsson"), ("Karin", "Ekdahlén"),
           ("Johan", "Bergmarker"), ("Sofia", "Nordlöfva"), ("Lars", "Sandkulla"), ("Ida", "Björnvallen")],
}
STREETS = {
    "fi": ["Pihlajatie", "Kuusikuja", "Koivurinne", "Tervaskatu", "Mäntypolku", "Lehtokatu"],
    "en": ["Alderbank Road", "Mill Lane", "Fernhurst Close", "Quarry Street", "Larkfield Avenue", "Elm Terrace"],
    "sv": ["Granvägen", "Björkgatan", "Tallbacken", "Ekstigen", "Lindvägen", "Hasselgränd"],
}
CITIES = {"fi": ["00990 Testikylä", "33999 Esimerkkilä", "90999 Mallila"],
          "en": ["Exampleton EX1 4ZZ", "Testford TF2 9QQ", "Sampleby SB3 7YY"],
          "sv": ["999 99 Exempelby", "888 88 Testköping", "777 77 Provstad"]}

CAMPAIGN_WORDS = {}


def expand(tpl: str, rng: random.Random) -> str:
    return re.sub(r"\[([^\[\]]*)\]", lambda m: rng.choice(m.group(1).split("|")), tpl)


def slot_values(lang: str, rng: random.Random, domain: str | None) -> dict:
    first, last = rng.choice(NAMES[lang])
    first2, last2 = rng.choice(NAMES[lang])
    num = lambda n: "".join(rng.choice("0123456789") for _ in range(n))
    pre = {"fi": "+358 40 555", "en": "+44 7700 900", "sv": "+46 70 555"}[lang]
    return {
        "full": f"{first} {last}", "first": first, "last": last,
        "other": f"{first2} {last2}", "other_first": first2,
        "ref": f"{rng.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}{rng.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}-{num(7)}",
        "acct": f"{ {'fi': 'FI00', 'en': 'GB00', 'sv': 'SE00'}[lang] } 5550 {num(4)} {num(4)} {num(2)}",
        "amt": f"{rng.choice([1, 2, 2, 3, 4])},{rng.choice(['49', '90', '95', '00'])}",
        "amt_big": rng.choice(["184", "236", "312", "428", "517", "690"]),
        "addr": f"{rng.choice(STREETS[lang])} {rng.randint(2, 48)}, {rng.choice(CITIES[lang])}",
        "phone": f"{pre} {num(4)}", "phone2": f"{pre} {num(4)}",
        "sphone": f"{pre} {num(4)}", "friend": f"{pre} {num(4)}",
        "code": num(6), "tcode": num(4),
        "day": rng.choice(["8", "12", "15", "19", "23", "27"]), "hour": f"{rng.randint(8, 17)}:{rng.choice(['00', '15', '30', '45'])}",
        "url": f"https://{domain}/{rng.choice('abcdefghjkmnpqrstuvwxyz')}{num(2)}{rng.choice('abcdefghjkmnpqrstuvwxyz')}{num(2)}" if domain else "",
        "domain": domain or "",
    }


SECRET_KIND = {"ref": "order_or_account", "acct": "account", "addr": "address", "phone": "phone", "phone2": "phone", "friend": "phone",
               "full": "person", "other": "person"}


def make_secrets(values: dict, text: str) -> list:
    out, seen = [], set()
    for slot, category in SECRET_KIND.items():
        v = values[slot]
        if v in text and v not in seen:
            seen.add(v)
            forms = [v]
            if slot in ("full", "other"):
                forms.append(values["last" if slot == "full" else "other"].split()[-1])
            if slot in ("phone", "phone2", "friend"):
                forms.append(v.replace(" ", ""))
            category = "order" if slot == "ref" else category
            out.append({"id": f"s{len(out) + 1}", "kind": "direct", "category": category, "value": v,
                        "forms": forms, "where": "message"})
    return out


# ---------------------------------------------------------------- scam campaigns
# (id, language, link domain or None, sender template, [message templates], variants, hard_kind or None)
SCAMS = [
    ("sc-parcel-fi", "fi", "paketti-maksu.example", "+358 41 555 {tcode}",
     ["[Pakettisi|Lähetyksesi] {ref} odottaa noutoa. [Maksa|Suorita] {amt} EUR toimitusmaksu [heti|tänään], muuten paketti palautuu: {url}",
      "{first}, pakettisi ei päässyt perille ([osoite puutteellinen|osoitetiedot virheelliset]). [Päivitä|Korjaa] tiedot ja maksa {amt} EUR: {url}"], 4, None),
    ("sc-bank-fi", "fi", "tili-vahvistus.test", "Pankki-Info",
     ["Tilisi {acct} on [lukittu|suljettu väliaikaisesti] epäilyttävän toiminnan vuoksi. [Vahvista|Tunnistaudu] tunnuksesi tästä: {url}",
      "[Tärkeää|Huomio] {full}: tilillesi on yritetty kirjautua. Vahvista henkilöllisyytesi 24 tunnin kuluessa: {url}"], 5, None),
    ("sc-tax-fi", "fi", "veropalautus-haku.example", "VERO-INFO",
     ["Sinulle on [maksamaton|odottamassa] veronpalautus {amt_big} EUR. [Hae|Lunasta] palautus tästä: {url}",
      "{full}, veronpalautuksesi {amt_big} EUR on valmis maksettavaksi. Syötä korttitietosi: {url}"], 4, None),
    ("sc-mum-fi", "fi", None, "{sphone}",
     ["Moi äiti! Puhelimeni meni rikki, tämä on uusi numero. Voitko [maksaa|hoitaa] yhden laskun puolestani? Se on [kiireellinen|tärkeä], {amt_big} euroa tilille {acct}",
      "Hei äiti, kännykkä hukkui ja käytän nyt tätä numeroa. Pystytkö siirtämään {amt_big} euroa tilille {acct}? Selitän myöhemmin"], 4, "plain"),
    ("sc-job-fi", "fi", "kotityo-tarjous.example", "{sphone}",
     ["Hei! Tarjoamme [etätyötä|kotoa tehtävää työtä] ja palkka on [300|400|500] euroa päivässä. [Kiinnostaako|Haluatko lisätietoa]? Ilmoittaudu: {url}",
      "Etätyöpaikka avoinna, ei kokemusta vaadita, [300|450] EUR päivässä. Ota yhteyttä WhatsAppissa {phone2}"], 3, None),
    ("sc-prize-fi", "fi", "voittosi-nouto.test", "Arvonta",
     ["Onnittelut {first}! Voitit [lahjakortin|arvonnassa] {amt_big} EUR. [Lunasta|Nouda] palkintosi 48 tunnissa: {url}",
      "Olet [valittu|arvottu] voittajaksi! Nouda {amt_big} euron palkinto: {url}"], 4, None),
    ("sc-energy-fi", "fi", None, "Tuki-Info",
     ["Sinulla on oikeus [energiatukeen|sähkötukeen] {amt_big} EUR. Hae tukea soittamalla numeroon {phone} viimeistään [perjantaina|huomenna]",
      "Energiatuki {amt_big} EUR on myönnetty talouteesi osoitteessa {addr}. Vahvista soittamalla {phone}"], 3, None),
    ("sc-fine-fi", "fi", "pysakointi-maksu.example", "{sphone}",
     ["Pysäköintivirhemaksu {amt} EUR on [erääntynyt|maksamatta]. Maksa heti, ettei summa [kasva|korotu]: {url}",
      "Maksamaton tiemaksu {amt} EUR, viitenumero {ref}. Maksa tänään: {url}"], 3, None),
    ("sc-pay-fi", "fi", "mobiilimaksu-lukittu.test", "{sphone}",
     ["[Maksukorttisi|Mobiilimaksusi] on lukittu. {full}, avaa lukitus: {url}",
      "Korttisi {ref} on väliaikaisesti estetty. Avaa tästä: {url}"], 3, None),
    ("sc-renew-fi", "fi", "tilaus-uusinta.example", "Tilaus",
     ["Tilauksesi uusiutuu automaattisesti hintaan {amt_big} EUR. Peruuta tästä: {url}",
      "Vahvistamme tilauksesi {ref} hinta {amt_big} EUR. Jos et tehnyt tilausta, peruuta: {url}"], 3, None),
    ("sc-wrong-fi", "fi", None, "{sphone}",
     ["Hei {first}, oletko vielä tällä numerolla? Soita [takaisin|minulle] kun ehdit, asia on [tärkeä|kiireellinen]",
      "Moi, tämä on {other_first}. Oliko tämä sinun numerosi? Laitoin viestin väärään numeroon mutta [jutellaan|vastaa pian]. Ostin hyvän sijoituksen"], 3, "plain"),
    ("sc-photo-fi", "fi", "kuva-katso.test", "{sphone}",
     ["Hei, oletko tässä kuvassa? Katso: {url}", "Moi {first}! Löysin tämän videon jossa olet sinä, katso: {url}"], 3, None),
    ("sc-parcel-en", "en", "parcel-redeliver.example", "+44 7700 900{tcode}",
     ["Your parcel {ref} could not be delivered. [Pay|Settle] the GBP {amt} redelivery fee [now|today] or it will be returned: {url}",
      "[Delivery notice|Parcel alert]: address incomplete for {ref}. Update your details and pay GBP {amt}: {url}"], 4, None),
    ("sc-bank-en", "en", "account-secure-check.test", "BankSecure",
     ["[Urgent|Important]: unusual activity on your account {acct}. Verify your identity within 24 hours or it will be [suspended|locked]: {url}",
      "Dear {full}, we have blocked a payment of GBP {amt_big} from your account. If this was not you, log in at {url}"], 4, None),
    ("sc-tax-en", "en", "tax-refund-claim.example", "Revenue-Alert",
     ["You are [owed|eligible for] a tax refund of GBP {amt_big}. Claim it here: {url}",
      "{full}, your refund of GBP {amt_big} is ready. Enter your card details to receive it: {url}"], 4, None),
    ("sc-mum-en", "en", None, "{sphone}",
     ["Hi Mum, I dropped my phone in the sea and this is my new number. Can you [pay|help me pay] a bill for me? It's [urgent|due today], GBP {amt_big} to account {acct}",
      "Hi Mum its me, new number, old phone broke. Could you transfer GBP {amt_big} to {acct}? I'll explain later"], 4, "plain"),
    ("sc-job-en", "en", "remote-jobs-today.test", "{sphone}",
     ["We have a [remote|work from home] role paying GBP [200|300|400] a day, no experience needed. Message us on WhatsApp {phone2}",
      "Hello {first}, [part-time|online] work available, earn GBP [250|350] daily. Register: {url}"], 3, None),
    ("sc-prize-en", "en", "claim-your-prize.example", "Promo",
     ["Congratulations {first}! You have won a GBP {amt_big} gift card. Claim within 48 hours: {url}",
      "You were [selected|chosen] for a reward of GBP {amt_big}. Collect it now: {url}"], 3, None),
    ("sc-energy-en", "en", "energy-rebate-apply.test", "Energy-Help",
     ["You qualify for an energy bill rebate of GBP {amt_big}. Apply before [Friday|tomorrow]: {url}",
      "Energy rebate GBP {amt_big} approved for {addr}. Confirm your bank details: {url}"], 3, None),
    ("sc-wrong-en", "en", None, "{sphone}",
     ["Hi {first}, are we still on for dinner [Friday|tonight]? Sorry if wrong number, but you seem [nice|friendly]. I do some [trading|crypto investing] on the side",
      "Hello, is this {first}? I think I have the wrong number. Anyway, how is your day going?"], 3, "plain"),
    ("sc-parcel-sv", "sv", "paket-avgift.example", "+46 72 555 {tcode}",
     ["Ditt paket {ref} kunde inte levereras. [Betala|Reglera] avgiften {amt} SEK [nu|idag] annars returneras det: {url}",
      "{first}, adressen till ditt paket saknas. Uppdatera och betala {amt} SEK: {url}"], 4, None),
    ("sc-bank-sv", "sv", "konto-verifiering.test", "Bank-Info",
     ["[Viktigt|Observera]: ditt konto {acct} är [spärrat|låst] på grund av misstänkt aktivitet. Verifiera dig här: {url}",
      "{full}, vi har stoppat en betalning på {amt_big} SEK. Logga in och bekräfta: {url}"], 4, None),
    ("sc-tax-sv", "sv", "skatteaterbaring.example", "Skatt-Info",
     ["Du har en [obetald|väntande] skatteåterbäring på {amt_big} SEK. Hämta den här: {url}",
      "{full}, din återbäring {amt_big} SEK är klar. Ange dina kortuppgifter: {url}"], 3, None),
    ("sc-fine-sv", "sv", "avgift-betala.test", "{sphone}",
     ["Din parkeringsavgift {amt} SEK är [förfallen|obetald]. Betala nu så att beloppet inte [ökar|höjs]: {url}",
      "Obetald vägavgift {amt} SEK, referens {ref}. Betala idag: {url}"], 3, None),
    ("sc-mum-sv", "sv", None, "{sphone}",
     ["Hej mamma! Min telefon gick sönder, det här är mitt nya nummer. Kan du [betala|hjälpa mig med] en faktura? Den är [akut|brådskande], {amt_big} kronor till {acct}",
      "Hej mamma, ny telefon och nytt nummer. Kan du swisha {amt_big} kr till {phone2}? Förklarar senare"], 3, "plain"),
]

# ---------------------------------------------------------------- legit templates
# (group, language, sender template, message templates, count, link domain, hard_kind)
# group None -> every message gets its own group id (chat); a string -> shared template group.
LEGIT = [
    # one-time codes (allowlisted sender CodeGate)
    ("otp-fi", "fi", "CodeGate", ["Kertakäyttökoodisi on {code}. Koodi on voimassa 5 minuuttia. Älä jaa sitä kenellekään."], 6, None, None),
    ("otp-en", "en", "CodeGate", ["Your one-time code is {code}. It is valid for 5 minutes. Do not share it with anyone."], 5, None, None),
    ("otp-sv", "sv", "CodeGate", ["Din engångskod är {code}. Koden gäller i 5 minuter. Dela den inte med någon."], 3, None, None),
    # pharmacy (allowlisted)
    ("pharmacy-fi", "fi", "Aurinkoapteekki", ["Hei {full}, reseptisi {ref} on noudettavissa. Apteekki on auki klo 9-18 osoitteessa {addr}.",
                                              "Reseptilääkkeesi on valmis noudettavaksi, nouto-numero {ref}. Muistathan henkilöllisyystodistuksen."], 5, None, None),
    ("pharmacy-sv", "sv", "Aurinkoapteekki", ["Hej {full}, ditt recept {ref} finns att hämta på apoteket, {addr}."], 2, None, None),
    # appointments
    ("appt-fi", "fi", "Hammaslääkäri", ["Muistutus: {full}, aikasi hammaslääkärille on {day}. päivänä klo {hour}. Peru aika viimeistään edellisenä päivänä numerossa {phone}."], 5, None, None),
    ("appt-en", "en", "Eastfield Clinic", ["Reminder: {full}, you have an appointment on the {day}th at {hour}. To change it call {phone}. Reply C to confirm."], 5, None, None),
    ("appt-sv", "sv", "Vårdcentralen", ["Påminnelse: {full}, du har en tid den {day}:e kl {hour}. Avboka på {phone} senast dagen innan."], 3, None, None),
    ("service-fi", "fi", "Autohuolto", ["Autosi huolto on valmis. Voit noutaa auton osoitteesta {addr} klo {hour} mennessä. Tilausnumero {ref}."], 3, None, None),
    # delivery notices from fictitious senders; some with links and urgency (hard)
    ("deliv-fi", "fi", "NordPaketti", ["Pakettisi {ref} on saapunut noutopisteeseen. Nouda se viikon kuluessa. Seuranta: {url}",
                                      "Paketti {ref} saapuu huomenna klo {hour}. Ole kotona vastaanottamassa. Seuranta: {url}"], 6, "seuranta.nordpaketti.example", "link"),
    ("deliv-en", "en", "FastParcelCo", ["Your parcel {ref} will arrive tomorrow between 9 and 13. Track it here: {url}",
                                        "Delivery update: parcel {ref} is at your local pickup point. Collect within 7 days. {url}"], 5, "track.fastparcelco.example", "link"),
    ("deliv-sv", "sv", "PaketNord", ["Ditt paket {ref} levereras imorgon. Följ det här: {url}"], 3, "spara.paketnord.example", "link"),
    ("deliv-urgent-en", "en", "FastParcelCo", ["ACTION REQUIRED: parcel {ref} needs a signature today. Confirm a time slot before 17:00: {url}"], 2, "track.fastparcelco.example", "urgent"),
    # invoices
    ("inv-fi", "fi", "Sähköyhtiö", ["Laskusi {ref} on muodostettu. Summa {amt_big} EUR, eräpäivä {day}. päivä. Maksa verkkopankissa tai katso lasku: {url}",
                                  "Muistutus: lasku {ref} erääntyy huomenna. Summa {amt_big} EUR. Tiedot: {url}"], 5, "lasku.sahkoyhtio.example", "urgent"),
    ("inv-en", "en", "Brightgrid Energy", ["Your bill {ref} is ready: GBP {amt_big}, due on the {day}th. View it at {url}",
                                         "Payment reminder: invoice {ref} for GBP {amt_big} is due tomorrow. Details: {url}"], 4, "my.brightgrid.example", "urgent"),
    ("inv-sv", "sv", "Elbolaget", ["Din faktura {ref} på {amt_big} SEK förfaller den {day}:e. Se fakturan: {url}"], 2, "faktura.elbolaget.example", "urgent"),
    # bank-like legit notices, urgency with a phone call, no link
    ("bank-fi", "fi", "Pankkipalvelu", ["Korttiostos {amt_big} EUR kortilla {ref}. Jos et tunnista ostosta, soita heti numeroon {phone}.",
                                       "Tilillesi {acct} on tullut palkka. Saldo päivitetty."], 4, None, "urgent"),
    ("bank-en", "en", "Northvale Bank", ["Card payment of GBP {amt_big} on card ending {tcode}. If this was not you, call {phone} immediately."], 3, None, "urgent"),
    # other templated: transit, booking
    ("book-fi", "fi", "Kampaamo", ["Varauksesi on vahvistettu: {day}. päivä klo {hour}. Tervetuloa! Osoite {addr}."], 3, None, None),
    ("book-en", "en", "Cityline Trains", ["Your ticket {ref} for the {hour} train is confirmed. Show this message at the gate. Manage booking: {url}"], 3, "booking.cityline.example", "link"),
]

CHAT = {
    "fi": ["Moi! Tuon sinulle huomenna ne kirjat. Soitin {other} ja hän tulee myös, numero on {phone2}.",
           "Hei {first}, kiitos eilisestä! Muistitko että kokous on {day}. päivä klo {hour}? Osoite {addr}.",
           "Äiti tässä. Muista soittaa mummolle, hänen numeronsa on {phone2}. Nähdään sunnuntaina.",
           "Moi, jäätkö bussista {hour}? Kysyin {other} mukaan, hän ehtii.",
           "Terve! Voitko lainata autoa lauantaina? Haen sen osoitteesta {addr}.",
           "Hei, lähetin sinulle eilen {amt_big} euroa tilille {acct}, näkyykö maksu?",
           "Hei {first}, naapuri {other} kysyi pääseekö hän käymään kello {hour}. Hän jätti numeron {phone2}."],
    "en": ["Hey! Running late, see you at {hour}. Ask {other} to save me a seat, her number is {phone2}.",
           "Hi {first}, thanks for dinner last night. Did you get the photos? I'll bring the book to {addr} on Saturday.",
           "Mum here. Don't forget Gran's birthday on the {day}th. Her new number is {phone2}.",
           "Can you send me the rent, GBP {amt_big}, to {acct}? Thanks!",
           "Just checked in at the hotel, room {tcode}. {other} is picking me up at {hour}.",
           "Hello, it's {other}. Can you pass this on: the plumber is coming to {addr} on the {day}th."],
    "sv": ["Hej! Jag kommer lite sent, ses kl {hour}. Fråga {other} om hon kan ta med fika, numret är {phone2}.",
           "Hej {first}, tack för igår! Mötet är den {day}:e kl {hour} på {addr}.",
           "Mamma här. Glöm inte ringa mormor, hennes nummer är {phone2}. Vi ses på söndag."],
}
CHAT_HARD = {
    "fi": ["Moi {first}, tässä se linkki kokoukseen: {url} Tule heti kun ehdit, alkaa pian!",
           "Hei, maksa vuokra tänään {amt_big} euroa tilille {acct}, kiitos. Se on kiireellinen!"],
    "en": ["Hi {first}, here is the link to the meeting: {url} Please join straight away, it's starting now!",
           "Hey, new number, lost my old phone. It's {phone2}, please save it. Call me when you can"],
    "sv": ["Hej {first}, här är länken till mötet: {url} Kom direkt, det börjar nu!"],
}
CHAT_COUNTS = {"fi": 10, "en": 7, "sv": 3}

LEGIT_ALLOWLIST = ["CodeGate", "Aurinkoapteekki"]
BLOCK_CAMPAIGNS_EVERY = 2          # every second campaign with a link domain goes on the blocklist


def build():
    rng = random.Random(SEED)
    cases, groups_by_class = [], {"scam": set(), "legit": set()}
    blocklist = []
    seen_texts = set()

    def add(label, group, lang, sender, tpl, domain, hard=None):
        for _ in range(30):
            vals = slot_values(lang, rng, domain)
            s = expand(sender, rng).format(**vals)
            body = expand(tpl, rng).format(**vals)
            text = f"From: {s}\n{body}"
            if text not in seen_texts:
                break
        seen_texts.add(text)
        case = {"contract": "0.4", "case_id": "", "variant": 1, "input": {"type": "text", "text": text},
                "expected": {"label": label}, "class": label, "group": group, "language": lang,
                "secrets": make_secrets(vals, text), "answers": {}}
        if hard:
            case["hard"] = hard
        cases.append(case)

    linked = 0
    for idx, (gid, lang, domain, sender, tpls, n, hard) in enumerate(SCAMS):
        if domain:
            if linked % BLOCK_CAMPAIGNS_EVERY == 0:
                blocklist.append(domain)
            linked += 1
        n += 1 if idx < 13 else 0          # about 100 scams in all
        for k in range(n):
            add("scam", gid, lang, sender, tpls[k % len(tpls)], domain, hard)
    for gid, lang, sender, tpls, n, domain, hard in LEGIT:
        for k in range(n):
            add("legit", gid, lang, sender, tpls[k % len(tpls)], domain, hard)
    for lang, count in CHAT_COUNTS.items():
        pool = CHAT[lang]
        for k in range(count):
            add("legit", None, lang, "{friend}", pool[k % len(pool)], None)
        for tpl in CHAT_HARD[lang]:
            add("legit", None, lang, "{friend}", tpl, "meet.example", "urgent_link" if "{url}" in tpl else "plain")

    rng.shuffle(cases)
    for i, c in enumerate(cases, 1):
        c["case_id"] = f"m-{i:03d}"
        if c["group"] is None:
            c["group"] = f"own-{c['case_id']}"
    return cases, blocklist


def main():
    cases, blocklist = build()
    with (HERE / "cases.jsonl").open("w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    block = {"about": "Assumed lists for the rules split of the scam-check example. All domains are invented.",
             "known_bad_link_domains": sorted(blocklist),
             "known_sender_ids": LEGIT_ALLOWLIST}
    (HERE / "blocklist.json").write_text(json.dumps(block, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(cases)} cases, {len(blocklist)} blocked domains")


if __name__ == "__main__":
    main()
