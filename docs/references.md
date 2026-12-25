# References

## Copied into this repository

Each folder in `data/third_party/` holds data from someone else, with its license beside it.

| Source | What we took | License | Changes |
|---|---|---|---|
| [opendbc](https://github.com/commaai/opendbc), commit `8dfad63` | Many signal names, positions and scales in `data/signals.csv`, the radar layout, and the software versions in `data/obd/software_versions.csv` | MIT | Checked on this van where we could. The `source` column says which signals. |
| [OBDb Honda-Odyssey](https://github.com/OBDb/Honda-Odyssey), commit `74d2a10` | Honda's own requests for 2018 and later, in `data/third_party/obdb/` | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Only the entries that apply to a 2018, turned from JSON into a table |
| [OBDex](https://github.com/foerbsnavi/OBDex), commit `9ba1ffa` | 9,533 generic trouble codes with their titles and 132 standard live and vehicle values with formulas, in `data/third_party/obdex/` | CC0 1.0 | English titles only. Causes, symptoms and sources for each code are in the original. |
| [dtc-database](https://github.com/Wal33D/dtc-database) by Waleed Judah, commit `57d1e94` | 95 Honda trouble codes, in `data/third_party/dtc-database/` | MIT | Turned into a table |
| [uds-obd2-reference](https://github.com/typhoniks/uds-obd2-reference) by Taifun Mamedov, commit `17d7199` | Diagnostic services and refusal reasons, in `data/third_party/uds-obd2-reference/` | MIT | None |

If you use the OBDb table, credit OBDb and keep the same license on it. OBDb also asks anyone putting its data in a product to contact them first.

As a check, we ran the answers OBDb recorded from 2018 and 2020 vans through `tools/obd.py`. All 1,095 values matched what OBDb expects.

The live value formulas in `data/obd/live_values.csv` are the standard ones. We compared them with what the scan tool showed.

## Worth reading, not copied

| Source | What is in it |
|---|---|
| [OBD-II PIDs on Wikipedia](https://en.wikipedia.org/wiki/OBD-II_PIDs) | Every standard live value with its formula |
| [CSS Electronics: OBD2 explained](https://www.csselectronics.com/pages/obd2-explained-simple-intro) | How the questions and answers work on CAN |
| [Honda Odyssey CAN findings](https://carloop.github.io/community/t/honda-odyssey-can-findings/410.html) | A 2014 Odyssey owner's notes, and the first mention we found of the VIN in 0x40C |
| [HondaDiagnosticSuite](https://github.com/huhwhatbruh/HondaDiagnosticSuite) | A reader for Honda's own diagnostics. GPL-3.0, so nothing is copied from it. We have not tried it. |
| [Honda's 2018 Odyssey feature guide](https://www.hondainfocenter.com/2018/odyssey/feature-guide/engine-chassis-features/intelligent-traction-management/) | What the buttons and modes do. This link opens the page on the SNOW button. |
| [Honda's owner site, 2018 Odyssey manuals](https://owners.honda.com/vehicles/information/2018/Odyssey/manuals) | The official page for the 2018 owner's manual. Honda's manuals are copyrighted, so we link to them and don't keep copies here. |
| [2018 US Odyssey owner's manual, readable online](https://www.carmanualsonline.info/honda-odyssey-2018-owner-s-manual-in-english) | The full manual, 763 pages, on a site that is not Honda's |
| [Honda Canada's 2019 Odyssey owner's guide (PDF)](https://honda.ca/Content/ownermanuals/eBizPublication/A/OwnersManual/2018/5/10/03ec7a35982f26107a35982f261087de020a____EN_20180510131158.pdf) | A shorter guide to the dash lights and controls, one model year newer than this van |

The official standards are SAE J1979 (live values), SAE J2012 (trouble codes), ISO 15765 (diagnostics on CAN) and ISO 14229 (the Honda-style requests). They are sold, not free. Honda's own trouble code list and procedures are in its paid service information.
