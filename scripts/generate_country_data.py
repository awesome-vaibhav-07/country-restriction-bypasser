#!/usr/bin/env python3
"""
Generates complete ISO 3166-1 (all 249 officially assigned entries) data for:
  1. patches/src/main/kotlin/app/morphe/patches/all/misc/country/CountryData.kt
  2. companion-ui/countries.json
  3. patches-list.json (seed metadata matching PatchListGenerator output)

Popular countries are ordered first in Morphe patch option dropdown values while
still keeping the full alphabetically sorted dataset in CountryData.
"""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent

POPULAR_CODES = ["US", "IN", "VN", "SG", "CN", "JP", "BD"]

# Tuple format:
# (alpha2, alpha3, numeric, name, language, locale, timezone, currency, mcc)
# Source: ISO 3166-1 (all 249 officially assigned codes), ISO 4217, IANA tzdb, ITU E.212 MCC.
COUNTRIES = [
    ("AF", "AFG", "004", "Afghanistan", "fa", "fa-AF", "Asia/Kabul", "AFN", "412"),
    ("AX", "ALA", "248", "Aland Islands", "sv", "sv-AX", "Europe/Mariehamn", "EUR", "244"),
    ("AL", "ALB", "008", "Albania", "sq", "sq-AL", "Europe/Tirane", "ALL", "276"),
    ("DZ", "DZA", "012", "Algeria", "ar", "ar-DZ", "Africa/Algiers", "DZD", "603"),
    ("AS", "ASM", "016", "American Samoa", "en", "en-AS", "Pacific/Pago_Pago", "USD", "544"),
    ("AD", "AND", "020", "Andorra", "ca", "ca-AD", "Europe/Andorra", "EUR", "213"),
    ("AO", "AGO", "024", "Angola", "pt", "pt-AO", "Africa/Luanda", "AOA", "631"),
    ("AI", "AIA", "660", "Anguilla", "en", "en-AI", "America/Anguilla", "XCD", "365"),
    ("AQ", "ATA", "010", "Antarctica", "en", "en-AQ", "Antarctica/McMurdo", "USD", "901"),
    ("AG", "ATG", "028", "Antigua and Barbuda", "en", "en-AG", "America/Antigua", "XCD", "344"),
    ("AR", "ARG", "032", "Argentina", "es", "es-AR", "America/Argentina/Buenos_Aires", "ARS", "722"),
    ("AM", "ARM", "051", "Armenia", "hy", "hy-AM", "Asia/Yerevan", "AMD", "283"),
    ("AW", "ABW", "533", "Aruba", "nl", "nl-AW", "America/Aruba", "AWG", "363"),
    ("AU", "AUS", "036", "Australia", "en", "en-AU", "Australia/Sydney", "AUD", "505"),
    ("AT", "AUT", "040", "Austria", "de", "de-AT", "Europe/Vienna", "EUR", "232"),
    ("AZ", "AZE", "031", "Azerbaijan", "az", "az-AZ", "Asia/Baku", "AZN", "400"),
    ("BS", "BHS", "044", "Bahamas", "en", "en-BS", "America/Nassau", "BSD", "364"),
    ("BH", "BHR", "048", "Bahrain", "ar", "ar-BH", "Asia/Bahrain", "BHD", "426"),
    ("BD", "BGD", "050", "Bangladesh", "bn", "bn-BD", "Asia/Dhaka", "BDT", "470"),
    ("BB", "BRB", "052", "Barbados", "en", "en-BB", "America/Barbados", "BBD", "342"),
    ("BY", "BLR", "112", "Belarus", "be", "be-BY", "Europe/Minsk", "BYN", "257"),
    ("BE", "BEL", "056", "Belgium", "nl", "nl-BE", "Europe/Brussels", "EUR", "206"),
    ("BZ", "BLZ", "084", "Belize", "en", "en-BZ", "America/Belize", "BZD", "702"),
    ("BJ", "BEN", "204", "Benin", "fr", "fr-BJ", "Africa/Porto-Novo", "XOF", "616"),
    ("BM", "BMU", "060", "Bermuda", "en", "en-BM", "Atlantic/Bermuda", "BMD", "350"),
    ("BT", "BTN", "064", "Bhutan", "dz", "dz-BT", "Asia/Thimphu", "BTN", "402"),
    ("BO", "BOL", "068", "Bolivia", "es", "es-BO", "America/La_Paz", "BOB", "736"),
    ("BQ", "BES", "535", "Bonaire, Sint Eustatius and Saba", "nl", "nl-BQ", "America/Kralendijk", "USD", "362"),
    ("BA", "BIH", "070", "Bosnia and Herzegovina", "bs", "bs-BA", "Europe/Sarajevo", "BAM", "218"),
    ("BW", "BWA", "072", "Botswana", "en", "en-BW", "Africa/Gaborone", "BWP", "652"),
    ("BV", "BVT", "074", "Bouvet Island", "no", "no-BV", "Europe/Oslo", "NOK", "242"),
    ("BR", "BRA", "076", "Brazil", "pt", "pt-BR", "America/Sao_Paulo", "BRL", "724"),
    ("IO", "IOT", "086", "British Indian Ocean Territory", "en", "en-IO", "Indian/Chagos", "USD", "901"),
    ("BN", "BRN", "096", "Brunei Darussalam", "ms", "ms-BN", "Asia/Brunei", "BND", "528"),
    ("BG", "BGR", "100", "Bulgaria", "bg", "bg-BG", "Europe/Sofia", "BGN", "284"),
    ("BF", "BFA", "854", "Burkina Faso", "fr", "fr-BF", "Africa/Ouagadougou", "XOF", "613"),
    ("BI", "BDI", "108", "Burundi", "fr", "fr-BI", "Africa/Bujumbura", "BIF", "642"),
    ("CV", "CPV", "132", "Cabo Verde", "pt", "pt-CV", "Atlantic/Cape_Verde", "CVE", "625"),
    ("KH", "KHM", "116", "Cambodia", "km", "km-KH", "Asia/Phnom_Penh", "KHR", "456"),
    ("CM", "CMR", "120", "Cameroon", "fr", "fr-CM", "Africa/Douala", "XAF", "624"),
    ("CA", "CAN", "124", "Canada", "en", "en-CA", "America/Toronto", "CAD", "302"),
    ("KY", "CYM", "136", "Cayman Islands", "en", "en-KY", "America/Cayman", "KYD", "346"),
    ("CF", "CAF", "140", "Central African Republic", "fr", "fr-CF", "Africa/Bangui", "XAF", "623"),
    ("TD", "TCD", "148", "Chad", "fr", "fr-TD", "Africa/Ndjamena", "XAF", "622"),
    ("CL", "CHL", "152", "Chile", "es", "es-CL", "America/Santiago", "CLP", "730"),
    ("CN", "CHN", "156", "China", "zh", "zh-CN", "Asia/Shanghai", "CNY", "460"),
    ("CX", "CXR", "162", "Christmas Island", "en", "en-CX", "Indian/Christmas", "AUD", "505"),
    ("CC", "CCK", "166", "Cocos (Keeling) Islands", "en", "en-CC", "Indian/Cocos", "AUD", "505"),
    ("CO", "COL", "170", "Colombia", "es", "es-CO", "America/Bogota", "COP", "732"),
    ("KM", "COM", "174", "Comoros", "ar", "ar-KM", "Indian/Comoro", "KMF", "654"),
    ("CG", "COG", "178", "Congo", "fr", "fr-CG", "Africa/Brazzaville", "XAF", "629"),
    ("CD", "COD", "180", "Congo, Democratic Republic of the", "fr", "fr-CD", "Africa/Kinshasa", "CDF", "630"),
    ("CK", "COK", "184", "Cook Islands", "en", "en-CK", "Pacific/Rarotonga", "NZD", "548"),
    ("CR", "CRI", "188", "Costa Rica", "es", "es-CR", "America/Costa_Rica", "CRC", "712"),
    ("CI", "CIV", "384", "Cote d'Ivoire", "fr", "fr-CI", "Africa/Abidjan", "XOF", "612"),
    ("HR", "HRV", "191", "Croatia", "hr", "hr-HR", "Europe/Zagreb", "EUR", "219"),
    ("CU", "CUB", "192", "Cuba", "es", "es-CU", "America/Havana", "CUP", "368"),
    ("CW", "CUW", "531", "Curacao", "nl", "nl-CW", "America/Curacao", "ANG", "362"),
    ("CY", "CYP", "196", "Cyprus", "el", "el-CY", "Asia/Nicosia", "EUR", "280"),
    ("CZ", "CZE", "203", "Czechia", "cs", "cs-CZ", "Europe/Prague", "CZK", "230"),
    ("DK", "DNK", "208", "Denmark", "da", "da-DK", "Europe/Copenhagen", "DKK", "238"),
    ("DJ", "DJI", "262", "Djibouti", "fr", "fr-DJ", "Africa/Djibouti", "DJF", "638"),
    ("DM", "DMA", "212", "Dominica", "en", "en-DM", "America/Dominica", "XCD", "366"),
    ("DO", "DOM", "214", "Dominican Republic", "es", "es-DO", "America/Santo_Domingo", "DOP", "370"),
    ("EC", "ECU", "218", "Ecuador", "es", "es-EC", "America/Guayaquil", "USD", "740"),
    ("EG", "EGY", "818", "Egypt", "ar", "ar-EG", "Africa/Cairo", "EGP", "602"),
    ("SV", "SLV", "222", "El Salvador", "es", "es-SV", "America/El_Salvador", "USD", "706"),
    ("GQ", "GNQ", "226", "Equatorial Guinea", "es", "es-GQ", "Africa/Malabo", "XAF", "627"),
    ("ER", "ERI", "232", "Eritrea", "ti", "ti-ER", "Africa/Asmara", "ERN", "657"),
    ("EE", "EST", "233", "Estonia", "et", "et-EE", "Europe/Tallinn", "EUR", "248"),
    ("SZ", "SWZ", "748", "Eswatini", "en", "en-SZ", "Africa/Mbabane", "SZL", "653"),
    ("ET", "ETH", "231", "Ethiopia", "am", "am-ET", "Africa/Addis_Ababa", "ETB", "636"),
    ("FK", "FLK", "238", "Falkland Islands (Malvinas)", "en", "en-FK", "Atlantic/Stanley", "FKP", "750"),
    ("FO", "FRO", "234", "Faroe Islands", "fo", "fo-FO", "Atlantic/Faroe", "DKK", "288"),
    ("FJ", "FJI", "242", "Fiji", "en", "en-FJ", "Pacific/Fiji", "FJD", "542"),
    ("FI", "FIN", "246", "Finland", "fi", "fi-FI", "Europe/Helsinki", "EUR", "244"),
    ("FR", "FRA", "250", "France", "fr", "fr-FR", "Europe/Paris", "EUR", "208"),
    ("GF", "GUF", "254", "French Guiana", "fr", "fr-GF", "America/Cayenne", "EUR", "742"),
    ("PF", "PYF", "258", "French Polynesia", "fr", "fr-PF", "Pacific/Tahiti", "XPF", "547"),
    ("TF", "ATF", "260", "French Southern Territories", "fr", "fr-TF", "Indian/Kerguelen", "EUR", "901"),
    ("GA", "GAB", "266", "Gabon", "fr", "fr-GA", "Africa/Libreville", "XAF", "628"),
    ("GM", "GMB", "270", "Gambia", "en", "en-GM", "Africa/Banjul", "GMD", "607"),
    ("GE", "GEO", "268", "Georgia", "ka", "ka-GE", "Asia/Tbilisi", "GEL", "282"),
    ("DE", "DEU", "276", "Germany", "de", "de-DE", "Europe/Berlin", "EUR", "262"),
    ("GH", "GHA", "288", "Ghana", "en", "en-GH", "Africa/Accra", "GHS", "620"),
    ("GI", "GIB", "292", "Gibraltar", "en", "en-GI", "Europe/Gibraltar", "GIP", "266"),
    ("GR", "GRC", "300", "Greece", "el", "el-GR", "Europe/Athens", "EUR", "202"),
    ("GL", "GRL", "304", "Greenland", "kl", "kl-GL", "America/Nuuk", "DKK", "290"),
    ("GD", "GRD", "308", "Grenada", "en", "en-GD", "America/Grenada", "XCD", "352"),
    ("GP", "GLP", "312", "Guadeloupe", "fr", "fr-GP", "America/Guadeloupe", "EUR", "340"),
    ("GU", "GUM", "316", "Guam", "en", "en-GU", "Pacific/Guam", "USD", "310"),
    ("GT", "GTM", "320", "Guatemala", "es", "es-GT", "America/Guatemala", "GTQ", "704"),
    ("GG", "GGY", "831", "Guernsey", "en", "en-GG", "Europe/Guernsey", "GBP", "234"),
    ("GN", "GIN", "324", "Guinea", "fr", "fr-GN", "Africa/Conakry", "GNF", "611"),
    ("GW", "GNB", "624", "Guinea-Bissau", "pt", "pt-GW", "Africa/Bissau", "XOF", "632"),
    ("GY", "GUY", "328", "Guyana", "en", "en-GY", "America/Guyana", "GYD", "738"),
    ("HT", "HTI", "332", "Haiti", "fr", "fr-HT", "America/Port-au-Prince", "HTG", "372"),
    ("HM", "HMD", "334", "Heard Island and McDonald Islands", "en", "en-HM", "Indian/Kerguelen", "AUD", "505"),
    ("VA", "VAT", "336", "Holy See", "it", "it-VA", "Europe/Vatican", "EUR", "225"),
    ("HN", "HND", "340", "Honduras", "es", "es-HN", "America/Tegucigalpa", "HNL", "708"),
    ("HK", "HKG", "344", "Hong Kong", "zh", "zh-HK", "Asia/Hong_Kong", "HKD", "454"),
    ("HU", "HUN", "348", "Hungary", "hu", "hu-HU", "Europe/Budapest", "HUF", "216"),
    ("IS", "ISL", "352", "Iceland", "is", "is-IS", "Atlantic/Reykjavik", "ISK", "274"),
    ("IN", "IND", "356", "India", "en", "en-IN", "Asia/Kolkata", "INR", "404"),
    ("ID", "IDN", "360", "Indonesia", "id", "id-ID", "Asia/Jakarta", "IDR", "510"),
    ("IR", "IRN", "364", "Iran, Islamic Republic of", "fa", "fa-IR", "Asia/Tehran", "IRR", "432"),
    ("IQ", "IRQ", "368", "Iraq", "ar", "ar-IQ", "Asia/Baghdad", "IQD", "418"),
    ("IE", "IRL", "372", "Ireland", "en", "en-IE", "Europe/Dublin", "EUR", "272"),
    ("IM", "IMN", "833", "Isle of Man", "en", "en-IM", "Europe/Isle_of_Man", "GBP", "234"),
    ("IL", "ISR", "376", "Israel", "he", "he-IL", "Asia/Jerusalem", "ILS", "425"),
    ("IT", "ITA", "380", "Italy", "it", "it-IT", "Europe/Rome", "EUR", "222"),
    ("JM", "JAM", "388", "Jamaica", "en", "en-JM", "America/Jamaica", "JMD", "338"),
    ("JP", "JPN", "392", "Japan", "ja", "ja-JP", "Asia/Tokyo", "JPY", "440"),
    ("JE", "JEY", "832", "Jersey", "en", "en-JE", "Europe/Jersey", "GBP", "234"),
    ("JO", "JOR", "400", "Jordan", "ar", "ar-JO", "Asia/Amman", "JOD", "416"),
    ("KZ", "KAZ", "398", "Kazakhstan", "kk", "kk-KZ", "Asia/Almaty", "KZT", "401"),
    ("KE", "KEN", "404", "Kenya", "en", "en-KE", "Africa/Nairobi", "KES", "639"),
    ("KI", "KIR", "296", "Kiribati", "en", "en-KI", "Pacific/Tarawa", "AUD", "545"),
    ("KP", "PRK", "408", "Korea, Democratic People's Republic of", "ko", "ko-KP", "Asia/Pyongyang", "KPW", "467"),
    ("KR", "KOR", "410", "Korea, Republic of", "ko", "ko-KR", "Asia/Seoul", "KRW", "450"),
    ("KW", "KWT", "414", "Kuwait", "ar", "ar-KW", "Asia/Kuwait", "KWD", "419"),
    ("KG", "KGZ", "417", "Kyrgyzstan", "ky", "ky-KG", "Asia/Bishkek", "KGS", "437"),
    ("LA", "LAO", "418", "Lao People's Democratic Republic", "lo", "lo-LA", "Asia/Vientiane", "LAK", "457"),
    ("LV", "LVA", "428", "Latvia", "lv", "lv-LV", "Europe/Riga", "EUR", "247"),
    ("LB", "LBN", "422", "Lebanon", "ar", "ar-LB", "Asia/Beirut", "LBP", "415"),
    ("LS", "LSO", "426", "Lesotho", "en", "en-LS", "Africa/Maseru", "LSL", "651"),
    ("LR", "LBR", "430", "Liberia", "en", "en-LR", "Africa/Monrovia", "LRD", "618"),
    ("LY", "LBY", "434", "Libya", "ar", "ar-LY", "Africa/Tripoli", "LYD", "606"),
    ("LI", "LIE", "438", "Liechtenstein", "de", "de-LI", "Europe/Vaduz", "CHF", "295"),
    ("LT", "LTU", "440", "Lithuania", "lt", "lt-LT", "Europe/Vilnius", "EUR", "246"),
    ("LU", "LUX", "442", "Luxembourg", "fr", "fr-LU", "Europe/Luxembourg", "EUR", "270"),
    ("MO", "MAC", "446", "Macao", "zh", "zh-MO", "Asia/Macau", "MOP", "455"),
    ("MG", "MDG", "450", "Madagascar", "fr", "fr-MG", "Indian/Antananarivo", "MGA", "646"),
    ("MW", "MWI", "454", "Malawi", "en", "en-MW", "Africa/Blantyre", "MWK", "650"),
    ("MY", "MYS", "458", "Malaysia", "ms", "ms-MY", "Asia/Kuala_Lumpur", "MYR", "502"),
    ("MV", "MDV", "462", "Maldives", "dv", "dv-MV", "Indian/Maldives", "MVR", "472"),
    ("ML", "MLI", "466", "Mali", "fr", "fr-ML", "Africa/Bamako", "XOF", "610"),
    ("MT", "MLT", "470", "Malta", "mt", "mt-MT", "Europe/Malta", "EUR", "278"),
    ("MH", "MHL", "584", "Marshall Islands", "en", "en-MH", "Pacific/Majuro", "USD", "551"),
    ("MQ", "MTQ", "474", "Martinique", "fr", "fr-MQ", "America/Martinique", "EUR", "340"),
    ("MR", "MRT", "478", "Mauritania", "ar", "ar-MR", "Africa/Nouakchott", "MRU", "609"),
    ("MU", "MUS", "480", "Mauritius", "en", "en-MU", "Indian/Mauritius", "MUR", "617"),
    ("YT", "MYT", "175", "Mayotte", "fr", "fr-YT", "Indian/Mayotte", "EUR", "647"),
    ("MX", "MEX", "484", "Mexico", "es", "es-MX", "America/Mexico_City", "MXN", "334"),
    ("FM", "FSM", "583", "Micronesia, Federated States of", "en", "en-FM", "Pacific/Pohnpei", "USD", "550"),
    ("MD", "MDA", "498", "Moldova, Republic of", "ro", "ro-MD", "Europe/Chisinau", "MDL", "259"),
    ("MC", "MCO", "492", "Monaco", "fr", "fr-MC", "Europe/Monaco", "EUR", "212"),
    ("MN", "MNG", "496", "Mongolia", "mn", "mn-MN", "Asia/Ulaanbaatar", "MNT", "428"),
    ("ME", "MNE", "499", "Montenegro", "sr", "sr-ME", "Europe/Podgorica", "EUR", "297"),
    ("MS", "MSR", "500", "Montserrat", "en", "en-MS", "America/Montserrat", "XCD", "354"),
    ("MA", "MAR", "504", "Morocco", "ar", "ar-MA", "Africa/Casablanca", "MAD", "604"),
    ("MZ", "MOZ", "508", "Mozambique", "pt", "pt-MZ", "Africa/Maputo", "MZN", "643"),
    ("MM", "MMR", "104", "Myanmar", "my", "my-MM", "Asia/Yangon", "MMK", "414"),
    ("NA", "NAM", "516", "Namibia", "en", "en-NA", "Africa/Windhoek", "NAD", "649"),
    ("NR", "NRU", "520", "Nauru", "en", "en-NR", "Pacific/Nauru", "AUD", "536"),
    ("NP", "NPL", "524", "Nepal", "ne", "ne-NP", "Asia/Kathmandu", "NPR", "429"),
    ("NL", "NLD", "528", "Netherlands", "nl", "nl-NL", "Europe/Amsterdam", "EUR", "204"),
    ("NC", "NCL", "540", "New Caledonia", "fr", "fr-NC", "Pacific/Noumea", "XPF", "546"),
    ("NZ", "NZL", "554", "New Zealand", "en", "en-NZ", "Pacific/Auckland", "NZD", "530"),
    ("NI", "NIC", "558", "Nicaragua", "es", "es-NI", "America/Managua", "NIO", "710"),
    ("NE", "NER", "562", "Niger", "fr", "fr-NE", "Africa/Niamey", "XOF", "614"),
    ("NG", "NGA", "566", "Nigeria", "en", "en-NG", "Africa/Lagos", "NGN", "621"),
    ("NU", "NIU", "570", "Niue", "en", "en-NU", "Pacific/Niue", "NZD", "555"),
    ("NF", "NFK", "574", "Norfolk Island", "en", "en-NF", "Pacific/Norfolk", "AUD", "505"),
    ("MK", "MKD", "807", "North Macedonia", "mk", "mk-MK", "Europe/Skopje", "MKD", "294"),
    ("MP", "MNP", "580", "Northern Mariana Islands", "en", "en-MP", "Pacific/Saipan", "USD", "310"),
    ("NO", "NOR", "578", "Norway", "nb", "nb-NO", "Europe/Oslo", "NOK", "242"),
    ("OM", "OMN", "512", "Oman", "ar", "ar-OM", "Asia/Muscat", "OMR", "422"),
    ("PK", "PAK", "586", "Pakistan", "ur", "ur-PK", "Asia/Karachi", "PKR", "410"),
    ("PW", "PLW", "585", "Palau", "en", "en-PW", "Pacific/Palau", "USD", "552"),
    ("PS", "PSE", "275", "Palestine, State of", "ar", "ar-PS", "Asia/Gaza", "ILS", "425"),
    ("PA", "PAN", "591", "Panama", "es", "es-PA", "America/Panama", "PAB", "714"),
    ("PG", "PNG", "598", "Papua New Guinea", "en", "en-PG", "Pacific/Port_Moresby", "PGK", "537"),
    ("PY", "PRY", "600", "Paraguay", "es", "es-PY", "America/Asuncion", "PYG", "744"),
    ("PE", "PER", "604", "Peru", "es", "es-PE", "America/Lima", "PEN", "716"),
    ("PH", "PHL", "608", "Philippines", "en", "en-PH", "Asia/Manila", "PHP", "515"),
    ("PN", "PCN", "612", "Pitcairn", "en", "en-PN", "Pacific/Pitcairn", "NZD", "530"),
    ("PL", "POL", "616", "Poland", "pl", "pl-PL", "Europe/Warsaw", "PLN", "260"),
    ("PT", "PRT", "620", "Portugal", "pt", "pt-PT", "Europe/Lisbon", "EUR", "268"),
    ("PR", "PRI", "630", "Puerto Rico", "es", "es-PR", "America/Puerto_Rico", "USD", "330"),
    ("QA", "QAT", "634", "Qatar", "ar", "ar-QA", "Asia/Qatar", "QAR", "427"),
    ("RE", "REU", "638", "Reunion", "fr", "fr-RE", "Indian/Reunion", "EUR", "647"),
    ("RO", "ROU", "642", "Romania", "ro", "ro-RO", "Europe/Bucharest", "RON", "226"),
    ("RU", "RUS", "643", "Russian Federation", "ru", "ru-RU", "Europe/Moscow", "RUB", "250"),
    ("RW", "RWA", "646", "Rwanda", "rw", "rw-RW", "Africa/Kigali", "RWF", "635"),
    ("BL", "BLM", "652", "Saint Barthelemy", "fr", "fr-BL", "America/St_Barthelemy", "EUR", "340"),
    ("SH", "SHN", "654", "Saint Helena, Ascension and Tristan da Cunha", "en", "en-SH", "Atlantic/St_Helena", "SHP", "658"),
    ("KN", "KNA", "659", "Saint Kitts and Nevis", "en", "en-KN", "America/St_Kitts", "XCD", "356"),
    ("LC", "LCA", "662", "Saint Lucia", "en", "en-LC", "America/St_Lucia", "XCD", "358"),
    ("MF", "MAF", "663", "Saint Martin (French part)", "fr", "fr-MF", "America/Marigot", "EUR", "340"),
    ("PM", "SPM", "666", "Saint Pierre and Miquelon", "fr", "fr-PM", "America/Miquelon", "EUR", "308"),
    ("VC", "VCT", "670", "Saint Vincent and the Grenadines", "en", "en-VC", "America/St_Vincent", "XCD", "360"),
    ("WS", "WSM", "882", "Samoa", "sm", "sm-WS", "Pacific/Apia", "WST", "549"),
    ("SM", "SMR", "674", "San Marino", "it", "it-SM", "Europe/San_Marino", "EUR", "292"),
    ("ST", "STP", "678", "Sao Tome and Principe", "pt", "pt-ST", "Africa/Sao_Tome", "STN", "626"),
    ("SA", "SAU", "682", "Saudi Arabia", "ar", "ar-SA", "Asia/Riyadh", "SAR", "420"),
    ("SN", "SEN", "686", "Senegal", "fr", "fr-SN", "Africa/Dakar", "XOF", "608"),
    ("RS", "SRB", "688", "Serbia", "sr", "sr-RS", "Europe/Belgrade", "RSD", "220"),
    ("SC", "SYC", "690", "Seychelles", "en", "en-SC", "Indian/Mahe", "SCR", "633"),
    ("SL", "SLE", "694", "Sierra Leone", "en", "en-SL", "Africa/Freetown", "SLE", "619"),
    ("SG", "SGP", "702", "Singapore", "en", "en-SG", "Asia/Singapore", "SGD", "525"),
    ("SX", "SXM", "534", "Sint Maarten (Dutch part)", "nl", "nl-SX", "America/Lower_Princes", "ANG", "362"),
    ("SK", "SVK", "703", "Slovakia", "sk", "sk-SK", "Europe/Bratislava", "EUR", "231"),
    ("SI", "SVN", "705", "Slovenia", "sl", "sl-SI", "Europe/Ljubljana", "EUR", "293"),
    ("SB", "SLB", "090", "Solomon Islands", "en", "en-SB", "Pacific/Guadalcanal", "SBD", "540"),
    ("SO", "SOM", "706", "Somalia", "so", "so-SO", "Africa/Mogadishu", "SOS", "637"),
    ("ZA", "ZAF", "710", "South Africa", "en", "en-ZA", "Africa/Johannesburg", "ZAR", "655"),
    ("GS", "SGS", "239", "South Georgia and the South Sandwich Islands", "en", "en-GS", "Atlantic/South_Georgia", "GBP", "750"),
    ("SS", "SSD", "728", "South Sudan", "en", "en-SS", "Africa/Juba", "SSP", "659"),
    ("ES", "ESP", "724", "Spain", "es", "es-ES", "Europe/Madrid", "EUR", "214"),
    ("LK", "LKA", "144", "Sri Lanka", "si", "si-LK", "Asia/Colombo", "LKR", "413"),
    ("SD", "SDN", "729", "Sudan", "ar", "ar-SD", "Africa/Khartoum", "SDG", "634"),
    ("SR", "SUR", "740", "Suriname", "nl", "nl-SR", "America/Paramaribo", "SRD", "746"),
    ("SJ", "SJM", "744", "Svalbard and Jan Mayen", "nb", "nb-SJ", "Arctic/Longyearbyen", "NOK", "242"),
    ("SE", "SWE", "752", "Sweden", "sv", "sv-SE", "Europe/Stockholm", "SEK", "240"),
    ("CH", "CHE", "756", "Switzerland", "de", "de-CH", "Europe/Zurich", "CHF", "228"),
    ("SY", "SYR", "760", "Syrian Arab Republic", "ar", "ar-SY", "Asia/Damascus", "SYP", "417"),
    ("TW", "TWN", "158", "Taiwan, Province of China", "zh", "zh-TW", "Asia/Taipei", "TWD", "466"),
    ("TJ", "TJK", "762", "Tajikistan", "tg", "tg-TJ", "Asia/Dushanbe", "TJS", "436"),
    ("TZ", "TZA", "834", "Tanzania, United Republic of", "sw", "sw-TZ", "Africa/Dar_es_Salaam", "TZS", "640"),
    ("TH", "THA", "764", "Thailand", "th", "th-TH", "Asia/Bangkok", "THB", "520"),
    ("TL", "TLS", "626", "Timor-Leste", "pt", "pt-TL", "Asia/Dili", "USD", "514"),
    ("TG", "TGO", "768", "Togo", "fr", "fr-TG", "Africa/Lome", "XOF", "615"),
    ("TK", "TKL", "772", "Tokelau", "en", "en-TK", "Pacific/Fakaofo", "NZD", "554"),
    ("TO", "TON", "776", "Tonga", "to", "to-TO", "Pacific/Tongatapu", "TOP", "539"),
    ("TT", "TTO", "780", "Trinidad and Tobago", "en", "en-TT", "America/Port_of_Spain", "TTD", "374"),
    ("TN", "TUN", "788", "Tunisia", "ar", "ar-TN", "Africa/Tunis", "TND", "605"),
    ("TR", "TUR", "792", "Turkiye", "tr", "tr-TR", "Europe/Istanbul", "TRY", "286"),
    ("TM", "TKM", "795", "Turkmenistan", "tk", "tk-TM", "Asia/Ashgabat", "TMT", "438"),
    ("TC", "TCA", "796", "Turks and Caicos Islands", "en", "en-TC", "America/Grand_Turk", "USD", "376"),
    ("TV", "TUV", "798", "Tuvalu", "en", "en-TV", "Pacific/Funafuti", "AUD", "553"),
    ("UG", "UGA", "800", "Uganda", "en", "en-UG", "Africa/Kampala", "UGX", "641"),
    ("UA", "UKR", "804", "Ukraine", "uk", "uk-UA", "Europe/Kyiv", "UAH", "255"),
    ("AE", "ARE", "784", "United Arab Emirates", "ar", "ar-AE", "Asia/Dubai", "AED", "424"),
    ("GB", "GBR", "826", "United Kingdom", "en", "en-GB", "Europe/London", "GBP", "234"),
    ("US", "USA", "840", "United States", "en", "en-US", "America/New_York", "USD", "310"),
    ("UM", "UMI", "581", "United States Minor Outlying Islands", "en", "en-UM", "Pacific/Wake", "USD", "310"),
    ("UY", "URY", "858", "Uruguay", "es", "es-UY", "America/Montevideo", "UYU", "748"),
    ("UZ", "UZB", "860", "Uzbekistan", "uz", "uz-UZ", "Asia/Tashkent", "UZS", "434"),
    ("VU", "VUT", "548", "Vanuatu", "en", "en-VU", "Pacific/Efate", "VUV", "541"),
    ("VE", "VEN", "862", "Venezuela, Bolivarian Republic of", "es", "es-VE", "America/Caracas", "VES", "734"),
    ("VN", "VNM", "704", "Vietnam", "vi", "vi-VN", "Asia/Ho_Chi_Minh", "VND", "452"),
    ("VG", "VGB", "092", "Virgin Islands, British", "en", "en-VG", "America/Tortola", "USD", "348"),
    ("VI", "VIR", "850", "Virgin Islands, U.S.", "en", "en-VI", "America/St_Thomas", "USD", "310"),
    ("WF", "WLF", "876", "Wallis and Futuna", "fr", "fr-WF", "Pacific/Wallis", "XPF", "543"),
    ("EH", "ESH", "732", "Western Sahara", "ar", "ar-EH", "Africa/El_Aaiun", "MAD", "604"),
    ("YE", "YEM", "887", "Yemen", "ar", "ar-YE", "Asia/Aden", "YER", "421"),
    ("ZM", "ZMB", "894", "Zambia", "en", "en-ZM", "Africa/Lusaka", "ZMW", "645"),
    ("ZW", "ZWE", "716", "Zimbabwe", "en", "en-ZW", "Africa/Harare", "ZWL", "648"),
]


def flag_emoji(alpha2: str) -> str:
    return "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in alpha2.upper())


def kotlin_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def validate():
    assert len(COUNTRIES) == 249, f"Expected 249 ISO 3166-1 entries, got {len(COUNTRIES)}"
    a2 = [c[0] for c in COUNTRIES]
    a3 = [c[1] for c in COUNTRIES]
    num = [c[2] for c in COUNTRIES]
    assert len(set(a2)) == 249, "Duplicate alpha-2 code detected!"
    assert len(set(a3)) == 249, "Duplicate alpha-3 code detected!"
    assert len(set(num)) == 249, "Duplicate numeric code detected!"
    for code in POPULAR_CODES:
        assert code in a2, f"Popular code {code} missing!"


def generate_kotlin(sorted_countries):
    out_path = ROOT / "patches/src/main/kotlin/app/morphe/patches/all/misc/country/CountryData.kt"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "package app.morphe.patches.all.misc.country",
        "",
        "/**",
        " * Immutable ISO 3166-1 country/territory profile used for consistent spoofing",
        " * across telephony, locale, timezone, currency, and resource layers.",
        " */",
        "data class CountryProfile(",
        "    val alpha2: String,",
        "    val alpha3: String,",
        "    val numeric: String,",
        "    val name: String,",
        "    val flag: String,",
        "    val language: String,",
        "    val localeTag: String,",
        "    val timezone: String,",
        "    val currency: String,",
        "    val mcc: String,",
        ") {",
        "    val alpha2Lower: String get() = alpha2.lowercase()",
        "    val operatorNumeric: String get() = \"${mcc}01\"",
        "    val displayLabel: String get() = \"$flag $name ($alpha2)\"",
        "}",
        "",
        "/**",
        " * Complete ISO 3166-1 registry (all 249 officially assigned codes).",
        " * Generated by scripts/generate_country_data.py — do not edit manually.",
        " */",
        "object CountryRegistry {",
        f"    val POPULAR_CODES: List<String> = listOf({', '.join(f'\"{c}\"' for c in POPULAR_CODES)})",
        "",
        "    val ALL_COUNTRIES: List<CountryProfile> = listOf(",
    ]
    for a2, a3, num, name, lang, loc, tz, cur, mcc in sorted_countries:
        fl = flag_emoji(a2)
        lines.append(
            f'        CountryProfile("{a2}", "{a3}", "{num}", "{kotlin_escape(name)}", '
            f'"{fl}", "{lang}", "{loc}", "{tz}", "{cur}", "{mcc}"),'
        )
    lines.extend([
        "    )",
        "",
        "    private val BY_ALPHA2: Map<String, CountryProfile> = ALL_COUNTRIES.associateBy { it.alpha2 }",
        "    private val BY_ALPHA3: Map<String, CountryProfile> = ALL_COUNTRIES.associateBy { it.alpha3 }",
        "    private val BY_NUMERIC: Map<String, CountryProfile> = ALL_COUNTRIES.associateBy { it.numeric }",
        "    private val BY_NAME_LOWER: Map<String, CountryProfile> = ALL_COUNTRIES.associateBy { it.name.lowercase() }",
        "",
        "    val ALL_ALPHA2_SET: Set<String> = BY_ALPHA2.keys",
        "    val ALL_ALPHA3_SET: Set<String> = BY_ALPHA3.keys",
        "",
        "    /**",
        "     * Resolves a user-supplied value (ISO alpha-2, alpha-3, numeric code, or country name).",
        "     */",
        "    fun resolve(input: String?): CountryProfile? {",
        "        val cleaned = input?.trim().orEmpty()",
        "        if (cleaned.isEmpty()) return null",
        "        val upper = cleaned.uppercase()",
        "        BY_ALPHA2[upper]?.let { return it }",
        "        BY_ALPHA3[upper]?.let { return it }",
        "        BY_NUMERIC[upper.padStart(3, '0')]?.let { return it }",
        "        BY_NAME_LOWER[cleaned.lowercase()]?.let { return it }",
        "        // Support labels formatted as \"<flag> Name (XX)\"",
        "        val codeMatch = Regex(\"\\\\(([A-Z]{2})\\\\)$\").find(upper)",
        "        if (codeMatch != null) {",
        "            BY_ALPHA2[codeMatch.groupValues[1]]?.let { return it }",
        "        }",
        "        return null",
        "    }",
        "",
        "    fun isValid(input: String?): Boolean = resolve(input) != null",
        "",
        "    /**",
        "     * Ordered option labels for Morphe Manager's native dropdown selector:",
        "     * popular countries pinned first, followed by all remaining countries alphabetically.",
        "     */",
        "    fun buildOptionValues(): Map<String, String> {",
        "        val map = LinkedHashMap<String, String>(ALL_COUNTRIES.size)",
        "        for (code in POPULAR_CODES) {",
        "            val c = BY_ALPHA2[code] ?: continue",
        "            map[\"★ ${c.flag} ${c.name} (${c.alpha2})\"] = c.alpha2",
        "        }",
        "        for (c in ALL_COUNTRIES) {",
        "            if (c.alpha2 in POPULAR_CODES) continue",
        "            map[\"${c.flag} ${c.name} (${c.alpha2})\"] = c.alpha2",
        "        }",
        "        return map",
        "    }",
        "}",
        "",
    ])
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def generate_json(sorted_countries):
    out_path = ROOT / "companion-ui/countries.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = [
        {
            "alpha2": a2,
            "alpha3": a3,
            "numeric": num,
            "name": name,
            "flag": flag_emoji(a2),
            "language": lang,
            "locale": loc,
            "timezone": tz,
            "currency": cur,
            "mcc": mcc,
            "popular": a2 in POPULAR_CODES,
        }
        for a2, a3, num, name, lang, loc, tz, cur, mcc in sorted_countries
    ]
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path, data


def generate_patches_list(sorted_countries):
    by_a2 = {c[0]: c for c in sorted_countries}
    values = {}
    for code in POPULAR_CODES:
        a2, _, _, name, *_ = by_a2[code]
        values[f"★ {flag_emoji(a2)} {name} ({a2})"] = a2
    for a2, _, _, name, *_ in sorted_countries:
        if a2 in POPULAR_CODES:
            continue
        values[f"{flag_emoji(a2)} {name} ({a2})"] = a2

    payload = {
        "NOTE": (
            "Seed patches-list.json matching PatchListGenerator output. "
            "Automatically regenerated by './gradlew generatePatchesList' in CI."
        ),
        "version": "1.0.2",
        "patches": [
            {
                "name": "Country Restriction Bypasser",
                "description": (
                    "Analyses the target APK for client-side country/region restrictions, "
                    "logs a detailed report separating bypassable vs server-only checks, "
                    "and applies targeted ISO 3166-1 spoofing."
                ),
                "default": False,
                "category": "Region & Privacy",
                "compatiblePackages": None,
                "options": [
                    {
                        "key": "countryCode",
                        "title": "Preferred country",
                        "description": "Please select your preferred country (complete ISO 3166-1 list, all 249 countries & territories).",
                        "required": True,
                        "type": "kotlin.String",
                        "default": "US",
                        "values": values,
                    },
                    {
                        "key": "patchTelephony",
                        "title": "Spoof Telephony & SIM country",
                        "description": "Replaces SIM/Network country ISO and operator MCC lookups (TelephonyManager, SubscriptionInfo).",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": True,
                        "values": None,
                    },
                    {
                        "key": "patchLocale",
                        "title": "Spoof Locale country",
                        "description": "Spoofs Locale.getCountry()/getISO3Country() in region-check contexts (or globally if strict context mode is disabled).",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": True,
                        "values": None,
                    },
                    {
                        "key": "patchTimezoneAndCurrency",
                        "title": "Spoof TimeZone & Currency",
                        "description": "Aligns TimeZone.getID() and Currency.getCurrencyCode() in region-check contexts with the selected country.",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": True,
                        "values": None,
                    },
                    {
                        "key": "patchSystemProperties",
                        "title": "Spoof region system properties",
                        "description": "Replaces country-specific system property reads (gsm.sim.operator.iso-country, ro.csc.countryiso_code, etc.).",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": True,
                        "values": None,
                    },
                    {
                        "key": "patchResources",
                        "title": "Patch manifest & resource configs",
                        "description": "Updates clearly identified country/region entries in AndroidManifest.xml and res/values/*.xml.",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": True,
                        "values": None,
                    },
                    {
                        "key": "patchEligibilityChecks",
                        "title": "Patch heuristic eligibility checks",
                        "description": "Overrides high-confidence client-side boolean country-eligibility helpers (experimental; conservative matching).",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": False,
                        "values": None,
                    },
                    {
                        "key": "onlyInRegionContext",
                        "title": "Strict region-context targeting",
                        "description": "Recommended. Only patches Locale/TimeZone/Currency calls inside classes or methods that exhibit country/region context, preventing side effects in date/number formatting.",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": True,
                        "values": None,
                    },
                    {
                        "key": "includeLibraryClasses",
                        "title": "Analyze third-party SDK classes",
                        "description": "Scan common analytics/ad/SDK packages in addition to app packages (never patches AndroidX/Kotlin stdlib internals).",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": False,
                        "values": None,
                    },
                    {
                        "key": "addReportMetadata",
                        "title": "Record report metadata in manifest",
                        "description": "Writes summary metadata entries (target country, counts of patched vs server-only findings) into AndroidManifest.xml.",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": True,
                        "values": None,
                    },
                    {
                        "key": "dryRunAnalysisOnly",
                        "title": "Analysis report only (dry run)",
                        "description": "Inspect the APK and log the full analysis report without modifying any DEX bytecode or resources.",
                        "required": False,
                        "type": "kotlin.Boolean",
                        "default": False,
                        "values": None,
                    },
                ],
            }
        ],
    }
    out_path = ROOT / "patches-list.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path


def main():
    validate()
    sorted_countries = sorted(COUNTRIES, key=lambda c: c[3].lower())
    kt = generate_kotlin(sorted_countries)
    js, _ = generate_json(sorted_countries)
    pl = generate_patches_list(sorted_countries)
    print(f"Generated {len(sorted_countries)} ISO 3166-1 countries:")
    print(f"  - {kt}")
    print(f"  - {js}")
    print(f"  - {pl}")


if __name__ == "__main__":
    main()
