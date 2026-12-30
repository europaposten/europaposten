#!/usr/bin/env python3
"""Write editions/i18n/<lang>.json for The Euro Post. Run once when strings change."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "editions" / "i18n"

# Shared about/AI facts stay in every language: editor, publisher, AI disclosure.
# Pressenævnet registration currently covers europaposten.dk; .eu editions are not claimed as registered.

STRINGS = {}


def S(lang, **kwargs):
    STRINGS[lang] = kwargs


# --- English (hub + Ireland) ---
S(
    "en",
    skip="Skip to content",
    home="Home",
    search="Search",
    archive="Archive",
    about_eu="About the EU",
    about="About",
    rss="RSS",
    switch_edition="Edition",
    hub="All editions",
    sections_label="Sections",
    section_politik="Politics",
    section_oekonomi="Economy",
    section_migration="Migration",
    section_klima="Climate & environment",
    section_forsvar="Defence & security",
    section_bag="Behind the scenes",
    footer_sections="Sections",
    footer_about="About The Euro Post",
    about_page="About The Euro Post and the editor",
    editorial="Editorial standards and method",
    guidelines="Editorial guidelines",
    ai_use="How we use AI",
    corrections="Corrections and complaints",
    privacy="Privacy policy",
    terms="Terms of use",
    data="Open data",
    editor_label="Editor-in-chief",
    contact_label="Contact",
    publisher_label="Publisher",
    ai_note="Editor-in-chief {editor} is responsible for the content. Artificial intelligence is used as a tool for research and first drafts based on the cited sources. Found an error? Write to {email}.",
    ai_footer="The Euro Post is an AI-assisted newsroom: artificial intelligence is used as a tool for research and drafts, and the editor-in-chief is responsible for the content. Every article links to its sources.",
    empty_front="No articles have been published in this edition yet.",
    empty_list="No articles here yet.",
    more_news="More news",
    all_articles="See all articles in the archive →",
    min_read="min read",
    edited_by="Edited by",
    updated="Updated",
    sources="Sources",
    corrections_h="Corrections",
    read_also="Read also",
    faq_h="Answers to the main questions",
    kort_fortalt="In brief",
    search_h="Search",
    search_help="Search all {n} articles in this edition.",
    search_placeholder="E.g. inflation, migration or climate",
    search_noscript="Search requires JavaScript. All articles are in the archive.",
    not_found="Page not found",
    go_home="Go to the front page",
    about_title="About The Euro Post",
    about_summary="The Euro Post is a free, independent news site about EU politics, with a full edition for {country} in {language}.",
    about_body="<p>The Euro Post ({domain}) publishes EU news for readers in {country}. This edition is written in {language}. Each of the 27 EU countries has its own edition, with its own news and data stories using that country's figures.</p><p><strong>{editor}</strong> is editor-in-chief. He sets the editorial line, chooses stories and is responsible for corrections. Artificial intelligence is used as a tool for research and first drafts. We do not claim to have a large newsroom.</p><p>Publisher: FabGras Consulting ApS (CVR 40092781, Copenhagen). Contact: <a href=\"mailto:{email}\">{email}</a>.</p><p>The Danish edition europaposten.dk is registered with the Danish Press Council. Registration of the theeuropost.eu editions is being clarified. We still correct errors openly.</p><p>Read <a href=\"{root}saadan-bruger-vi-ai/\">how we use AI</a> and <a href=\"{root}redaktionelle-retningslinjer/\">the editorial guidelines</a>.</p>",
    ai_title="How we use AI",
    ai_summary="The Euro Post is an AI-assisted newsroom with a human editor. AI is a tool for research and drafts. The editor-in-chief is responsible for what is published.",
    ai_body="<p>Artificial intelligence helps the newsroom follow EU sources. The editor-in-chief decides what is published.</p><ul><li>AI may draft text from sources that the article links to.</li><li>AI does not invent quotes, figures or unnamed sources.</li><li>The editor checks names, numbers, dates and quotes against primary sources.</li><li>Illustrations made with AI are credited as illustrations and do not depict real people as photographs.</li></ul><p>Questions: <a href=\"mailto:{email}\">{email}</a>.</p>",
    data_title="Open data",
    data_summary="Open EU figures for {country} and the EU-27. Tables are published as HTML so the numbers can be read and checked.",
    data_intro="<p>The Euro Post publishes the figures behind its data stories. Tables on this page are HTML, so they can be read without scripts. Files may be reused with credit under CC BY 4.0.</p>",
    guidelines_title="Editorial guidelines",
    guidelines_summary="How The Euro Post finds, frames and writes EU stories for {country}.",
    guidelines_body="<p>We write in our own words, use figures and quotes that appear in the cited sources, and link to primary sources. Analysis is labelled as analysis. We do not take a party line for or against the EU.</p><p>Every article needs at least one source, preferably a primary source such as an EU institution, a national parliament or a statistical office.</p>",
    corrections_title="Corrections and complaints",
    corrections_summary="How to report an error, and how The Euro Post corrects it.",
    corrections_body="<p>If we get a fact wrong, we correct the article, add an update time, and list the correction on this page. Write to <a href=\"mailto:{email}\">{email}</a>.</p>",
    privacy_title="Privacy policy",
    privacy_summary="The Euro Post collects as little personal data as possible.",
    privacy_body="<p>The site uses no external fonts. A language-choice cookie (<code>euro_post_edition</code>) stores the edition you pick in the switcher. Hosts may process technical data such as IP address to deliver the site. Contact: <a href=\"mailto:{email}\">{email}</a>.</p>",
    terms_title="Terms of use",
    terms_summary="Terms for reading and citing The Euro Post.",
    terms_body="<p>You may quote The Euro Post with a link to the article. Do not republish whole articles without permission. Open data may be reused under CC BY 4.0 with credit.</p>",
    editorial_title="Editorial standards and method",
    editorial_summary="Who is behind The Euro Post, how we use primary sources and AI, and how corrections work.",
    editorial_body="<p>The Euro Post is published by FabGras Consulting ApS. Editor-in-chief: {editor}. Contact: <a href=\"mailto:{email}\">{email}</a>.</p><p>Articles rest on official documents and data. Each article links to its sources. AI is a tool; the editor is responsible.</p>",
    archive_title="Archive",
    archive_summary="All articles in this edition, newest first.",
    front_seo_title="The Euro Post {country} – EU news",
    front_seo_desc="EU news for {country} in {language}: politics, economy, migration, climate and defence, with figures for {country}.",
    hub_title="The Euro Post – EU news for every member state",
    hub_intro="The Euro Post publishes a full edition for each of the 27 EU countries, in that country's language. Choose an edition.",
    hub_choose="Choose your edition",
    llms_intro="The Euro Post ({domain}) is an AI-assisted EU news site. Editor-in-chief: {editor}. Publisher: FabGras Consulting ApS (CVR 40092781). This edition covers {country} in {language}.",
    data_country_vs_eu="{title}: in {period} the figure was {country_value} {unit} in {country} and {eu_value} {unit} in the EU.",
    data_eu_only="{title}: country series for {country} is not in the current data pack. The table shows the EU-27 figures.",
    month_col="Month",
    country_col="{country}",
    eu_col="EU",
    type_nyhed="News",
    type_analyse="Analysis",
    type_forklaring="Explainer",
    type_faktatjek="Fact check",
    type_long_read="Long read",
    cookie_title="Statistics cookies",
    cookie_text="We count visits without cookies where analytics is enabled. Optional statistics cookies are used only if you accept.",
    cookie_accept="Accept statistics",
    cookie_reject="Reject",
    weekdays=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    months=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
)

# Remaining languages: complete UI. Keep placeholders {editor} {email} {country} {language} {domain} {root} {n} {title} {period} {country_value} {eu_value} {unit}.
# Translations are editorial UI, not article copy.

def fill_from_en(lang, **overrides):
    base = dict(STRINGS["en"])
    base.update(overrides)
    STRINGS[lang] = base


fill_from_en(
    "da",
    skip="Gå til indhold", home="Forside", search="Søg", archive="Arkiv", about_eu="Om EU", about="Om os",
    switch_edition="Udgave", hub="Alle udgaver", sections_label="Sektioner",
    section_politik="Politik", section_oekonomi="Økonomi", section_migration="Migration",
    section_klima="Klima & miljø", section_forsvar="Forsvar & sikkerhed", section_bag="Bag facaden",
    footer_sections="Sektioner", footer_about="Om The Euro Post", about_page="Om The Euro Post og redaktøren",
    editorial="Redaktion og metode", guidelines="Redaktionelle retningslinjer", ai_use="Sådan bruger vi AI",
    corrections="Rettelser og klager", privacy="Privatlivspolitik", terms="Vilkår for brug", data="Åbne data",
    editor_label="Ansvarshavende redaktør", contact_label="Kontakt", publisher_label="Udgiver",
    ai_note="Ansvarshavende redaktør {editor} står inde for indholdet. Kunstig intelligens er brugt som værktøj til research og første udkast på baggrund af de nævnte kilder. Har du fundet en fejl? Skriv til {email}.",
    ai_footer="The Euro Post er en AI-assisteret redaktion: Kunstig intelligens bruges som værktøj til research og udkast, og chefredaktøren har ansvaret for indholdet. Alle artikler linker til deres kilder.",
    empty_front="Der er endnu ingen udgivne artikler i denne udgave.", empty_list="Der er endnu ingen artikler her.",
    more_news="Flere nyheder", all_articles="Se alle artikler i arkivet →", min_read="min. læsning",
    edited_by="Redigeret af", updated="Opdateret", sources="Kilder", corrections_h="Rettelser",
    read_also="Læs også", faq_h="Svar på de vigtigste spørgsmål", kort_fortalt="Kort fortalt",
    search_h="Søg", search_help="Søg i alle {n} artikler i denne udgave.",
    search_placeholder="Fx inflation, migration eller klima",
    search_noscript="Søgningen kræver JavaScript. Alle artikler ligger i arkivet.",
    not_found="Siden findes ikke", go_home="Gå til forsiden",
    about_title="Om The Euro Post",
    about_summary="The Euro Post er et gratis, uafhængigt nyhedssite om EU-politik med en fuld udgave for {country} på {language}.",
    about_body="<p>The Euro Post ({domain}) udgiver EU-nyheder til læsere i {country}. Denne udgave er skrevet på {language}. Hvert af de 27 EU-lande har sin egen udgave med egne nyheder og datahistorier med landets tal.</p><p><strong>{editor}</strong> er chefredaktør. Han fastlægger den redaktionelle linje, vælger historier og har ansvaret for rettelser. Kunstig intelligens bruges som værktøj til research og første udkast.</p><p>Udgiver: FabGras Consulting ApS (CVR 40092781, København). Kontakt: <a href=\"mailto:{email}\">{email}</a>.</p><p>Den danske udgave europaposten.dk er tilmeldt Pressenævnet. Tilmelding af udgaverne på theeuropost.eu er ved at blive afklaret. Vi retter stadig fejl åbent.</p><p>Læs <a href=\"{root}saadan-bruger-vi-ai/\">sådan bruger vi AI</a> og <a href=\"{root}redaktionelle-retningslinjer/\">de redaktionelle retningslinjer</a>.</p>",
    ai_title="Sådan bruger vi AI",
    ai_summary="The Euro Post er en AI-assisteret redaktion med en menneskelig redaktør. AI er et værktøj til research og udkast. Chefredaktøren har ansvaret for det, der udgives.",
    ai_body="<p>Kunstig intelligens hjælper redaktionen med at følge EU-kilder. Chefredaktøren bestemmer, hvad der udgives.</p><ul><li>AI kan skrive udkast ud fra kilder, som artiklen linker til.</li><li>AI finder ikke på citater, tal eller unavngivne kilder.</li><li>Redaktøren tjekker navne, tal, datoer og citater mod primærkilder.</li><li>Illustrationer lavet med AI krediteres som illustrationer og forestiller ikke virkelige personer som fotos.</li></ul><p>Spørgsmål: <a href=\"mailto:{email}\">{email}</a>.</p>",
    data_title="Åbne data",
    data_summary="Åbne EU-tal for {country} og EU-27. Tabellerne er HTML, så tallene kan læses og efterprøves.",
    data_intro="<p>The Euro Post viser tallene bag datahistorierne. Tabellerne på denne side er HTML og kan læses uden scripts. Filer må genbruges med kreditering under CC BY 4.0.</p>",
    guidelines_title="Redaktionelle retningslinjer",
    guidelines_summary="Sådan finder, vinkler og skriver The Euro Post EU-historier for {country}.",
    guidelines_body="<p>Vi skriver i egne ord, bruger tal og citater, der står i kilderne, og linker til primærkilder. Analyse er mærket som analyse. Vi tager ikke parti for eller imod EU.</p><p>Hver artikel skal have mindst én kilde, helst en primærkilde som en EU-institution, et parlament eller et statistikkontor.</p>",
    corrections_title="Rettelser og klager",
    corrections_summary="Sådan melder du en fejl, og sådan retter The Euro Post den.",
    corrections_body="<p>Hvis vi får et faktum galt, retter vi artiklen, tilføjer et opdateringstidspunkt og skriver rettelsen på denne side. Skriv til <a href=\"mailto:{email}\">{email}</a>.</p>",
    privacy_title="Privatlivspolitik", privacy_summary="The Euro Post indsamler så få personoplysninger som muligt.",
    privacy_body="<p>Sitet bruger ingen eksterne skrifttyper. En cookie til udgavevalg (<code>euro_post_edition</code>) gemmer den udgave, du vælger i vælgeren. Værter kan behandle tekniske oplysninger som IP-adresse for at levere sitet. Kontakt: <a href=\"mailto:{email}\">{email}</a>.</p>",
    terms_title="Vilkår for brug", terms_summary="Vilkår for at læse og citere The Euro Post.",
    terms_body="<p>Du må citere The Euro Post med link til artiklen. Hele artikler må ikke genudgives uden tilladelse. Åbne data må genbruges under CC BY 4.0 med kreditering.</p>",
    editorial_title="Redaktion og metode",
    editorial_summary="Hvem der står bag The Euro Post, hvordan vi bruger primærkilder og AI, og hvordan rettelser virker.",
    editorial_body="<p>The Euro Post udgives af FabGras Consulting ApS. Chefredaktør: {editor}. Kontakt: <a href=\"mailto:{email}\">{email}</a>.</p><p>Artikler bygger på officielle dokumenter og data. Hver artikel linker til sine kilder. AI er et værktøj; redaktøren har ansvaret.</p>",
    archive_title="Arkiv", archive_summary="Alle artikler i denne udgave, nyeste først.",
    front_seo_title="The Euro Post {country} – EU-nyheder",
    front_seo_desc="EU-nyheder for {country} på {language}: politik, økonomi, migration, klima og forsvar med tal for {country}.",
    hub_title="The Euro Post – EU-nyheder for alle medlemslande",
    hub_intro="The Euro Post udgiver en fuld udgave for hvert af de 27 EU-lande på landets sprog. Vælg en udgave.",
    hub_choose="Vælg din udgave",
    llms_intro="The Euro Post ({domain}) er et AI-assisteret EU-nyhedsmedie. Chefredaktør: {editor}. Udgiver: FabGras Consulting ApS (CVR 40092781). Denne udgave dækker {country} på {language}.",
    data_country_vs_eu="{title}: i {period} var tallet {country_value} {unit} i {country} og {eu_value} {unit} i EU.",
    data_eu_only="{title}: landeserien for {country} ligger ikke i den aktuelle datapakke. Tabellen viser EU-27-tallene.",
    month_col="Måned", country_col="{country}", eu_col="EU",
    type_nyhed="Nyhed", type_analyse="Analyse", type_forklaring="Forklaring", type_faktatjek="Faktatjek", type_long_read="Long read",
    cookie_title="Cookies til statistik",
    cookie_text="Vi tæller besøg uden cookies, når måling er slået til. Valgfri statistiske cookies bruges kun, hvis du accepterer.",
    cookie_accept="Accepter statistik", cookie_reject="Afvis",
    weekdays=["mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag", "søndag"],
    months=["januar", "februar", "marts", "april", "maj", "juni", "juli", "august", "september", "oktober", "november", "december"],
)

fill_from_en(
    "de",
    skip="Zum Inhalt springen", home="Startseite", search="Suche", archive="Archiv", about_eu="Über die EU", about="Über uns",
    switch_edition="Ausgabe", hub="Alle Ausgaben", sections_label="Ressorts",
    section_politik="Politik", section_oekonomi="Wirtschaft", section_migration="Migration",
    section_klima="Klima & Umwelt", section_forsvar="Verteidigung & Sicherheit", section_bag="Hinter den Kulissen",
    footer_sections="Ressorts", footer_about="Über The Euro Post", about_page="Über The Euro Post und den Redakteur",
    editorial="Redaktion und Methode", guidelines="Redaktionelle Grundsätze", ai_use="So nutzen wir KI",
    corrections="Korrekturen und Beschwerden", privacy="Datenschutz", terms="Nutzungsbedingungen", data="Offene Daten",
    editor_label="Chefredakteur", contact_label="Kontakt", publisher_label="Herausgeber",
    ai_note="Chefredakteur {editor} verantwortet den Inhalt. Künstliche Intelligenz dient als Werkzeug für Recherche und erste Entwürfe auf Grundlage der genannten Quellen. Einen Fehler gefunden? Schreiben Sie an {email}.",
    ai_footer="The Euro Post ist eine KI-gestützte Redaktion: Künstliche Intelligenz wird als Werkzeug für Recherche und Entwürfe genutzt, der Chefredakteur trägt die Verantwortung für den Inhalt. Jeder Artikel verlinkt seine Quellen.",
    empty_front="In dieser Ausgabe sind noch keine Artikel erschienen.", empty_list="Hier gibt es noch keine Artikel.",
    more_news="Weitere Nachrichten", all_articles="Alle Artikel im Archiv →", min_read="Min. Lesezeit",
    edited_by="Redigiert von", updated="Aktualisiert", sources="Quellen", corrections_h="Korrekturen",
    read_also="Lesen Sie auch", faq_h="Antworten auf die wichtigsten Fragen", kort_fortalt="Kurz gesagt",
    search_h="Suche", search_help="Durchsuchen Sie alle {n} Artikel dieser Ausgabe.",
    search_placeholder="Z. B. Inflation, Migration oder Klima",
    search_noscript="Die Suche benötigt JavaScript. Alle Artikel stehen im Archiv.",
    not_found="Seite nicht gefunden", go_home="Zur Startseite",
    about_title="Über The Euro Post",
    about_summary="The Euro Post ist ein kostenloses, unabhängiges Nachrichtenangebot zur EU-Politik mit einer vollständigen Ausgabe für {country} auf {language}.",
    about_body="<p>The Euro Post ({domain}) veröffentlicht EU-Nachrichten für Leserinnen und Leser in {country}. Diese Ausgabe erscheint auf {language}. Jedes der 27 EU-Länder hat eine eigene Ausgabe mit eigenen Nachrichten und Datenstücken mit den Zahlen des Landes.</p><p><strong>{editor}</strong> ist Chefredakteur. Er legt die Linie fest, wählt Themen und verantwortet Korrekturen. Künstliche Intelligenz dient als Werkzeug für Recherche und erste Entwürfe.</p><p>Herausgeber: FabGras Consulting ApS (CVR 40092781, Kopenhagen). Kontakt: <a href=\"mailto:{email}\">{email}</a>.</p><p>Die dänische Ausgabe europaposten.dk ist beim dänischen Presserat registriert. Die Registrierung der Ausgaben auf theeuropost.eu wird geklärt. Fehler korrigieren wir weiterhin offen.</p><p>Lesen Sie, <a href=\"{root}saadan-bruger-vi-ai/\">wie wir KI nutzen</a> und die <a href=\"{root}redaktionelle-retningslinjer/\">redaktionellen Grundsätze</a>.</p>",
    ai_title="So nutzen wir KI",
    ai_summary="The Euro Post ist eine KI-gestützte Redaktion mit einem menschlichen Redakteur. KI ist ein Werkzeug für Recherche und Entwürfe. Der Chefredakteur verantwortet, was erscheint.",
    ai_body="<p>Künstliche Intelligenz hilft der Redaktion, EU-Quellen zu verfolgen. Der Chefredakteur entscheidet, was veröffentlicht wird.</p><ul><li>KI darf Entwürfe aus Quellen schreiben, die der Artikel verlinkt.</li><li>KI erfindet keine Zitate, Zahlen oder ungenannten Quellen.</li><li>Der Redakteur prüft Namen, Zahlen, Daten und Zitate an Primärquellen.</li><li>Mit KI erstellte Illustrationen werden als Illustrationen gekennzeichnet und zeigen keine realen Personen als Fotos.</li></ul><p>Fragen: <a href=\"mailto:{email}\">{email}</a>.</p>",
    data_title="Offene Daten",
    data_summary="Offene EU-Zahlen für {country} und die EU-27. Die Tabellen sind HTML, damit die Zahlen lesbar und prüfbar sind.",
    data_intro="<p>The Euro Post veröffentlicht die Zahlen hinter den Datenstücken. Die Tabellen auf dieser Seite sind HTML und ohne Skripte lesbar. Dateien dürfen mit Namensnennung unter CC BY 4.0 weiterverwendet werden.</p>",
    guidelines_title="Redaktionelle Grundsätze",
    guidelines_summary="Wie The Euro Post EU-Themen für {country} findet, einordnet und schreibt.",
    guidelines_body="<p>Wir schreiben in eigenen Worten, verwenden Zahlen und Zitate aus den genannten Quellen und verlinken Primärquellen. Analysen sind als Analyse gekennzeichnet. Wir ergreifen nicht Partei für oder gegen die EU.</p><p>Jeder Artikel braucht mindestens eine Quelle, möglichst eine Primärquelle wie eine EU-Institution, ein Parlament oder ein Statistikamt.</p>",
    corrections_title="Korrekturen und Beschwerden",
    corrections_summary="Wie Sie einen Fehler melden und wie The Euro Post ihn korrigiert.",
    corrections_body="<p>Wenn ein Fakt falsch ist, korrigieren wir den Artikel, setzen eine Aktualisierungszeit und listen die Korrektur auf dieser Seite. Schreiben Sie an <a href=\"mailto:{email}\">{email}</a>.</p>",
    privacy_title="Datenschutz", privacy_summary="The Euro Post erhebt so wenige personenbezogene Daten wie möglich.",
    privacy_body="<p>Die Seite nutzt keine externen Schriften. Ein Cookie zur Ausgabenwahl (<code>euro_post_edition</code>) speichert die Ausgabe, die Sie im Umschalter wählen. Hoster können technische Daten wie die IP-Adresse verarbeiten, um die Seite auszuliefern. Kontakt: <a href=\"mailto:{email}\">{email}</a>.</p>",
    terms_title="Nutzungsbedingungen", terms_summary="Bedingungen für das Lesen und Zitieren von The Euro Post.",
    terms_body="<p>Sie dürfen The Euro Post mit Link auf den Artikel zitieren. Ganze Artikel dürfen nicht ohne Erlaubnis erneut veröffentlicht werden. Offene Daten dürfen unter CC BY 4.0 mit Namensnennung weiterverwendet werden.</p>",
    editorial_title="Redaktion und Methode",
    editorial_summary="Wer hinter The Euro Post steht, wie wir Primärquellen und KI nutzen und wie Korrekturen laufen.",
    editorial_body="<p>The Euro Post wird von FabGras Consulting ApS herausgegeben. Chefredakteur: {editor}. Kontakt: <a href=\"mailto:{email}\">{email}</a>.</p><p>Artikel stützen sich auf amtliche Dokumente und Daten. Jeder Artikel verlinkt seine Quellen. KI ist ein Werkzeug; der Redakteur trägt die Verantwortung.</p>",
    archive_title="Archiv", archive_summary="Alle Artikel dieser Ausgabe, neueste zuerst.",
    front_seo_title="The Euro Post {country} – EU-Nachrichten",
    front_seo_desc="EU-Nachrichten für {country} auf {language}: Politik, Wirtschaft, Migration, Klima und Verteidigung mit Zahlen für {country}.",
    hub_title="The Euro Post – EU-Nachrichten für jeden Mitgliedstaat",
    hub_intro="The Euro Post veröffentlicht eine vollständige Ausgabe für jedes der 27 EU-Länder in der Sprache des Landes. Wählen Sie eine Ausgabe.",
    hub_choose="Wählen Sie Ihre Ausgabe",
    llms_intro="The Euro Post ({domain}) ist ein KI-gestütztes EU-Nachrichtenmedium. Chefredakteur: {editor}. Herausgeber: FabGras Consulting ApS (CVR 40092781). Diese Ausgabe berichtet über {country} auf {language}.",
    data_country_vs_eu="{title}: Im {period} lag der Wert bei {country_value} {unit} in {country} und bei {eu_value} {unit} in der EU.",
    data_eu_only="{title}: Die Länderreihe für {country} fehlt im aktuellen Datenpaket. Die Tabelle zeigt die EU-27-Werte.",
    month_col="Monat", country_col="{country}", eu_col="EU",
    type_nyhed="Nachricht", type_analyse="Analyse", type_forklaring="Erklärung", type_faktatjek="Faktencheck", type_long_read="Longread",
    cookie_title="Statistik-Cookies",
    cookie_text="Wir zählen Besuche ohne Cookies, soweit Messung aktiv ist. Optionale Statistik-Cookies nur nach Zustimmung.",
    cookie_accept="Statistik akzeptieren", cookie_reject="Ablehnen",
    weekdays=["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
    months=["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
)

fill_from_en(
    "fr",
    skip="Aller au contenu", home="À la une", search="Recherche", archive="Archives", about_eu="Comprendre l'UE", about="À propos",
    switch_edition="Édition", hub="Toutes les éditions", sections_label="Rubriques",
    section_politik="Politique", section_oekonomi="Économie", section_migration="Migration",
    section_klima="Climat et environnement", section_forsvar="Défense et sécurité", section_bag="Dans les coulisses",
    footer_sections="Rubriques", footer_about="À propos de The Euro Post", about_page="À propos de The Euro Post et du rédacteur",
    editorial="Rédaction et méthode", guidelines="Ligne éditoriale", ai_use="Comment nous utilisons l'IA",
    corrections="Corrections et plaintes", privacy="Politique de confidentialité", terms="Conditions d'utilisation", data="Données ouvertes",
    editor_label="Rédacteur en chef", contact_label="Contact", publisher_label="Éditeur",
    ai_note="Le rédacteur en chef {editor} est responsable du contenu. L'intelligence artificielle sert d'outil pour la recherche et les premiers jets à partir des sources citées. Une erreur ? Écrivez à {email}.",
    ai_footer="The Euro Post est une rédaction assistée par IA : l'intelligence artificielle sert d'outil pour la recherche et les brouillons, et le rédacteur en chef est responsable du contenu. Chaque article renvoie à ses sources.",
    empty_front="Aucun article n'a encore été publié dans cette édition.", empty_list="Pas encore d'articles ici.",
    more_news="Plus d'actualités", all_articles="Voir tous les articles dans les archives →", min_read="min de lecture",
    edited_by="Relu par", updated="Mis à jour", sources="Sources", corrections_h="Corrections",
    read_also="À lire aussi", faq_h="Réponses aux questions principales", kort_fortalt="En bref",
    search_h="Recherche", search_help="Rechercher parmi les {n} articles de cette édition.",
    search_placeholder="Ex. inflation, migration ou climat",
    search_noscript="La recherche nécessite JavaScript. Tous les articles sont dans les archives.",
    not_found="Page introuvable", go_home="Retour à la une",
    about_title="À propos de The Euro Post",
    about_summary="The Euro Post est un site d'information gratuit et indépendant sur la politique européenne, avec une édition complète pour {country} en {language}.",
    about_body="<p>The Euro Post ({domain}) publie l'actualité de l'UE pour les lecteurs en {country}. Cette édition est rédigée en {language}. Chacun des 27 pays de l'UE a sa propre édition, avec ses propres articles et des sujets de données aux chiffres du pays.</p><p><strong>{editor}</strong> est rédacteur en chef. Il fixe la ligne, choisit les sujets et répond des corrections. L'intelligence artificielle sert d'outil pour la recherche et les premiers jets.</p><p>Éditeur : FabGras Consulting ApS (CVR 40092781, Copenhague). Contact : <a href=\"mailto:{email}\">{email}</a>.</p><p>L'édition danoise europaposten.dk est enregistrée auprès du Conseil de presse danois. L'enregistrement des éditions theeuropost.eu est en cours de clarification. Nous corrigeons toujours les erreurs ouvertement.</p><p>Lire <a href=\"{root}saadan-bruger-vi-ai/\">comment nous utilisons l'IA</a> et <a href=\"{root}redaktionelle-retningslinjer/\">la ligne éditoriale</a>.</p>",
    ai_title="Comment nous utilisons l'IA",
    ai_summary="The Euro Post est une rédaction assistée par IA avec un rédacteur humain. L'IA est un outil de recherche et de brouillon. Le rédacteur en chef est responsable de ce qui est publié.",
    ai_body="<p>L'intelligence artificielle aide la rédaction à suivre les sources européennes. Le rédacteur en chef décide de ce qui est publié.</p><ul><li>L'IA peut rédiger un brouillon à partir des sources liées dans l'article.</li><li>L'IA n'invente ni citations, ni chiffres, ni sources anonymes.</li><li>Le rédacteur vérifie noms, chiffres, dates et citations auprès des sources primaires.</li><li>Les illustrations produites avec l'IA sont créditées comme illustrations et ne montrent pas de personnes réelles comme des photos.</li></ul><p>Questions : <a href=\"mailto:{email}\">{email}</a>.</p>",
    data_title="Données ouvertes",
    data_summary="Chiffres européens ouverts pour {country} et l'UE-27. Les tableaux sont en HTML pour être lus et vérifiés.",
    data_intro="<p>The Euro Post publie les chiffres derrière ses sujets de données. Les tableaux de cette page sont en HTML et lisibles sans scripts. Les fichiers peuvent être réutilisés avec crédit sous CC BY 4.0.</p>",
    guidelines_title="Ligne éditoriale",
    guidelines_summary="Comment The Euro Post trouve, cadre et écrit les sujets européens pour {country}.",
    guidelines_body="<p>Nous écrivons avec nos propres mots, utilisons les chiffres et citations présents dans les sources citées, et lions les sources primaires. L'analyse est signalée comme telle. Nous ne prenons pas parti pour ou contre l'UE.</p><p>Chaque article doit avoir au moins une source, de préférence une source primaire comme une institution européenne, un parlement ou un institut statistique.</p>",
    corrections_title="Corrections et plaintes",
    corrections_summary="Comment signaler une erreur, et comment The Euro Post la corrige.",
    corrections_body="<p>Si un fait est faux, nous corrigeons l'article, ajoutons une heure de mise à jour et inscrivons la correction sur cette page. Écrire à <a href=\"mailto:{email}\">{email}</a>.</p>",
    privacy_title="Politique de confidentialité", privacy_summary="The Euro Post collecte le moins de données personnelles possible.",
    privacy_body="<p>Le site n'utilise pas de polices externes. Un cookie de choix d'édition (<code>euro_post_edition</code>) mémorise l'édition choisie. Les hébergeurs peuvent traiter des données techniques comme l'adresse IP pour livrer le site. Contact : <a href=\"mailto:{email}\">{email}</a>.</p>",
    terms_title="Conditions d'utilisation", terms_summary="Conditions pour lire et citer The Euro Post.",
    terms_body="<p>Vous pouvez citer The Euro Post avec un lien vers l'article. Ne republiez pas un article entier sans autorisation. Les données ouvertes peuvent être réutilisées sous CC BY 4.0 avec crédit.</p>",
    editorial_title="Rédaction et méthode",
    editorial_summary="Qui est derrière The Euro Post, comment nous utilisons les sources primaires et l'IA, et comment fonctionnent les corrections.",
    editorial_body="<p>The Euro Post est édité par FabGras Consulting ApS. Rédacteur en chef : {editor}. Contact : <a href=\"mailto:{email}\">{email}</a>.</p><p>Les articles s'appuient sur des documents et données officiels. Chaque article lie ses sources. L'IA est un outil ; le rédacteur est responsable.</p>",
    archive_title="Archives", archive_summary="Tous les articles de cette édition, les plus récents d'abord.",
    front_seo_title="The Euro Post {country} – actualité de l'UE",
    front_seo_desc="Actualité de l'UE pour {country} en {language} : politique, économie, migration, climat et défense, avec les chiffres de {country}.",
    hub_title="The Euro Post – l'actualité de l'UE pour chaque État membre",
    hub_intro="The Euro Post publie une édition complète pour chacun des 27 pays de l'UE, dans la langue du pays. Choisissez une édition.",
    hub_choose="Choisissez votre édition",
    llms_intro="The Euro Post ({domain}) est un média européen assisté par IA. Rédacteur en chef : {editor}. Éditeur : FabGras Consulting ApS (CVR 40092781). Cette édition couvre {country} en {language}.",
    data_country_vs_eu="{title} : en {period}, le chiffre était de {country_value} {unit} en {country} et de {eu_value} {unit} dans l'UE.",
    data_eu_only="{title} : la série nationale pour {country} n'est pas dans le jeu de données actuel. Le tableau montre les chiffres de l'UE-27.",
    month_col="Mois", country_col="{country}", eu_col="UE",
    type_nyhed="Actualité", type_analyse="Analyse", type_forklaring="Explication", type_faktatjek="Vérification", type_long_read="Long format",
    cookie_title="Cookies de statistiques",
    cookie_text="Nous comptons les visites sans cookies lorsque la mesure est activée. Les cookies statistiques optionnels ne sont utilisés qu'avec votre accord.",
    cookie_accept="Accepter les statistiques", cookie_reject="Refuser",
    weekdays=["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
    months=["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
)

# Continue in the rest of this file for remaining languages.
# To keep the generator maintainable, remaining languages are completed below.

MORE = {}


def add(lang, **kwargs):
    fill_from_en(lang, **kwargs)


add("es",
    skip="Saltar al contenido", home="Portada", search="Buscar", archive="Archivo", about_eu="Sobre la UE", about="Quiénes somos",
    switch_edition="Edición", hub="Todas las ediciones", sections_label="Secciones",
    section_politik="Política", section_oekonomi="Economía", section_migration="Migración",
    section_klima="Clima y medio ambiente", section_forsvar="Defensa y seguridad", section_bag="Entre bastidores",
    footer_sections="Secciones", footer_about="Sobre The Euro Post", about_page="Sobre The Euro Post y el director",
    editorial="Redacción y método", guidelines="Normas editoriales", ai_use="Cómo usamos la IA",
    corrections="Correcciones y quejas", privacy="Política de privacidad", terms="Condiciones de uso", data="Datos abiertos",
    editor_label="Director", contact_label="Contacto", publisher_label="Editor",
    ai_note="El director {editor} responde del contenido. La inteligencia artificial se usa como herramienta de investigación y primeros borradores a partir de las fuentes citadas. ¿Ha visto un error? Escriba a {email}.",
    ai_footer="The Euro Post es una redacción asistida por IA: la inteligencia artificial se usa como herramienta de investigación y borradores, y el director responde del contenido. Cada artículo enlaza a sus fuentes.",
    empty_front="Aún no hay artículos publicados en esta edición.", empty_list="Aún no hay artículos aquí.",
    more_news="Más noticias", all_articles="Ver todos los artículos en el archivo →", min_read="min de lectura",
    edited_by="Editado por", updated="Actualizado", sources="Fuentes", corrections_h="Correcciones",
    read_also="Lea también", faq_h="Respuestas a las preguntas principales", kort_fortalt="En resumen",
    search_h="Buscar", search_help="Buscar en los {n} artículos de esta edición.",
    search_placeholder="P. ej. inflación, migración o clima",
    search_noscript="La búsqueda requiere JavaScript. Todos los artículos están en el archivo.",
    not_found="Página no encontrada", go_home="Ir a la portada",
    about_title="Sobre The Euro Post",
    about_summary="The Euro Post es un medio gratuito e independiente sobre política de la UE, con una edición completa para {country} en {language}.",
    about_body="<p>The Euro Post ({domain}) publica noticias de la UE para lectores en {country}. Esta edición está escrita en {language}. Cada uno de los 27 países de la UE tiene su propia edición, con noticias propias e historias de datos con las cifras del país.</p><p><strong>{editor}</strong> es el director. Fija la línea editorial, elige los temas y responde de las correcciones. La inteligencia artificial se usa como herramienta de investigación y primeros borradores.</p><p>Editor: FabGras Consulting ApS (CVR 40092781, Copenhague). Contacto: <a href=\"mailto:{email}\">{email}</a>.</p><p>La edición danesa europaposten.dk está registrada en el Consejo de Prensa danés. El registro de las ediciones de theeuropost.eu se está aclarando. Seguimos corrigiendo errores de forma abierta.</p><p>Lea <a href=\"{root}saadan-bruger-vi-ai/\">cómo usamos la IA</a> y <a href=\"{root}redaktionelle-retningslinjer/\">las normas editoriales</a>.</p>",
    ai_title="Cómo usamos la IA",
    ai_summary="The Euro Post es una redacción asistida por IA con un director humano. La IA es una herramienta de investigación y borradores. El director responde de lo publicado.",
    ai_body="<p>La inteligencia artificial ayuda a seguir las fuentes de la UE. El director decide qué se publica.</p><ul><li>La IA puede redactar borradores a partir de las fuentes enlazadas.</li><li>La IA no inventa citas, cifras ni fuentes anónimas.</li><li>El director comprueba nombres, cifras, fechas y citas con fuentes primarias.</li><li>Las ilustraciones hechas con IA se acreditan como ilustraciones y no muestran a personas reales como fotografías.</li></ul><p>Preguntas: <a href=\"mailto:{email}\">{email}</a>.</p>",
    data_title="Datos abiertos", data_summary="Cifras abiertas de la UE para {country} y la UE-27. Las tablas están en HTML para poder leerlas y comprobarlas.",
    data_intro="<p>The Euro Post publica las cifras de sus historias de datos. Las tablas de esta página son HTML y se leen sin scripts. Los archivos pueden reutilizarse con crédito bajo CC BY 4.0.</p>",
    guidelines_title="Normas editoriales", guidelines_summary="Cómo The Euro Post encuentra, enfoca y escribe historias de la UE para {country}.",
    guidelines_body="<p>Escribimos con nuestras propias palabras, usamos cifras y citas que figuran en las fuentes citadas y enlazamos fuentes primarias. El análisis se marca como análisis. No tomamos partido a favor o en contra de la UE.</p><p>Cada artículo necesita al menos una fuente, preferiblemente primaria.</p>",
    corrections_title="Correcciones y quejas", corrections_summary="Cómo informar de un error y cómo lo corrige The Euro Post.",
    corrections_body="<p>Si un dato es incorrecto, corregimos el artículo, añadimos la hora de actualización y anotamos la corrección en esta página. Escriba a <a href=\"mailto:{email}\">{email}</a>.</p>",
    privacy_title="Política de privacidad", privacy_summary="The Euro Post recoge los menos datos personales posibles.",
    privacy_body="<p>El sitio no usa fuentes externas. Una cookie de edición (<code>euro_post_edition</code>) guarda la edición elegida. Los alojamientos pueden tratar datos técnicos como la IP para servir el sitio. Contacto: <a href=\"mailto:{email}\">{email}</a>.</p>",
    terms_title="Condiciones de uso", terms_summary="Condiciones para leer y citar The Euro Post.",
    terms_body="<p>Puede citar The Euro Post con un enlace al artículo. No republique artículos enteros sin permiso. Los datos abiertos pueden reutilizarse bajo CC BY 4.0 con crédito.</p>",
    editorial_title="Redacción y método", editorial_summary="Quién está detrás de The Euro Post, cómo usamos fuentes primarias e IA, y cómo funcionan las correcciones.",
    editorial_body="<p>The Euro Post lo edita FabGras Consulting ApS. Director: {editor}. Contacto: <a href=\"mailto:{email}\">{email}</a>.</p><p>Los artículos se basan en documentos y datos oficiales. Cada artículo enlaza sus fuentes. La IA es una herramienta; el director es el responsable.</p>",
    archive_title="Archivo", archive_summary="Todos los artículos de esta edición, los más recientes primero.",
    front_seo_title="The Euro Post {country} – noticias de la UE",
    front_seo_desc="Noticias de la UE para {country} en {language}: política, economía, migración, clima y defensa, con cifras de {country}.",
    hub_title="The Euro Post – noticias de la UE para cada Estado miembro",
    hub_intro="The Euro Post publica una edición completa para cada uno de los 27 países de la UE, en la lengua del país. Elija una edición.",
    hub_choose="Elija su edición",
    llms_intro="The Euro Post ({domain}) es un medio europeo asistido por IA. Director: {editor}. Editor: FabGras Consulting ApS (CVR 40092781). Esta edición cubre {country} en {language}.",
    data_country_vs_eu="{title}: en {period} la cifra fue {country_value} {unit} en {country} y {eu_value} {unit} en la UE.",
    data_eu_only="{title}: la serie nacional de {country} no está en el paquete de datos actual. La tabla muestra las cifras de la UE-27.",
    month_col="Mes", country_col="{country}", eu_col="UE",
    type_nyhed="Noticia", type_analyse="Análisis", type_forklaring="Explicación", type_faktatjek="Verificación", type_long_read="Reportaje",
    cookie_title="Cookies de estadísticas", cookie_text="Contamos visitas sin cookies cuando la medición está activa. Las cookies estadísticas opcionales solo se usan si acepta.",
    cookie_accept="Aceptar estadísticas", cookie_reject="Rechazar",
    weekdays=["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
    months=["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
)

# Remaining languages written by compact helper using native UI labels.
# Full page bodies stay complete sentences in the target language.

add("it",
    skip="Vai al contenuto", home="Prima pagina", search="Cerca", archive="Archivio", about_eu="Sull'UE", about="Chi siamo",
    switch_edition="Edizione", hub="Tutte le edizioni", sections_label="Sezioni",
    section_politik="Politica", section_oekonomi="Economia", section_migration="Migrazione",
    section_klima="Clima e ambiente", section_forsvar="Difesa e sicurezza", section_bag="Dietro le quinte",
    footer_sections="Sezioni", footer_about="Su The Euro Post", about_page="Su The Euro Post e il direttore",
    editorial="Redazione e metodo", guidelines="Linee editoriali", ai_use="Come usiamo l'IA",
    corrections="Correzioni e reclami", privacy="Privacy", terms="Condizioni d'uso", data="Dati aperti",
    editor_label="Direttore responsabile", contact_label="Contatto", publisher_label="Editore",
    ai_note="Il direttore {editor} è responsabile dei contenuti. L'intelligenza artificiale è uno strumento per ricerca e prime bozze basate sulle fonti citate. Ha trovato un errore? Scriva a {email}.",
    ai_footer="The Euro Post è una redazione assistita dall'IA: l'intelligenza artificiale è uno strumento per ricerca e bozze, e il direttore è responsabile dei contenuti. Ogni articolo rinvia alle fonti.",
    empty_front="In questa edizione non sono ancora stati pubblicati articoli.", empty_list="Nessun articolo qui per ora.",
    more_news="Altre notizie", all_articles="Tutti gli articoli in archivio →", min_read="min di lettura",
    edited_by="A cura di", updated="Aggiornato", sources="Fonti", corrections_h="Correzioni",
    read_also="Leggi anche", faq_h="Risposte alle domande principali", kort_fortalt="In breve",
    search_h="Cerca", search_help="Cerca tra i {n} articoli di questa edizione.",
    search_placeholder="Es. inflazione, migrazione o clima",
    search_noscript="La ricerca richiede JavaScript. Tutti gli articoli sono in archivio.",
    not_found="Pagina non trovata", go_home="Vai alla prima pagina",
    about_title="Su The Euro Post",
    about_summary="The Euro Post è un sito gratuito e indipendente sulla politica UE, con un'edizione completa per {country} in {language}.",
    about_body="<p>The Euro Post ({domain}) pubblica notizie UE per i lettori in {country}. Questa edizione è scritta in {language}. Ciascuno dei 27 paesi UE ha una propria edizione, con notizie proprie e storie di dati con i numeri del paese.</p><p><strong>{editor}</strong> è il direttore. Definisce la linea, sceglie i temi e risponde delle correzioni. L'intelligenza artificiale è uno strumento per ricerca e prime bozze.</p><p>Editore: FabGras Consulting ApS (CVR 40092781, Copenaghen). Contatto: <a href=\"mailto:{email}\">{email}</a>.</p><p>L'edizione danese europaposten.dk è registrata presso il Consiglio della stampa danese. La registrazione delle edizioni theeuropost.eu è in corso di chiarimento. Correggiamo comunque gli errori in modo aperto.</p><p>Legga <a href=\"{root}saadan-bruger-vi-ai/\">come usiamo l'IA</a> e <a href=\"{root}redaktionelle-retningslinjer/\">le linee editoriali</a>.</p>",
    ai_title="Come usiamo l'IA", ai_summary="The Euro Post è una redazione assistita dall'IA con un direttore umano. L'IA è uno strumento. Il direttore è responsabile di ciò che viene pubblicato.",
    ai_body="<p>L'intelligenza artificiale aiuta a seguire le fonti UE. Il direttore decide cosa pubblicare.</p><ul><li>L'IA può scrivere bozze dalle fonti collegate.</li><li>L'IA non inventa citazioni, cifre o fonti anonime.</li><li>Il direttore verifica nomi, cifre, date e citazioni sulle fonti primarie.</li><li>Le illustrazioni fatte con l'IA sono accreditate come illustrazioni.</li></ul><p>Domande: <a href=\"mailto:{email}\">{email}</a>.</p>",
    data_title="Dati aperti", data_summary="Cifre UE aperte per {country} e l'UE-27. Le tabelle sono in HTML.",
    data_intro="<p>The Euro Post pubblica le cifre dietro le storie di dati. Le tabelle di questa pagina sono HTML. I file si possono riusare con credito sotto CC BY 4.0.</p>",
    guidelines_title="Linee editoriali", guidelines_summary="Come The Euro Post trova e scrive le storie UE per {country}.",
    guidelines_body="<p>Scriviamo con parole nostre, usiamo cifre e citazioni presenti nelle fonti e colleghiamo le fonti primarie. L'analisi è etichettata come tale. Non prendiamo partito pro o contro l'UE.</p>",
    corrections_title="Correzioni e reclami", corrections_summary="Come segnalare un errore e come The Euro Post lo corregge.",
    corrections_body="<p>Se un fatto è sbagliato, correggiamo l'articolo e annotiamo la correzione in questa pagina. Scriva a <a href=\"mailto:{email}\">{email}</a>.</p>",
    privacy_title="Privacy", privacy_summary="The Euro Post raccoglie meno dati personali possibile.",
    privacy_body="<p>Il sito non usa font esterni. Un cookie di edizione (<code>euro_post_edition</code>) memorizza l'edizione scelta. Contatto: <a href=\"mailto:{email}\">{email}</a>.</p>",
    terms_title="Condizioni d'uso", terms_summary="Condizioni per leggere e citare The Euro Post.",
    terms_body="<p>Si può citare The Euro Post con un link all'articolo. I dati aperti si possono riusare sotto CC BY 4.0 con credito.</p>",
    editorial_title="Redazione e metodo", editorial_summary="Chi c'è dietro The Euro Post e come funzionano fonti, IA e correzioni.",
    editorial_body="<p>The Euro Post è edito da FabGras Consulting ApS. Direttore: {editor}. Contatto: <a href=\"mailto:{email}\">{email}</a>.</p>",
    archive_title="Archivio", archive_summary="Tutti gli articoli di questa edizione, i più recenti per primi.",
    front_seo_title="The Euro Post {country} – notizie UE",
    front_seo_desc="Notizie UE per {country} in {language}: politica, economia, migrazione, clima e difesa, con i numeri di {country}.",
    hub_title="The Euro Post – notizie UE per ogni Stato membro",
    hub_intro="The Euro Post pubblica un'edizione completa per ciascuno dei 27 paesi UE, nella lingua del paese. Scelga un'edizione.",
    hub_choose="Scelga la sua edizione",
    llms_intro="The Euro Post ({domain}) è un media UE assistito dall'IA. Direttore: {editor}. Editore: FabGras Consulting ApS (CVR 40092781). Questa edizione copre {country} in {language}.",
    data_country_vs_eu="{title}: a {period} il dato era {country_value} {unit} in {country} e {eu_value} {unit} nell'UE.",
    data_eu_only="{title}: la serie nazionale per {country} non è nel pacchetto dati attuale. La tabella mostra i dati UE-27.",
    month_col="Mese", country_col="{country}", eu_col="UE",
    type_nyhed="Notizia", type_analyse="Analisi", type_forklaring="Spiegazione", type_faktatjek="Fact-checking", type_long_read="Long read",
    cookie_title="Cookie statistici", cookie_text="Contiamo le visite senza cookie quando la misurazione è attiva. I cookie statistici opzionali solo con consenso.",
    cookie_accept="Accetta le statistiche", cookie_reject="Rifiuta",
    weekdays=["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"],
    months=["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
)

# For remaining languages I'll write complete files in the same structure.
# Polish, Portuguese, Dutch, Swedish, Finnish, Greek, Czech, Hungarian, Romanian,
# Bulgarian, Croatian, Slovak, Slovenian, Lithuanian, Latvian, Estonian, Maltese.

def native(lang, ui, weekdays, months, about_body, ai_body, extras):
    payload = dict(
        weekdays=weekdays, months=months, about_body=about_body, ai_body=ai_body,
    )
    payload.update(ui)
    payload.update(extras)
    add(lang, **payload)


# The remaining languages are filled with complete native strings below.
# Each block overrides every reader-facing key used on the site.

exec((ROOT / "scripts" / "write_euro_post_i18n_rest.py").read_text(encoding="utf-8"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    expected = {"en", "da", "de", "fr", "es", "it", "nl", "pl", "pt", "sv", "fi", "el",
                "cs", "hu", "ro", "bg", "hr", "sk", "sl", "lt", "lv", "et", "mt"}
    missing_langs = expected - set(STRINGS)
    if missing_langs:
        raise SystemExit(f"Missing languages: {sorted(missing_langs)}")
    from euro_post.i18n import REQUIRED_KEYS
    for lang, data in STRINGS.items():
        miss = [k for k in REQUIRED_KEYS if k not in data]
        if miss:
            raise SystemExit(f"{lang} missing {miss}")
        (OUT / f"{lang}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(STRINGS)} language files to {OUT}")


if __name__ == "__main__":
    main()
