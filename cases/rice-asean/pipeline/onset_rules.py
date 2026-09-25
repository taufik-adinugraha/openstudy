"""The national rules for the start of the rainy season, as published, and how each is applied.

Every rule here was found and read on 2026-09-25; the source, the original wording and what had
to be changed to apply it to one unit's area-mean rainfall are kept with it. This is a
MEASUREMENT definition, not a check: onset.py applies it and writes tables; nothing here says
what a result should be.

Two ways to apply a rule, both computed where the rule has a spatial condition:
  area_mean  the rule on the unit's paddy-weighted mean rainfall (series.py), as BMKG applies
             its rule to a season zone's mean. Rainy-day counts are inflated on an area mean
             (some cell almost always has 0.1 mm), which makes day-count conditions easier.
  cells      the rule's station-share condition read as a share of the unit's CHIRPS cells,
             weighted as the area mean is (paddy x share of the cell inside the unit).
Wind conditions (PAGASA, TMD) cannot come from rainfall and are dropped; the record says so.
Day d is the candidate start day; windows are inclusive; a wet day is > 0.1 mm unless stated.
"""

from __future__ import annotations

RULES = {
    "bmkg": {
        "country": "Indonesia", "agency": "BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)",
        "rule": "a dasarian (10-day period) with >= 50 mm, followed by the next two dasarian each >= 50 mm; "
                "onset = first day of the first dasarian",
        "params": {"dasarian_mm": 50.0, "following": 2},
        "wording": "Awal musim hujan ditetapkan berdasarkan jumlah curah hujan selama satu dasarian (10 hari) yang "
                   "mencapai atau melebihi 50 milimeter, dan diikuti oleh dua dasarian berikutnya.",
        "source": "BMKG Stasiun Klimatologi Sumatera Selatan, Buletin Prediksi Musim Hujan 2025/2026, section B, "
                  "https://staklim-sumsel.bmkg.go.id/wp-content/uploads/2023/09/Buletin-PMH-2025-2026.pdf "
                  "(also el-nino-rice config.ONSET_RULE)",
        "timestep": "dasarian", "dropped": [], "variants": ["area_mean"],
        "note": "applied as the COMMON rule in every region; Java's table is el-nino-rice's data/onset.parquet",
    },
    "vn_south": {
        "country": "Viet Nam", "agency": "Southern Regional Hydro-Meteorological Station (Dai KTTV khu vuc Nam Bo)",
        # The station states two criteria and that meeting either starts the season (Thanh Nien
        # 20/04/2024: "cung co the tinh theo chi tieu 2"). Onset = the earlier of the two.
        "rule": "criterion 1 OR criterion 2, whichever is met first. "
                "C1: 5 consecutive days d..d+4 total > 25 mm; day d and at least 2 of d+1..d+4 are wet (> 0.1 mm); "
                "no more than 7 consecutive dry days in d+1..d+30. "
                "C2: day d > 5 mm; d+1..d+10 total > 50 mm with >= 5 wet days; afterwards no dry break longer than "
                "5 days, read here as within d+11..d+30",
        "params": {"wet_mm": 0.1,
                   "c1": {"window": 5, "total_mm": 25.0, "wet_in_rest": 2, "dry_run_max": 7, "look": (1, 30)},
                   "c2": {"start_mm": 5.0, "window": (1, 10), "total_mm": 50.0, "wet_days": 5, "dry_run_max": 5,
                          "look": (11, 30)},
                   "cells_share": 0.5},
        "wording": "C2 (Tuoi Tre, 05/05/2025): 'ngay bat dau mua mua la ngay co luong mua lon hon 5mm. Tong luong mua "
                   "10 ngay sau do lon hon 50mm, trong do co it nhat 5 ngay co mua. Dong thoi sau thoi ky nay khong co "
                   "chuoi ngay gian doan mua lien tuc qua 5 ngay.' C1 (Tuoi Tre 21/04/2024, quoting ThS. Le Dinh Quyet, "
                   "head of forecasting at the station): 'Tong luong mua cua 5 ngay lien tiep tren 25mm. Ngay bat dau "
                   "va it nhat 2 ngay trong chuoi 5 ngay lien tiep deu co luong mua tren 0,1mm/ngay. Khong co qua 7 "
                   "ngay lien tiep khong mua trong chuoi 30 ngay tiep theo.'",
        "source": "https://tuoitre.vn/tinh-thanh-nao-o-nam-bo-da-vao-mua-mua-20250505145243421.htm ; "
                  "https://tuoitre.vn/noi-nao-o-mien-nam-se-duoc-don-con-mua-dau-tien-chuyen-mua-20240421104005954.htm ; "
                  "https://thanhnien.vn/vi-sao-mua-mua-tphcm-mien-tay-bat-dau-khong-dong-deu-185240420100340718.htm ; "
                  "national project (NCHMF, Hoang Duc Cuong, report 16453/2019) adding '>= 50% of stations': "
                  "https://www.vista.gov.vn/news/ket-qua-nghien-cuu-trien-khai/nghien-cuu-xay-dung-phuong-phap-du-bao-"
                  "thoi-diem-bat-dau-va-ket-thuc-mua-mua-gio-mua-he-khu-vuc-trung-bo-tay-nguyen-va-nam-bo-3717.html",
        "timestep": "daily", "variants": ["area_mean", "cells"],
        "dropped": ["no search start date is published; the northern window (1 March) is used",
                    "C2's 'no break longer than 5 days afterwards' has no stated horizon; d+11..d+30 is this case's reading",
                    "'at least 2 days' in C1 is read as 2 days besides the start day (3 wet days in 5)"],
        "cells": "the national project's >= 50% of stations: the unit's onset is the first day by which >= 50% of its "
                 "(weighted) cells have met C1 or C2 on their own series (onset judged station by station, VTV 05/05/2025: "
                 "'28/84 tram ... buoc vao mua mua')",
        "confidence": "wording high (three articles quoting the station agree); status as a formally published rule "
                      "medium-low: no primary station or NCHMF document was reached (vnmha.mae.gov.vn returned 500)",
    },
    "pagasa": {
        "country": "Philippines", "agency": "PAGASA (DOST)",
        "rule": "the start of a 5-day period in May-July with total >= 25 mm and >= 1 mm on 3 consecutive days "
                "within it; at least 7 of 13 stations (> 50%) must meet it in the same period",
        "params": {"window": 5, "total_mm": 25.0, "consec_mm": 1.0, "consec_days": 3, "search": ("05-01", "07-31"),
                   "cells_share": 0.5},
        "wording": "'A start of a five-day period (May, June, and July) with a total rainfall of 25 mm. or more and at "
                   "least 1 mm. rainfall for 3 consecutive days.' 'At least 7 stations or more than 50% of stations "
                   "monitored must satisfy criterion #1.' 'Prevailing winds should have westerly components "
                   "(190-280 deg) over the western Philippines from the surface up to the 850 hPa level.'",
        "source": "PAGASA, 'Amended Criteria for the Onset of Rainy Season', 113th National Climate Outlook Forum, "
                  "22 May 2019 (Internal Memorandum, Administrator V. B. Malano, 24 April 2019), "
                  "https://pubfiles.pagasa.dost.gov.ph/climps/climateforum/amended_criteria_onset.pdf ; declarations: "
                  "https://www.pagasa.dost.gov.ph/press-release/157 (2024), /181 (2025), "
                  "https://pagasa.dost.gov.ph/press-release/214 (2026)",
        "timestep": "daily", "variants": ["area_mean", "cells"],
        "dropped": ["the wind condition (westerly components surface to 850 hPa): not derivable from rainfall",
                    "the rule was written for Climate Type I (western Luzon) stations; Aurora is not type I"],
        "cells": "> 50% of the unit's (weighted) cells meet the 5-day condition for the same start day",
        "confidence": "high (PAGASA's own document)",
    },
    "tmd": {
        "country": "Thailand", "agency": "Thai Meteorological Department",
        "rule": "rain covering more than 60% of upper Thailand for 3 or more consecutive days, with the ~1.5 km wind "
                "turned south-westerly and the ~10 km wind easterly; onset = first of the 3 days",
        "params": {"share": 0.6, "days": 3, "wet_mm": 1.0,
                   "station": {"window": 5, "total_mm": 25.0, "heavy_mm": 5.0, "heavy_days": 3}},
        "wording": "'...บริเวณประเทศไทยตอนบน สภาพอากาศมีฝนตกชุกหนาแน่นครอบคลุมพื้นที่มากกว่าร้อยละ ๖๐ และต่อเนื่อง ๓ วันขึ้นไป "
                   "ประกอบกับลมชั้นบน...ที่ระดับความสูงประมาณ ๑.๕ กิโลเมตรได้เปลี่ยนทิศเป็นลมตะวันตกเฉียงใต้...ส่วนลมชั้นบนที่ระดับ"
                   "ความสูงประมาณ ๑๐ กิโลเมตร ได้เปลี่ยนทิศเป็นลมฝ่ายตะวันออก'",
        "source": "ประกาศกรมอุตุนิยมวิทยา เรื่อง การเริ่มต้นฤดูฝนของประเทศไทย พ.ศ. ๒๕๖๘ (15 May 2025), "
                  "https://www.tmd.go.th/media/climate/seasonal_announce/rainy_season_2025.jpg ; TMD press release 13 May "
                  "2025 ('เกณฑ์ทางอุตุนิยมวิทยา 3 องค์ประกอบ'); the station-level wet spell (5 days, 25 mm, >= 3 days > 5 mm) "
                  "only from excerpts of Moron et al. 2025, Int. J. Climatol. 45(9), https://doi.org/10.1002/joc.8884",
        "timestep": "daily", "variants": ["cells", "station_on_area_mean"],
        "dropped": ["both wind conditions: not derivable from rainfall",
                    "the rule is for upper Thailand as a whole; it is applied per unit",
                    "'rain' has no published threshold; >= 1 mm a day (the usual rain-day threshold) is this case's choice",
                    "no search start date is published; the northern window (1 March) is used"],
        "cells": "PRIMARY for TMD, the official wording: on each of >= 3 consecutive days, >= 60% of the unit's "
                 "(weighted) cells have >= 1 mm",
        "station_on_area_mean": "SECONDARY, lower confidence: the station wet spell reported by Moron et al. "
                                "(5-day total >= 25 mm including >= 3 days > 5 mm) on the unit's area mean",
        "confidence": "the three official components high; the station detail medium-low (journal excerpt only)",
    },
    "cambodia": {
        "country": "Cambodia", "agency": "Ministry of Water Resources and Meteorology, Department of Meteorology",
        "rule": None,
        "note": "no published objective onset rule was found (MOWRAM, its Department of Meteorology, Khmer Times "
                "coverage of its announcements, the RIMES/UNDP 'Proposed Climate Zone of Cambodia' 2020). ASMC and "
                "ASEANCOF state onsets without a definition. The Mekong River Commission's flood-season onset is "
                "hydrological (discharge above the long-term annual mean; MRC Annual Mekong Flood Report 2014, "
                "https://www.mrcmekong.org/wp-content/uploads/2024/08/Annual-Mekong-Flood-Report-2014.pdf) and 'never "
                "formally adopted' (MRC low-flow report 2019-2021). Tonle Sap units get the common rule only.",
    },
}
