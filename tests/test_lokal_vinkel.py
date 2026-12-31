"""Lokal vinkel i The Euro Post-udgaverne.

Silas 31.12.2026: den irske artikel om AI-forordningens artikel 50
"handler alt for meget om Danmark". I hver udgave er eget land
hovedvinklen; et andet land er kun eksempel, aldrig hovedhistorien.
Han er mere interesseret i, at det ikke sker fremover, end i selve
rettelsen, så reglen håndhæves automatisk her i CI (tjek).

Tærskel (gælder delte historier, dvs. artikler med `story:` i front
matter, i ikke-danske udgaver, dateret fra og med 2027-01-01.
Reglen blev fastsat 31.12.2026; artikler publiceret før den dag
(fx elpris-historien 31.12.) er ikke omfattet, men AI-vejledning-
historien fra samme dag blev omskrevet, så den også overholder den):

1. Overskriften (title) må ikke nævne et fremmed EU-land (landenavn
   eller adjektiv, på de sprog udgaverne skrives på). Eget land må
   gerne nævnes.
2. I brødteksten må intet enkelt fremmed land nævnes flere gange end
   eget land. Et fremmed land som eksempel (fx Danmarks 58-siders
   vejledning) er tilladt, men det må ikke fylde mere end eget land.
3. Eget land skal nævnes mindst én gang i brødteksten, og
   overskriften skal nævne eget land eller landets tilsyn
   (TILSYN_STAMMER nedenfor, fra Kommissionens liste over nationale
   kontaktpunkter under AI-forordningen, læst 31.12.2026; Østrig,
   Belgien og Kroatien har ingen indgang på listen, så der skal
   overskriften nævne landet selv). Freebuffs gennemgang af PR #544
   (issue #545): uden denne regel bestod et kort uden ét ord om eget
   land.
4. Datoen tages fra `date` i front matter, ellers fra filnavnets
   dato-præfiks (78 delte historier fra december 2026 har kun
   filnavnsdato). Mangler begge, fejler testen i stedet for at lade
   artiklen bestå dato-filteret i stilhed (issue #545).

Optællingen bruger ordstammer (landenavn + adjektiv på udgivelses-
sprogene), så bøjningsformer tæller med. Kun brødteksten tæller i
regel 2, ikke front matter, kildeliste eller billedtekst.
"""

import re
import unittest
from pathlib import Path

# Reglen gælder artikler dateret fra og med denne dag.
REGEL_FRA = "2027-01-01"

# Ordstammer pr. land: landenavn og adjektiv på de sprog, udgaverne
# skrives på. Match er præfiks ved ordgrænse, små bogstaver.
LAND_STAMMER = {
    "be": ["belg", "belgië", "belgique"],
    "bg": ["българи", "bulgar", "bulgari"],
    "cz": ["česk", "česko", "cesk", "czech", "tjekk", "tschech", "tchéqu", "chequ", "cechi"],
    "dk": [
        "danmark", "denmark", "dänemark", "danemark", "denemarken",
        "dania", "dánsko", "danska", "danij", "dānij", "taani",
        "tanska", "dinamarca", "danimarca", "δανί", "δανικ", "дани",
        "danemarca", "daniż", "dansk", "danish", "dänisch", "danois",
        "deens", "deense", "duńsk", "dánsk", "danés", "danesa",
        "danese", "датск", "danez", "danes", "dán ", "dánok", "danų",
        "dāņu", "dánsk", "dánske", "dánsky", "danskih", "danskega",
    ],
    "de": [
        "deutschland", "germany", "tyskland", "allemagne", "alemania",
        "alemanha", "germania", "niemcy", "niemieck", "německ",
        "nemeck", "német", "vokiet", "vācij", "saksamaa", "saksa",
        "njemačk", "nemčij", "γερμαν", "германи", "deutsch", "german",
        "allemand", "alemán", "alemã", "tysk",
    ],
    "ee": ["eesti", "estonia", "estland", "eston", "estón", "estoni", "эстони", "εσθον"],
    "ie": ["ireland", "irland", "irlande", "irlanda", "iiri", "irlan", "ιρλανδ", "ирланди", "irish", "irsk"],
    "gr": ["grækenland", "greece", "griechenland", "grèce", "grecia", "grécia", "ελλην", "ελλάδα", "гърци", "greek", "græsk", "griechisch"],
    "es": ["españa", "spain", "spanien", "espagne", "espanha", "spagna", "hiszpani", "španěl", "španiel", "spanyol", "ispanij", "spānij", "hispaania", "espanja", "španjol", "španij", "ισπαν", "испани", "español", "spanish", "spanisch", "espagnol", "spansk"],
    "fr": ["france", "frankreich", "francia", "frança", "francja", "francie", "francúz", "franciaország", "prancūzij", "francij", "prantsusmaa", "ranska", "francusk", "γαλλ", "франци", "french", "französisch", "fransk"],
    "hr": ["hrvatsk", "croatia", "kroatien", "croatie", "croacia", "croácia", "croazia", "chorwacj", "chorvatsk", "horvát", "kroatij", "horvaatia", "kroatia", "κροατ", "хървати", "croatian"],
    "it": ["italia", "italy", "italien", "italie", "włoch", "włos", "itálie", "taliansk", "olasz", "italij", "itaalia", "ιταλ", "итали", "italian", "italiensk"],
    "cy": ["kypros", "cyprus", "zypern", "chypre", "chipre", "cipro", "cypr", "κύπρ", "кипър", "cypriot", "kyprisk"],
    "lv": ["latvij", "latvia", "lettland", "lettonie", "letonia", "letónia", "łotw", "lotyšsk", "lettország", "latvij", "läti", "λετον", "латви", "latvian", "lettisk"],
    "lt": ["lietuv", "lithuania", "litauen", "lituanie", "lituania", "lituânia", "litwa", "litewsk", "litva", "litván", "leedu", "liettua", "λιθουαν", "литва", "lithuanian"],
    "lu": ["luxembourg", "luxemburg", "luxemburgo", "lussemburgo", "luksemburg", "luxembursk", "λουξεμβούργ", "люксембург"],
    "hu": ["magyar", "hungary", "ungarn", "hongrie", "hungría", "hungria", "ungheria", "węgr", "węgier", "maďarsk", "vengrij", "ungārij", "ungari", "unkari", "ουγγαρ", "унгари", "hungarian", "ungarsk"],
    "mt": ["malta", "malte", "maltese", "maltesisk"],
    "nl": ["nederland", "netherlands", "niederlande", "pays-bas", "países bajos", "paesi bassi", "holandi", "holandsk", "holland", "ollandi", "alankomaat", "ολλανδ", "нидерланд", "dutch", "nederlandsk"],
    "at": ["österreich", "austria", "autriche", "áustria", "austria", "austrija", "rakousk", "rakúsk", "ausztria", "austrij", "austria", "itävalta", "αυστρ", "австри", "austrian", "østrig"],
    "pl": ["polsk", "poland", "polen", "pologne", "polonia", "polónia", "polska", "polsko", "poľsk", "lengyel", "lenkij", "polij", "poola", "puola", "πολων", "полша", "polish"],
    "pt": ["portugal", "portogallo", "portugalsk", "πορτογαλ", "португали", "portuguese", "português"],
    "ro": ["român", "romania", "rumänien", "roumanie", "rumania", "roménia", "rumunia", "rumunsk", "románia", "rumunij", "rumeenia", "romania", "ρουμαν", "румъни", "romanian", "rumænsk"],
    "si": ["slovenij", "slovenia", "slowenien", "slovénie", "eslovenia", "eslovénia", "słoweni", "slovinsk", "szlovénia", "slovēnij", "sloveenia", "σλοβεν", "словени", "slovenian", "slovenska", "slovenski", "slovensko podjet"],
    "sk": ["slovenské", "slovenský", "slovenská", "slovenskú", "slovakia", "slowakei", "slovaquie", "eslovaquia", "eslováquia", "słowacj", "szlovákia", "slovākij", "slovakkia", "σλοβακ", "словаки", "slovak"],
    "fi": ["suom", "finland", "finnland", "finlande", "finlandia", "finlândia", "finlandi", "finsko", "fínsko", "finnország", "suomij", "somij", "φινλανδ", "финланди", "finnish", "finsk"],
    "se": ["sverige", "sweden", "schweden", "suède", "suecia", "suécia", "svezia", "szwecj", "švédsk", "svédország", "švedij", "zviedrij", "rootsi", "ruotsi", "σουηδ", "швеци", "swedish", "svensk"],
}

# Landets tilsyn/kontaktpunkt: navn og forkortelse som ordstammer,
# fra Kommissionens liste over nationale kontaktpunkter under
# AI-forordningen (læst 31.12.2026). Tom liste = ingen indgang på
# Kommissionens liste (at, be, hr).
TILSYN_STAMMER = {
    "at": [],
    "be": [],
    "bg": ["комисия за регулиране на съобщенията", "крс"],
    "cy": ["επίτροπος επικοινωνιών", "επιτρόπου επικοινωνιών"],
    "cz": ["český telekomunikační úřad", "čtú"],
    "de": ["bundesnetzagentur"],
    "ee": ["tarbijakaitse ja tehnilise järelevalve amet", "ttja"],
    "ie": ["ai office of ireland", "oifig is"],
    "gr": ["αρχή προστασίας δεδομένων"],
    "es": ["agencia española de supervisión de inteligencia artificial", "aesia"],
    "fr": ["dgccrf", "direction générale de la concurrence"],
    "hr": [],
    "it": ["agenzia per la cybersicurezza nazionale", "acn"],
    "lt": ["ryšių reguliavimo tarnyba", "rrt"],
    "lu": ["commission nationale pour la protection des données", "cnpd"],
    "lv": ["patērētāju tiesību aizsardzības centrs", "ptac"],
    "mt": ["awtorità maltija għall-innovazzjoni diġitali", "mdia"],
    "nl": ["rijksinspectie digitale infrastructuur", "rdi"],
    "pl": ["komisja rozwoju i bezpieczeństwa sztucznej inteligencji", "kribsi"],
    "pt": ["anacom"],
    "ro": ["ancom"],
    "si": ["agencija za komunikacijska omrežja", "akos"],
    "sk": ["ministerstvo investícií", "mirri"],
    "fi": ["traficom"],
    "se": ["post- och telestyrelsen", "pts"],
    "hu": ["tudományos és technológiai minisztérium"],
}


def _tael(tekst, stammer):
    # Unikke match-positioner, så overlappende stammer (irland/irlanda)
    # ikke tæller samme omtale flere gange. Tabellinjer udelades:
    # en rangeringstabel med alle 27 lande er data, ikke vinkel.
    tekst = "\n".join(
        linje for linje in tekst.lower().splitlines()
        if not linje.lstrip().startswith("|")
    )
    positioner = set()
    for stamme in stammer:
        for m in re.finditer(r"(?<!\w)" + re.escape(stamme), tekst):
            positioner.add(m.start())
    return len(positioner)


def _front_matter_og_tekst(path):
    raw = path.read_text(encoding="utf-8")
    dele = raw.split("---", 2)
    if len(dele) < 3:
        return {}, raw
    fm = {}
    for linje in dele[1].splitlines():
        m = re.match(r"^(\w+):\s*(.*)$", linje)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"')
    return fm, dele[2]


class LokalVinkelTests(unittest.TestCase):
    def test_egen_land_er_hovedvinklen(self):
        fejl = []
        for path in sorted(Path("content/euro-post").glob("*/artikler/*.md")):
            cc = path.parts[2]
            if cc == "dk" or cc not in LAND_STAMMER:
                continue
            fm, tekst = _front_matter_og_tekst(path)
            if "story" not in fm:  # kun delte historier
                continue
            dato = fm.get("date", "")
            if not dato:
                m = re.match(r"(\d{4}-\d{2}-\d{2})-", path.name)
                dato = m.group(1) if m else ""
            if not dato:
                fejl.append(
                    f"{path}: delt historie uden date i front matter "
                    "og uden dato i filnavnet"
                )
                continue
            if dato < REGEL_FRA:
                continue
            if fm.get("draft", "").lower() in ("ja", "yes", "true"):
                continue
            titel = fm.get("title", "")
            eget_titel = _tael(titel, LAND_STAMMER[cc])
            tilsyn_titel = _tael(titel, TILSYN_STAMMER.get(cc, []))
            if eget_titel == 0 and tilsyn_titel == 0:
                fejl.append(
                    f"{path}: overskriften nævner hverken eget land ({cc}) "
                    f"eller landets tilsyn: {titel}"
                )
            for fremmed, stammer in LAND_STAMMER.items():
                if fremmed == cc:
                    continue
                if _tael(titel, stammer) > 0:
                    fejl.append(
                        f"{path}: overskriften nævner fremmed land ({fremmed}): {titel}"
                    )
            eget = _tael(tekst, LAND_STAMMER[cc])
            if eget == 0:
                fejl.append(
                    f"{path}: eget land ({cc}) nævnes ikke i brødteksten"
                )
            for fremmed, stammer in LAND_STAMMER.items():
                if fremmed == cc:
                    continue
                antal = _tael(tekst, stammer)
                if antal > eget:
                    fejl.append(
                        f"{path}: {fremmed} nævnes {antal} gange i teksten, "
                        f"eget land ({cc}) kun {eget} gange"
                    )
        self.assertEqual([], fejl, "\n".join(fejl))


if __name__ == "__main__":
    unittest.main()
