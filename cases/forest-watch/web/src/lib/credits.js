// The credits both pages print: each licence named with a link to its own text, OpenStreetMap's copyright page, and
// BPS's publications by title with a direct link, as each source's terms ask (source audit, November 2026).
export const LIC = { by4: ["CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"], by3igo: ["CC BY 3.0 IGO", "https://creativecommons.org/licenses/by/3.0/igo/"],
  bysa: ["CC-BY-SA", "https://landy.mapbiomas.id/en/termsofuse"], odbl: ["ODbL 1.0", "https://opendatacommons.org/licenses/odbl/1-0/"] };
export const OSM = "https://www.openstreetmap.org/copyright";
// BPS asks for each publication's title and a direct link: the editions the yields and the rice figures were read from
export const BPS_PUBS = [
  ["BPS, Statistik Kelapa Sawit Indonesia 2017", "https://www.bps.go.id/id/publication/2018/11/13/b73ff9a5dc9f8d694d74635f", "Oil palm area and output, 2016."],
  ["BPS, Statistik Kelapa Sawit Indonesia 2018", "https://www.bps.go.id/id/publication/2019/11/22/1bc09b8c5de4dc77387c2a4b", "Oil palm area and output, 2017."],
  ["BPS, Statistik Kelapa Sawit Indonesia 2019", "https://www.bps.go.id/id/publication/2020/11/30/36cba77a73179202def4ba14", "Oil palm area and output, 2018."],
  ["BPS, Statistik Kelapa Sawit Indonesia 2020", "https://www.bps.go.id/id/publication/2021/11/30/5a3d0448122bc6753c953533", "Oil palm area and output, 2019."],
  ["BPS, Statistik Kelapa Sawit Indonesia 2021", "https://www.bps.go.id/id/publication/2022/11/30/254ee6bd32104c00437a4a61", "Oil palm area and output, 2020."],
  ["BPS, Statistik Kelapa Sawit Indonesia 2022", "https://www.bps.go.id/id/publication/2023/11/30/160f211bfc4f91e1b77974e1", "Oil palm area and output, 2021."],
  ["BPS, Statistik Kelapa Sawit Indonesia 2023", "https://www.bps.go.id/id/publication/2024/11/29/d5dcb42ab730df1be4339c34", "Oil palm area and output, 2022."],
  ["BPS, Statistik Tanaman Perkebunan Tahunan Indonesia 2024", "https://www.bps.go.id/id/publication/2025/08/29/8d2a6ab3510f9828daf73191", "Oil palm area and output, 2023."],
  ["BPS, Statistik Tanaman Perkebunan Tahunan Indonesia 2025", "https://www.bps.go.id/id/publication/2026/08/31/917571f773e8dde67bf24f13", "Oil palm area and output, 2024 and 2025."],
  ["BPS Kalimantan Tengah, Luas Panen, Produktivitas, dan Produksi Padi Menurut Kabupaten/Kota", "https://kalteng.bps.go.id/id/statistics-table/3/WmpaNk1YbGFjR0pOUjBKYWFIQlBSU3MwVHpOVWR6MDkjMw==/luas-panen--produktivitas--dan-produksi-padi-menurut-kabupaten-kota.html", "Rice output by regency, 2018–2025, from the area-sampling survey; the same table on BPS's pages for the Papua provinces, 2022–2025."],
];
// a licence's name as a link, for a credit line set as HTML
export const lic = (k) => `<a href="${LIC[k][1]}">${LIC[k][0]}</a>`;
