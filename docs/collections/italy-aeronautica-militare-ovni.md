# Italy's Air Force OVNI files (Aeronautica Militare, Reparto Generale Sicurezza)

This is a collection (`col-italy-aeronautica-militare-ovni`): the case lists of unidentified flying objects ("Oggetti Volanti Non Identificati", O.V.N.I.) that the Italian Air Force publishes on its website, 1972 to 2026. Being in the collection is not a finding about a case. The remark the Air Force prints under each case ("RISCONTRI"), whether it says the case was catalogued as an OVNI or names a likely cause, is kept as an attributed analysis, never as the record's verdict. Ingest method: source datasheet `italy` (`data/sources/italy.yaml`).

## 1. What is in it

The Air Force's OVNI page links 31 PDFs and a reporting form, all under `https://www.aeronautica.difesa.it/wp-content/uploads/`. The live site did not answer from outside Italy when this survey was made (connections timed out), so every file was read in the Wayback Machine's raw copy (`https://web.archive.org/web/2026id_/<address>`), which is the same file. The files carry no archive reference beyond their file name. All are born-digital tables made in Word (no scans), in Italian, one table ("scheda") per case with the same columns: number in the month, place and date, local time, shape, colour, speed, direction of motion, height, weather, who reported it, and the remark. Pages that are not cases are title pages, month-by-month count tables, an end page ("FINE REGISTRAZIONE") and, in a few later files, pages of photographs. Counts below are of the cases visible on the page images; the text layer was used only to find them.

| File (record) | Address (after `/wp-content/uploads/`) | Years | PDF pages | Cases | Kind of page | Share of case pages |
|---|---|---|---|---|---|---|
| Archive 1972-1990 (`doc-am-ovni-archivio-1972-1990`) | `2023/05/Archivio_OVNI_periodo1972-1990.pdf` | 1972-1990 | 227 | 208 | one case per page; 19 year title pages (images, no text layer) | 92% |
| Archive 1991-2000 (`doc-am-ovni-archivio-1991-2000`) | `2023/05/Archivio_OVNI_periodo1991-2000.pdf` | 1991-2000 | 122 | 112 | one case per page; 10 year title pages | 92% |
| Statistics 1972-1990 (`doc-am-ovni-statistiche-1972-1990`) | `2023/05/INT.Dperiodo1972-1990.pdf` | 1972-1990 | 3 | 0 | bar chart by year, table by region and year (total 208) | 0% |
| Statistics 1991-2000 (`doc-am-ovni-statistiche-1991-2000`) | `2023/05/INT.Dperiodo1991-2000.pdf` | 1991-2000 | 3 | 0 | pie chart by region, bar chart and table by year (total 112) | 0% |
| 2001 (`doc-am-ovni-2001`) | `2022/11/Avvistamenti_2001.pdf` | 2001 | 10 | 12 | title, month table, 1-2 cases per page | 80% |
| 2002 (`doc-am-ovni-2002`) | `2022/11/Avvistamenti_2002.pdf` | 2002 | 6 | 6 | same layout | 70% |
| 2003 (`doc-am-ovni-2003`) | `2022/11/Avvistamenti_2003.pdf` | 2003 | 6 | 5 | same | 65% |
| 2004 (`doc-am-ovni-2004`) | `2022/11/Avvistamenti_2004.pdf` | 2004 | 4 | 2 | same | 50% |
| 2005 (`doc-am-ovni-2005`) | `2022/11/Avvistamenti_2005.pdf` | 2005 | 5 | 4 | same | 60% |
| 2006 (`doc-am-ovni-2006`) | `2022/11/Avvistamenti_2006.pdf` | 2006 | 4 | 3 | same | 50% |
| 2007 (`doc-am-ovni-2007`) | `2022/11/Avvistamenti_2007.pdf` | 2007 | 5 | 3 | same | 60% |
| 2008 (`doc-am-ovni-2008`) | `2024/10/Avvistamenti_2008_.pdf` | 2008 | 10 | 9 | same, plus one page of two photographs (p. 4) | 70% |
| 2008, first version (`doc-am-ovni-2008-first-version`) | `2022/11/Avvistamenti_2008.pdf` | 2008 | 9 | 9 | the same cases without the photo page; replaced in October 2024 | (not read) |
| 2009 (`doc-am-ovni-2009`) | `2022/11/Avvistamenti_2009.pdf` | 2009 | 14 | 12 | one case per page | 85% |
| 2010 (`doc-am-ovni-2010`) | `2022/11/OVNI-2010.pdf` | 2010 | 30 | 27 | one case per page; hidden text of other cases in the text layer | 90% |
| 2011 (`doc-am-ovni-2011`) | `2022/11/OVNI-2011.pdf` | 2011 | 20 | 17 | same, hidden text | 85% |
| 2012 (`doc-am-ovni-2012`) | `2022/11/OVNI-2012.pdf` | 2012 | 13 | 10 | same, hidden text | 75% |
| 2013 (`doc-am-ovni-2013`) | `2022/11/OVNI-2013.pdf` | 2013 | 10 | 7 | same, hidden text | 70% |
| 2014 (`doc-am-ovni-2014`) | `2022/11/OVNI-2014.pdf` | 2014 | 11 | 8 | one case per page | 75% |
| 2015 (`doc-am-ovni-2015`) | `2022/11/OVNI-2015.pdf` | 2015 | 4 | 2 | same | 50% |
| 2016 (`doc-am-ovni-2016`) | `2022/11/OVNI-2016.pdf` | 2016 | 6 | 4 | same | 65% |
| 2017 (`doc-am-ovni-2017`) | `2022/11/OVNI-2017.pdf` | 2017 | 2 | 0 | title and a month table: "NESSUNA SEGNALAZIONE" every month | 0% |
| 2018 (`doc-am-ovni-2018`) | `2022/11/OVNI2018.pdf` | 2018 | 7 | 5 | one case per page | 70% |
| 2019 (`doc-am-ovni-2019`) | `2022/11/OVNI_2019_202001.pdf` | 2019 | 7 | 6 | same | 85% |
| 2020 (`doc-am-ovni-2020`) | `2022/11/ALLEGATO-D.pdf` | 2020 | 3 | 2 | same | 65% |
| 2021 (`doc-am-ovni-2021`) | `2022/11/OVNI_202112.pdf` | 2021 | 12 | 11 | same | 90% |
| 2022 (`doc-am-ovni-2022`) | `2023/07/INTERCALARE-SEGNALAZIONI-2022_-DICEMBRE.pdf` | 2022 | 13 | 12 | same | 90% |
| 2023 (`doc-am-ovni-2023`) | `2024/03/AVVISTAMENTI_OVNI_LAST-2023-1.pdf` | 2023 | 4 | 3 | same | 75% |
| 2024 (`doc-am-ovni-2024`) | `2025/02/OVNI_AVVISTAMENTI_022024.pdf` | 2024 | 5 | 4 | same | 80% |
| 2025 (`doc-am-ovni-2025`) | `2026/01/AVVISTAMENTI-2025.pdf` | 2025 | 5 | 4 | same | 80% |
| 2026 (`doc-am-ovni-2026`) | `2026/10/AVVISTAMENTO-2026.pdf` | 2026 (to May) | 4 | 3 | same | 75% |
| 2026, June version (`doc-am-ovni-2026-06-version`) | `2026/06/OVNI_AVVISTAMENTI_202606.pdf` | 2026 (April-May) | 3 | 2 | earlier state of the 2026 list; no longer linked | (not read) |
| Reporting form (`doc-am-ovni-modulo`) | `2022/11/ModuloUFO.pdf` | form in use 2015 on | 5 | 0 | "Relazione su avvistamento di oggetto volante non identificato", to be handed to the Carabinieri | 0% |

Total: about 501 cases (208 + 112 + 181 in the yearly lists), against "445+" in an earlier count.
