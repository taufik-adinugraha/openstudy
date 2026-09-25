"""The agencies' own declared onset dates, with their sources (a data step for G-R1; compares nothing).

  PAGASA  the table "ONSET DATES OF RAINY SEASON (1961-2018)" in its amended-criteria deck
          (113th National Climate Outlook Forum, 22 May 2019), parsed from the PDF as downloaded
          (data/raw/agency/pagasa_amended_criteria_onset.pdf), plus its yearly declarations from
          2019, transcribed below from PAGASA's press releases and its own later statements.
  TMD     the Thai Meteorological Department's yearly announcements of the start of the rainy
          season (upper Thailand), transcribed from TMD's own pages or news that quote them.
  SRHMC   Viet Nam's Southern Regional Hydro-Meteorological Station (Dai KTTV khu vuc Nam Bo): its
          yearly declarations that Nam Bo has entered the rainy season, from news that quote it.
Found 2026-09-25/26 by web search and reading; no bot protection was bypassed and no account was
made. Every transcribed date carries the URL it was read at and the sentence that gives it. A
date is the declared START of the season; where a source gives only the day the declaration was
made, that is recorded as such (kind = 'declared_on'), and 'use' says whether G-R1 reads it.

Writes data/agency/agency_dates.parquet and agency_dates.json.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import subprocess

import pandas as pd

from config import DATA, RAW

OUT = DATA / "agency"
AGENCY_NAME = {"pagasa": "PAGASA (Philippine Atmospheric, Geophysical and Astronomical Services Administration)",
               "tmd": "Thai Meteorological Department (TMD)",
               "srhmc": "Southern Regional Hydro-Meteorological Center (SRHMC), Viet Nam"}
PDF = RAW / "agency" / "pagasa_amended_criteria_onset.pdf"
PAGASA_DECK = "https://pubfiles.pagasa.dost.gov.ph/climps/climateforum/amended_criteria_onset.pdf"
MONTHS = {"MAY": 5, "JUN": 6, "JUNE": 6, "JUL": 7, "JULY": 7, "APR": 4}

# PAGASA's yearly declarations after the table. PAGASA's releases say the rains of "the past five days" /
# "the past few days" confirm the onset and do not name a start date; its own later documents say the
# onset was "declared on" that day. Only 2025 names a period (28 May - 1 June). Per decision D6 the declared
# date is the first day of a named period, else the day PAGASA says the onset was declared.
PAGASA_DECL = [
    (2019, "2019-06-14", "declared_on", "2019-06-14",
     "Onset of the rainy season associated with the SW monsoon was officially declared on June 14.",
     "https://pubfiles.pagasa.dost.gov.ph/pagasaweb/files/climate/monthlyclimateassessment/ENAdvisory_6.pdf ; "
     "https://www.philstar.com/headlines/2019/06/15/1926632/its-official-rainy-season-here"),
    (2020, "2020-06-12", "declared_on", "2020-06-12",
     "The onset of the rainy season associated with the SW monsoon season was declared on June 12.",
     "https://www.pagasa.dost.gov.ph/press-release/71 ; https://pubfiles.pagasa.dost.gov.ph/pagasaweb/files/climate/"
     "monthlyclimateassessment/MCAO_June%202020_Final.pdf"),
    (2021, "2021-06-04", "declared_on", "2021-06-04",
     "The passage of Tropical Storm Dante and the occurrence of widespread rainfall monitored by PAGASA in the last "
     "five days for areas under Type I climate confirm the onset of the rainy season.",
     "https://www.pagasa.dost.gov.ph/press-release/87"),
    (2022, "2022-05-18", "declared_on", "2022-05-18",
     "the onset of the rainy season in areas under Climate Type I was officially declared on 18 May 2022.",
     "https://www.pagasa.dost.gov.ph/press-release/113 ; https://pubfiles.pagasa.dost.gov.ph/pagasaweb/files/climate/"
     "monthlyclimateassessment/LaNi%C3%B1aAdvisryNo9.pdf"),
    (2023, "2023-06-02", "declared_on", "2023-06-02",
     "The onset of the Southwest Monsoon (locally known as Habagat) was declared on 02 June 2023 after meeting the "
     "rainfall and wind pattern criteria used by PAGASA on the declaration of the rainy season",
     "https://www.pagasa.dost.gov.ph/press-release/138 ; https://pubfiles.pagasa.dost.gov.ph/pagasaweb/files/cad/"
     "Climate%20Bulletin%202023_v5.pdf"),
    (2024, "2024-05-29", "declared_on", "2024-05-29",
     "significant rainfall was observed that triggered the declaration of the onset of the rainy season over the "
     "western sections of Luzon and the Visayas last May 29",
     "https://www.pagasa.dost.gov.ph/press-release/157 ; https://pubfiles.pagasa.dost.gov.ph/pagasaweb/files/climate/"
     "monthlyclimateassessment/06042024_ENSO_Advisory12%20-%20Final_OS.pdf"),
    (2025, "2025-05-28", "period_start", "2025-06-02",
     "the onset of the rainy season commenced between May 28 and June 01, 2025 (pentad).",
     "https://www.pagasa.dost.gov.ph/press-release/181 ; https://pubfiles.pagasa.dost.gov.ph/pagasaweb/files/climate/"
     "monthlyclimateassessment/06042025__MCAO_OS.pdf"),
    (2026, "2026-06-04", "declared_on", "2026-06-04",
     "The onset of the rainy season was declared on June 04",
     "https://pagasa.dost.gov.ph/press-release/214 ; https://pubfiles.pagasa.dost.gov.ph/pagasaweb/files/climate/"
     "monthlyclimateassessment/ENSO%20Advisory2%20OS.pdf"),
]

# (year, declared start, kind, published, quote, url). Filled from the research notes of 2026-09-25/26.
TMD_DECL: list[tuple] = [
    (2005, '2005-05-12', 'declared_start', '2005-05-18', 'ฤดูฝนของประเทศไทยในปีนี้ได้เริ่มขึ้นแล้ว เมื่อวันที่ 12 พฤษภาคม 2548 (the south from 7 May)', 'https://web.archive.org/web/20061009101840/http://www.tmd.go.th/program/news_show.php?no=105'),
    (2006, '2006-05-05', 'declared_start', '2006-05-15', 'ฤดูฝนของประเทศไทยในปีนี้ได้เริ่มขึ้นแล้ว เมื่อวันที่ 5 พฤษภาคม 2549', 'https://web.archive.org/web/20061009102323/http://www.tmd.go.th/program/news/rainy_season06.pdf'),
    (2007, '2007-05-05', 'summary_start', '2007-06-07', 'ประเทศไทยเริ่มเข้าสู่ฤดูฝนตั้งแต่วันที่ 5 พ.ค. (TMD monthly and annual summaries; no announcement archived)', 'https://web.archive.org/web/20070705042947/http://www.tmd.go.th:80/climate/climate.php?FileID=4'),
    (2008, '2008-05-10', 'summary_start', '2009-03-11', 'ตั้งแต่วันที่ 10 พ.ค. เป็นต้นไป… ได้เริ่มเข้าสู่ฤดูฝน (TMD annual summary; implied)', 'https://web.archive.org/web/20091229012030/http://www.tmd.go.th:80/programs/uploads/yearlySummary/anual2551.pdf'),
    (2009, '2009-05-09', 'summary_start', '2009-06-24', 'ตั้งแต่วันที่ 9 พ.ค. เป็นต้นไป… ซึ่งถือเป็นการเข้าสู่ฤดูฝนของประเทศไทยในปีนี้ (TMD monthly summary; implied)', 'https://web.archive.org/web/20090627204533/http://www.tmd.go.th:80/climate/climate.php?FileID=4'),
    (2010, '2010-05-21', 'summary_start', '2010-06-24', "เริ่มต้นเข้าสู่ฤดูฝนของประเทศไทยเมื่อวันที่ 21 (TMD monthly summary; annual: 'From the beginning of rainy season on May 21')", 'https://web.archive.org/web/20100626044304/http://www.tmd.go.th:80/climate/climate.php?FileID=4'),
    (2011, '2011-05-06', 'declared_start', '2011-05-10', 'ฤดูฝนของประเทศไทยได้เริ่มขึ้นตั้งแต่วันที่ 6 พฤษภาคม 2554', 'https://web.archive.org/web/20201027185506/https://www.tmd.go.th/programs/uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2554.pdf'),
    (2012, '2012-05-05', 'declared_start', '2012-05-11', 'ฤดูฝนของประเทศไทยในปีนี้ได้เริ่มขึ้นแล้ว เมื่อวันที่ 5 พฤษภาคม 2555', 'https://web.archive.org/web/20121017211744/http://www.tmd.go.th/programs/uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2555.pdf'),
    (2013, '2013-05-18', 'declared_start', '2013-05-21', '…ได้เริ่มขึ้นแล้ว เมื่อวันที่ 18 พฤษภาคม 2556', 'https://web.archive.org/web/20130916114412/http://www.tmd.go.th/programs/uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2556.pdf'),
    (2014, '2014-05-27', 'declared_start', '2014-06-02', "…ได้เริ่มขึ้นแล้ว เมื่อวันที่ 27 พฤษภาคม 2557 (the south from 10 May; file named 'revised')", 'https://web.archive.org/web/20140625052505/http://www.tmd.go.th/programs/uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝนปรับใหม่-2557.pdf'),
    (2015, '2015-05-22', 'declared_start', '2015-05-25', '…ได้เริ่มขึ้นแล้ว เมื่อวันที่ 22 พฤษภาคม พ.ศ.2558', 'https://web.archive.org/web/20150907230104/http://www.tmd.go.th/programs//uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2558-up.pdf'),
    (2016, '2016-05-18', 'declared_start', '2016-05-21', '…ได้เริ่มขึ้นแล้ว เมื่อวันที่ 18 พฤษภาคม พ.ศ.2559', 'https://web.archive.org/web/20160528080801/http://www.tmd.go.th:80/programs/uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2559.pdf'),
    (2017, '2017-05-16', 'declared_start', '2017-05-16', '…ได้เริ่มขึ้นแล้ว เมื่อวันที่ 16 พฤษภาคม พ.ศ.2560', 'https://web.archive.org/web/20170627025015/https://www.tmd.go.th/programs//uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2560.pdf'),
    (2018, '2018-05-26', 'declared_start', '2018-05-28', '…ได้เริ่มขึ้นแล้ว เมื่อวันที่ ๒๖ พฤษภาคม พ.ศ.๒๕๖๑', 'https://web.archive.org/web/20200925171909/https://www.tmd.go.th/programs/uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2561.pdf'),
    (2019, '2019-05-20', 'advance_announcement', '2019-05-17', 'กรมอุตุนิยมวิทยา ประกาศการเริ่มต้นฤดูฝนของไทยจะเริ่มขึ้นในวันที่ 20 พ.ค. 62 (annual summary: เริ่มต้นเมื่อวันที่ 20 พฤษภาคม 2562)', 'https://www.thairath.co.th/news/local/1569921 ; https://www.tmd.go.th/media/climate-yearly/yearly_2562_th.pdf'),
    (2020, '2020-05-18', 'declared_start', '2020-05-18', 'ฤดูฝนของประเทศไทยในปีนี้เริ่มต้นตั้งแต่วันที่ ๑๘ พฤษภาคม พ.ศ.๒๕๖๓', 'https://web.archive.org/web/20200520035527/https://www.tmd.go.th/programs//uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2563.pdf'),
    (2021, '2021-05-15', 'advance_announcement', '2021-05-12', 'ประเทศไทยคาดว่าจะ… เริ่มต้นเข้าสู่ฤดูฝน ในวันที่ ๑๕ พฤษภาคม ๒๕๖๔ (issued in advance; the May summary confirms)', 'https://web.archive.org/web/20210711114909/https://www.tmd.go.th/programs//uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2564.pdf'),
    (2022, '2022-05-13', 'advance_announcement', '2022-05-11', 'ประเทศไทยคาดว่าจะ… เริ่มต้นเข้าสู่ฤดูฝน ในวันที่ ๑๓ พฤษภาคม ๒๕๖๕ (issued in advance; the annual summary confirms)', 'https://web.archive.org/web/20220511082741/https://www.tmd.go.th/programs//uploads/weatherclimate/ประกาศเริ่มต้นฤดูฝน2565.pdf'),
    (2023, '2023-05-22', 'advance_announcement', '2023-05-19', 'ประเทศไทยจะสิ้นสุดฤดูร้อนและเริ่มต้นเข้าสู่ฤดูฝน ในวันที่ 22 พฤษภาคม 2566 (issued in advance; the annual summary confirms)', 'https://www.tmd.go.th/warning-and-events/special-events/ประกาศ-การเรมตนฤดฝนของประเทศไทย-พ-ศ-2566'),
    (2024, '2024-05-20', 'declared_start', '2024-05-21', 'ประเทศไทยได้สิ้นสุดฤดูร้อนและเริ่มต้นเข้าสู่ฤดูฝนแล้ว เมื่อวันที่ 20 พฤษภาคม 2567', 'https://www.tmd.go.th/warning-and-events/special-events/ประกาศเรมตนฤดฝน-ป-พ-ศ-2567'),
    (2025, '2025-05-15', 'declared_start', '2025-05-15', 'ประเทศไทยได้สิ้นสุดฤดูร้อนและเริ่มต้นเข้าสู่ฤดูฝน ในวันที่ ๑๕ พฤษภาคม ๒๕๖๘', 'https://www.tmd.go.th/media/climate/seasonal_announce/rainy_season_2025.jpg'),
    (2026, '2026-05-15', 'declared_start', '2026-05-14', 'ฤดูฝนของประเทศไทยในปีนี้ เริ่มต้นตั้งแต่วันที่ ๑๕ พฤษภาคม พ.ศ. ๒๕๖๙', 'https://www.tmd.go.th/media/climate/seasonal_announce/rainy_season_2026.png'),
]
TMD_NOT_FOUND = ("1981-2004: no TMD declaration found online (TMD's archived site starts about 2000-2002; 2003 and 2004 "
                 "hold forecasts only). 2008 and 2009 are implied by TMD's summaries ('from X onward... entered the rainy season').")

# Viet Nam's southern station applies its criteria gauge by gauge and rarely states one date for Nam Bo.
# Rows that declare the season for Nam Bo as a whole, or for Tay Nam Bo (the Mekong Delta itself), are read
# by G-R1 (decision D17 in checks.py); statements for Ho Chi Minh City alone, single districts or single
# gauges are recorded and not read. Where no day is named, the day of the statement is used (D6).
SRHMC_DECL = [
    # (year, date, kind, published, area, use, quote, url)
    (2007, "2007-05-07", "declared_on", "2007-05-08", "Nam Bo (most provinces)", True,
     "đợt mưa này đã mở đầu cho mùa mưa ở Nam bộ (announced 7 May, on the rain of 'ba ngày qua')",
     "https://tuoitre.vn/nam-bo-vao-mua-mua-200174.htm ; https://www.sggp.org.vn/nam-bo-vao-mua-mua-post139233.html"),
    (2008, "2008-04-30", "declared_on", "2008-05-01", "Nam Bo", True,
     "mùa mưa ở Nam Bộ đã chính thức bắt đầu (announced 30 April, on the rain of '2 ngày qua')",
     "https://thanhnien.vn/nam-bo-chinh-thuc-vao-mua-mua-185204197.htm"),
    (2010, "2010-05-22", "declared_on", "2010-05-23", "Nam Bo (not yet all of it)", True,
     "Nam Bộ đã bắt đầu vào mùa mưa… muộn hơn so với trung bình nhiều năm từ 15 - 20 ngày (said 'chiều qua', the "
     "afternoon before the article's 00:23, 23 May stamp: 22 May; corrected 2026-09-26)",
     "https://thanhnien.vn/nam-bo-vao-mua-mua-185355534.htm"),
    (2011, "2011-05-12", "period_start", "2011-05-13", "Nam Bo (all provinces)", True,
     "Trong hai ngày 12 và 13.5, đồng loạt các tỉnh Nam Bộ đã đón những cơn mưa lớn… có thể xác nhận toàn Nam Bộ "
     "đã chính thức bước vào mùa mưa", "https://thanhnien.vn/nam-bo-vao-mua-mua-185364730.htm"),
    (2012, "2012-05-07", "declared_on", "2012-05-07", "Nam Bo", True,
     "Nam bộ đã chính thức bước vào mùa mưa ('mới bắt đầu được vài ngày')",
     "https://dantri.com.vn/thoi-su/nam-bo-buoc-vao-mua-mua-1336757246.htm"),
    (2014, "2014-05-20", "declared_on", "2014-05-20", "Nam Bo", True, "Nam bộ đang bước vào mùa mưa",
     "https://thanhnien.vn/nam-bo-buoc-vao-mua-mua-bac-bo-nang-nong-18576263.htm"),
    (2015, "2015-05-25", "forecast", "2015-05-25", "Tay Nam Bo (the Mekong Delta)", False,
     "miền Tây Nam bộ chỉ thực sự bước vào mùa mưa từ tuần này (từ thứ hai 25-5) (a forecast for the coming week, "
     "given in a weekend interview; forecasts are not counted; corrected 2026-09-26)",
     "https://www.sggp.org.vn/mua-mua-bao-nam-2015-el-nino-khong-che-mua-mua-nam-bo-post143027.html"),
    (2020, "2020-05-20", "declared_on", "2020-05-20", "Ho Chi Minh City only", False,
     "Riêng TP.HCM đã chính thức bước vào mùa mưa",
     "https://thanhnien.vn/tphcm-nam-bo-nang-nong-ngay-mua-mua-la-thoi-tiet-bat-thuong-185957284.htm"),
    (2021, "2021-04-22", "declared_on", "2021-04-22", "Ho Chi Minh City only", False, "TP.HCM đã bước vào mùa mưa",
     "https://thanhnien.vn/tphcm-da-vao-mua-mua-du-bao-thuong-xuat-hien-mua-vao-chieu-toi-1851059766.htm"),
    (2022, "2022-04-12", "period_start", "2022-04-14", "Ho Chi Minh City gauge only", False,
     "Ngày bắt đầu mùa mưa năm 2022, 2023 và TBNN (chart: TPHCM 12-Apr)",
     "https://thanhnien.vn/mua-mua-o-tphcm-nam-bo-keo-dai-den-khi-nao-185231008163145403.htm"),
    (2024, "2024-05-05", "period_start", "2024-05-23", "two Ho Chi Minh City districts only", False,
     "TP.Thủ Đức và Bình Chánh là 2 nơi bắt đầu mùa mưa sớm nhất ở TP.HCM từ ngày 5.5",
     "https://thanhnien.vn/cac-quan-huyen-o-tphcm-mua-khac-nhau-co-bat-thuong-185240523112100721.htm"),
    (2025, "2025-04-22", "period_start", "2025-05-11", "single gauges only (earliest: Giong Rieng, Kien Giang)", False,
     "An Ninh KV3 - Kiên Giang (27-4), Trần Văn Thời - Cà Mau (2-5), Bình Long - Bình Phước (26-4), Giồng Riềng - "
     "Kiên Giang (22-4)", "https://tuoitre.vn/du-bao-mua-mua-o-nam-bo-khac-thuong-moi-nam-20250511075634092.htm"),
]
# 2026: three statements by the station's deputy director that conflict (recorded, not counted; 2026 is
# outside G-R1's span in any case)
SRHMC_2026 = [
    ("2026-05-05", "2026-05-05", "Như vậy đến hiện tại, Nam Bộ đã chính thức bước vào mùa mưa",
     "https://tuoitre.vn/plo/mua-mua-nam-bo-2026-khac-biet-gi-so-voi-moi-nam-post907138.html"),
    ("2026-05-13", "2026-05-13", "TPHCM và các tỉnh miền Tây… vẫn chưa chính thức vào mùa mưa (not yet; onset expected 16-20 May)",
     "https://tuoitre.vn/nld/thoi-diem-tphcm-va-nam-bo-cham-dut-nang-nong-gay-gat-chinh-thuc-buoc-vao-mua-mua-196260513093102944.htm"),
    ("2026-05-22", "2026-05-22", "hiện tại Nam bộ đã chính thức bước vào mùa mưa… nhiều nơi ghi nhận những trận mưa lớn từ ngày 15.5",
     "https://thanhnien.vn/vao-mua-mua-sao-nam-bo-van-nang-nong-185260521213841857.htm"),
]
SRHMC_NOT_FOUND = ("1981-2006: no station declaration online; 2009, 2013, 2016-2019: forecasts or unattributed "
                   "columns only; 2023: a range ('hầu hết tập trung trong tuần đầu tháng 5'), no day; 2026: three "
                   "conflicting statements (5, 13 and 22 May)")


def pagasa_table() -> list[dict]:
    text = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True, check=True).stdout
    block = text[text.index("ONSET DATES OF RAINY SEASON (1961-2018)"):]
    pat = re.compile(r"\b(19[6-9]\d|20[01]\d)\s+([A-Za-z]{3,5})\s*(\d{1,2})\s*-\s*((?:[A-Za-z]{3,5}\s*)?\d{1,2}"
                     r"(?:\s*[A-Za-z]{3,4})?)\s+(\d{2})\s+(NORMAL|EARLY|DELAYED)")
    rows = []
    for m in pat.finditer(block):
        y, mon, d0, rest, pentad, cls = m.groups()
        start = dt.date(int(y), MONTHS[mon.upper()], int(d0))
        note = ("PAGASA's table prints 'May 3-7' with pentad 27, which is 11-15 May; the printed date is used"
                if int(y) == 2009 else None)
        rows.append({"agency": "pagasa", "year": int(y), "declared": start, "kind": "table_period_start",
                     "published": "2019-05-22", "printed": f"{mon} {d0}-{rest}".strip(), "pentad": int(pentad),
                     "class": cls, "quote": m.group(0).strip(), "source_url": PAGASA_DECK, "note": note})
    years = [r["year"] for r in rows]
    if sorted(years) != list(range(1961, 2019)):
        raise SystemExit(f"PAGASA table parse: {len(rows)} rows, years {sorted(set(range(1961, 2019)) - set(years))} "
                         "missing or duplicated")
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = pagasa_table()
    for agency, lst in (("pagasa", PAGASA_DECL), ("tmd", TMD_DECL)):
        for y, d, kind, pub, quote, url in lst:
            rows.append({"agency": agency, "year": y, "declared": dt.date.fromisoformat(d), "kind": kind,
                         "published": pub, "quote": quote, "source_url": url, "area": None, "use": True})
    for y, d, kind, pub, area, use, quote, url in SRHMC_DECL:
        rows.append({"agency": "srhmc", "year": y, "declared": dt.date.fromisoformat(d), "kind": kind,
                     "published": pub, "quote": quote, "source_url": url, "area": area, "use": use})
    for d26, pub, quote, url in SRHMC_2026:
        rows.append({"agency": "srhmc", "year": 2026, "declared": dt.date.fromisoformat(d26), "kind": "statement",
                     "published": pub, "quote": quote, "source_url": url, "area": "Nam Bo", "use": False,
                     "note": "one of three conflicting statements in 2026"})
    for r in rows:
        r.setdefault("use", True)
        r.setdefault("area", None)
        r.setdefault("note", None)
    d = pd.DataFrame(rows)
    d = d.sort_values(["agency", "year"]).reset_index(drop=True)
    dup = d[d["use"] & d.duplicated(["agency", "year", "use"], keep=False)]
    d["agency_name"] = d["agency"].map(AGENCY_NAME)
    if len(dup):
        raise SystemExit(f"two dates for one agency-year: {dup[['agency', 'year']].values.tolist()}")
    d.to_parquet(OUT / "agency_dates.parquet", index=False)
    summ = {a: {"rows": int(len(g)), "read": int(g["use"].sum()),
                "read_in_1981_2025": int((g["use"] & g["year"].between(1981, 2025)).sum()),
                "span": [int(g["year"].min()), int(g["year"].max())]} for a, g in d.groupby("agency")}
    summ["srhmc"]["not_found"] = SRHMC_NOT_FOUND
    summ["tmd"]["not_found"] = TMD_NOT_FOUND
    (OUT / "agency_dates.json").write_text(json.dumps({"agencies": summ, "rows": json.loads(d.to_json(
        orient="records", date_format="iso", force_ascii=False))}, indent=1, ensure_ascii=False))
    print(f"  {summ}")


if __name__ == "__main__":
    main()
