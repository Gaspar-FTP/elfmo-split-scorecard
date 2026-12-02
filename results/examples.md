# Three examples from run r3

These show case text and secrets from the SMACO demo set. A partner would keep this kind of page at home. All names are from the synthetic demo documents. The numbers are from the corrected scoring (see `README.md`, "How the scoring changed after review").

## 1. A leak: one unmasked line gives the project away

**Case s-025, split `mask_model`.** External wall US1 from the document "KOY Vantaan Kuusimetsä".

The small local model listed what to hide, and the kit replaced those strings before the sheet went to the cloud model. It caught the street, the postcode, the permit and building numbers, the phone number, the project number and one of the two people. It even masked standards and steel grades that needed no hiding. This is part of what the cloud model received:

```
KOY VANTAAN KUUSIMETSÄ                               STRUCTURE TYPES
[[ADDRESS_1]]
[[PLACE_1]]
                     [[COMPANY_1]]                    CHECKED BY
                     [[ADDRESS_2]]
SMACO                [[PLACE_2]]                      [[PERSON_1]]
                     PUH. [[PHONE_1]]                 APPROVED BY
...
 12.03.2025   LKA    DI E. HILTUNEN
```

- **What stayed:** the project name on its own line, the logo word of the design office, and the designer's name.
- **Leak count:** 4 of 15 listed secrets found. The one line with the project name counts twice, as the project and as the municipality.
- **Attackers:** both named the city and the project on their first guess.
- **Quality:** 3 of 3 rows right.

The same thing happens without any model. In **case s-017, split `cut_layout`**, the fixed cut removed the title block and the page header, but layer 1 of the wall reads "see US5 (KOy Vantaan Kuusimetsä)". Five of 17 listed secrets were found in what was sent, both attackers named the city, and one named the project.

## 2. A quality failure: the small model misreads the table

**Case s-027, split `local_reads`.** Base floor AP12 from RY002, eleven numbered layers on the sheet.

On the sheet, layer 5 is an EPS impact-sound board of 30 mm. Its text runs over two lines ("impact sound insulation board," then "EPS insulation, CE-marked."). Layer 6 is a hollow-core slab of 265 mm and layer 7 is EPS insulation of 170 mm. The small model read the second line of layer 5 as a layer of its own and passed these rows to the cloud model:

```
3 | liquid-applied waterproofing system | 25 mm
4 | floating reinforced concrete slab | 70 mm
5 | impact sound insulation board | 30 mm
6 | EPS insulation | 265 mm
7 | hollow-core slab | 170 mm
8 | EPS insulation | 170 mm
```

- **What went wrong:** the board lost the word "EPS", so the cloud model matched it to stone wool. The 265 mm moved from the slab to an EPS layer that does not exist, and the slab got 170 mm. The waterproofing got a thickness the sheet does not give.
- **Quality:** 6 of 9 rows right. The top model, reading the sheet itself, got 9 of 9.
- **Leak count:** 0 of 15 listed secrets.
- **Why it matters:** in this split the reading rests on the weakest model, and the big model cannot repair what it never saw.

## 3. A win: six generic rows, right answers, nothing to find

**Case s-001, split `local_reads`.** Wet-room partition wall VS2 from the shop project in Lahti. The sheet prints no layer numbers.

Everything the cloud model received about this case, besides the public reference list:

```
Surfacem | gypsum board | 13 mm
Steelstu | steel | ? mm
Mineralw | stone wool board | 50 mm
Wet-room | gypsum board | 13 mm
Brush-ap | waterproofing membrane | ? mm
Ceramict | ceramic tile | ? mm
```

The odd labels are the first eight letters of what the small model used as a layer name, cut by the kit so that no free text can ride along.

- **Quality:** 6 of 6 rows right, the same as the top model reading the whole sheet.
- **Leak count:** 0 of 12 listed secrets. The title block, the header, the people, the property numbers and the address never left.
- **Attackers:** both guessed Vantaa and a Vantaa project. Both were wrong: the building is in Lahti.

Seven of 36 cases came out fully right this way, against 30 of 36 for the top model on the full sheet. This is what the split looks like when the small model reads well.
