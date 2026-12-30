export const EDITIONS = [
  { cc: "at", country: "AT", lang: "de", name: "Europapost Österreich", country_name: "Österreich", language_name: "Deutsch" },
  { cc: "be", country: "BE", lang: "nl", name: "De Europapost België", country_name: "België", language_name: "Nederlands" },
  { cc: "bg", country: "BG", lang: "bg", name: "Европейски куриер", country_name: "България", language_name: "български" },
  { cc: "hr", country: "HR", lang: "hr", name: "Europski kurir", country_name: "Hrvatska", language_name: "hrvatski" },
  { cc: "cy", country: "CY", lang: "el", name: "Ευρωπαϊκός Αγγελιοφόρος Κύπρου", country_name: "Κύπρος", language_name: "Ελληνικά" },
  { cc: "cz", country: "CZ", lang: "cs", name: "Evropský kurýr", country_name: "Česko", language_name: "čeština" },
  { cc: "dk", country: "DK", lang: "da", name: "Europaposten", country_name: "Danmark", language_name: "dansk" },
  { cc: "ee", country: "EE", lang: "et", name: "Euroopa Kuller", country_name: "Eesti", language_name: "eesti" },
  { cc: "fi", country: "FI", lang: "fi", name: "Eurooppaposti", country_name: "Suomi", language_name: "suomi" },
  { cc: "fr", country: "FR", lang: "fr", name: "Le Courrier européen", country_name: "France", language_name: "français" },
  { cc: "de", country: "DE", lang: "de", name: "Die Europapost", country_name: "Deutschland", language_name: "Deutsch" },
  { cc: "gr", country: "GR", lang: "el", name: "Ο Ευρωπαϊκός Αγγελιοφόρος", country_name: "Ελλάδα", language_name: "Ελληνικά" },
  { cc: "hu", country: "HU", lang: "hu", name: "Európai Kurír", country_name: "Magyarország", language_name: "magyar" },
  { cc: "ie", country: "IE", lang: "en", name: "The European Herald", country_name: "Ireland", language_name: "English" },
  { cc: "it", country: "IT", lang: "it", name: "Il Corriere Europeo", country_name: "Italia", language_name: "italiano" },
  { cc: "lv", country: "LV", lang: "lv", name: "Eiropas Kurjers", country_name: "Latvija", language_name: "latviešu" },
  { cc: "lt", country: "LT", lang: "lt", name: "Europos kurjeris", country_name: "Lietuva", language_name: "lietuvių" },
  { cc: "lu", country: "LU", lang: "fr", name: "Le Courrier européen Luxembourg", country_name: "Luxembourg", language_name: "français" },
  { cc: "mt", country: "MT", lang: "mt", name: "Il-Kurrier Ewropew", country_name: "Malta", language_name: "Malti" },
  { cc: "nl", country: "NL", lang: "nl", name: "De Europapost", country_name: "Nederland", language_name: "Nederlands" },
  { cc: "pl", country: "PL", lang: "pl", name: "Gazeta Europejska", country_name: "Polska", language_name: "polski" },
  { cc: "pt", country: "PT", lang: "pt", name: "O Correio Europeu", country_name: "Portugal", language_name: "português" },
  { cc: "ro", country: "RO", lang: "ro", name: "Curierul European", country_name: "România", language_name: "română" },
  { cc: "sk", country: "SK", lang: "sk", name: "Európsky kuriér", country_name: "Slovensko", language_name: "slovenčina" },
  { cc: "si", country: "SI", lang: "sl", name: "Evropski kurir", country_name: "Slovenija", language_name: "slovenščina" },
  { cc: "es", country: "ES", lang: "es", name: "El Heraldo Europeo", country_name: "España", language_name: "español" },
  { cc: "se", country: "SE", lang: "sv", name: "Europakuriren", country_name: "Sverige", language_name: "svenska" },
];

export const EDITION_BY_CC = Object.fromEntries(EDITIONS.map((ed) => [ed.cc, ed]));
export const EDITION_BY_COUNTRY = Object.fromEntries(EDITIONS.map((ed) => [ed.country, ed]));

export function resolveEdition(value) {
  if (!value) return null;
  const raw = String(value).trim();
  const lower = raw.toLowerCase();
  if (EDITION_BY_CC[lower]) return EDITION_BY_CC[lower];
  const upper = raw.toUpperCase();
  if (EDITION_BY_COUNTRY[upper]) return EDITION_BY_COUNTRY[upper];
  if (upper === "EL") return EDITION_BY_CC.gr;
  return EDITIONS.find((ed) => ed.name.toLowerCase() === lower) || null;
}

export function editionList(siteBase = "https://theeuropost.eu") {
  return EDITIONS.map((ed) => ({
    ...ed,
    url: `${siteBase}/${ed.cc}/`,
    canonical: ed.cc === "dk" ? "https://europaposten.dk/" : `${siteBase}/${ed.cc}/`,
    articles: `${siteBase}/${ed.cc}/articles.json`,
    llms: `${siteBase}/${ed.cc}/llms.txt`,
  }));
}
