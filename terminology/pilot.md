# Hebrew astronomical terms: bar Ḥiyya and Maimonides (pilot)

**Question.** Did Maimonides know Abraham bar Ḥiyya's Hebrew astronomy? Maimonides wrote the *Mishneh Torah* in Hebrew himself, so its technical vocabulary is his own choice. If he had read bar Ḥiyya, some of bar Ḥiyya's distinctive coinages should show up in it.

**Method.** For each concept, the table gives al-Battānī's Arabic term (the common source language), bar Ḥiyya's Hebrew, and Maimonides' Hebrew. Each Hebrew term is classed as:
- **I**, inherited: a word already in biblical or rabbinic Hebrew;
- **C**, calque: a literal rendering of the Arabic, which any Arabic reader might arrive at independently;
- **D**, distinctive: a choice that is not the obvious rendering.

Agreement on an I or C term proves nothing. Agreement on a D term is evidence of contact. A distinctive term of bar Ḥiyya's that is missing where Maimonides needed a word for the same thing is evidence against borrowing.

**Status.** This is a pilot of 17 concepts. Ibn Ezra's column is still empty because no digital text of his astronomical works was reachable from here. Five computational terms are not yet filled for bar Ḥiyya; see "Still to fill" below.

## Sources

- **Al-Battānī:** the Arabic in `text/` (Nallino's edition). Counts are of the normalised Arabic text, all chapters.
- **Bar Ḥiyya:** *Ṣurat ha-Areṣ*, Basel 1546 (Hebrew with Latin by Oswald Schreckenfuchs and notes by Sebastian Münster). The Bayerische Staatsbibliothek copy, 4 A.hebr. 212 m, `bsb10151051`, read from the page images. References are "SH p. *n*", the printed page number, with the BSB image number in brackets. The pages read so far are pp. 16, 45, 61, 62, 68, 72, 79 and 96–100.
- **Maimonides:** *Mishneh Torah*, *Hilkhot Qiddush ha-Ḥodesh* (QH) and *Hilkhot Yesodei ha-Torah* (YT), Wikisource text (CC-BY-SA) as exported by Sefaria. YT is taken from the `mendelcyprys/Rambam` repository's `sources/hebrew/`. References are chapter:halakhah.

## The table

| # | Concept | Al-Battānī (Arabic) | Bar Ḥiyya, *Ṣurat ha-Areṣ* | Maimonides, *Mishneh Torah* | Class | Result |
|---|---|---|---|---|---|---|
| 1 | degree | جزء "part" (798×), درجة "step" (447×) | מעלה, מעלות (SH pp. 45, 100) | מעלה, מעלות (QH 11:7) | C (*daraja* = step) | agree; not diagnostic |
| 2 | minute (1/60°) | دقيقة (352×) | **שברי מעלה** "fractions of a degree": "י״ג מעלות וכגון ד׳ שברי מעלה" (SH p. 100 [0257]) | **חלקים**; seconds שניות, thirds שלישיות (QH 11:7) | BH: D; M: I (the rabbinic *ḥalaqim*) + C | **differ** |
| 3 | celestial sphere | فلك | **כדור**, "כדור שבתי", "כדור הלבנה" (SH p. 62 [0295], misprinted 42); the heavens are רקיעים (p. 61 [0296]) | **גלגל**: "תשעה גלגלים" (YT 3:1); כדור only in "עגולין ככדור", "round like a ball" (YT 3:4) | BH: D; M: I | **differ** |
| 4 | circle | دائرة | **אופן** "wheel": האופן הנוטה, האופן היוצא, אופן המזלות (SH pp. 96–99); also עגולה (p. 97) | עגולה (QH 16:1, 19:2); **אופן never** (QH, YT) | BH: D | **differ** |
| 5 | ecliptic | فلك البروج (161×), دائرة البروج (16×) | אופן המזלות, "קטבי אופן המזלות" (SH p. 96 [0261]); the ninth sphere is רקיע המזלות (p. 61) | גלגל המזלות (QH 11:14–15); also "העגולה … שבה מהלך השמש" (19:2) | C | same pattern, different noun; not diagnostic |
| 6 | equator | معدّل النهار "equaliser of the day" (139×); خط الاستواء "line of evenness" (12×, ch. 6) | קו השוה for the terrestrial line ("במשכנות קו השוה", "מרחקן מקו השוה"); **אופן המישור** for the celestial circle ("ראש מזל סרטן אשר הוא נוטה מאופן המישור") (SH p. 45 [0312]) | הקו השוה for both: terrestrial (QH 11:17) and celestial, where the ecliptic "נוטה היא מעל הקו השוה" (19:2); no אופן המישור | C (*istiwāʾ*) | agree on the calque; BH's distinctive celestial term is absent |
| 7 | declination, inclination | ميل | נוטה (SH p. 45); האופן הנוטה, the inclined circle (pp. 97–99) | נוטה (QH 19:2), נטייה (19:6); lunar "הנטיה … היא הנקראת רוחב" (16:8) | C | agree; not diagnostic |
| 8 | apogee / perigee | **البعد الأبعد** "farthest distance" (49×) / البعد الأقرب (17×); al-Battānī never uses أوج | **גובה הרום** / **שפל הרום** (SH pp. 68, 79, 99; diagram labels "גבה רום", "שפל רום" p. 72 [0285]) | **גובה השמש**, the point where the body "יהיה גבוה מעל הארץ" (QH 12:2); no term for the perigee | C of *awj* ("summit"), not of al-Battānī | partial: both use גובה; M lacks BH's רום / שפל הרום pair |
| 9 | mean (uniform) motion | وسط (310×) | המהלך השוה: "מהלך מרכז ההקפה אשר הוא המהלך השוה לכוכב" (SH p. 72) | "מהלך שוה" (QH 11:13); "המהלך השוה … הוא הנקרא **אמצע** המהלך" (11:15); technical term אמצע / אמצעי (12:1 ff.) | C | shared phrase; M's technical term (אמצע = *wasaṭ*) not yet seen in BH; weak |
| 10 | true position | مقوّم, حقيقي, تقويم | not yet found | אמיתי, "מקום … האמיתי" (QH 11:15) | — | pending |
| 11 | anomaly | خاصّة "proper [motion]" | not in *Ṣurat ha-Areṣ* | **מסלול** "course, track" (QH 13:1); אמצע המסלול, מסלול הנכון (15:3) | M: D (not a calque of خاصّة or اختلاف) | **key test** (in *Ḥeshbon*) |
| 12 | equation | تعديل | not in *Ṣurat ha-Areṣ* | **מנת** המסלול "portion of the anomaly" (QH 13:2); also מנת גובה המדינה (17:12) | M: D | **key test** (in *Ḥeshbon*) |
| 13 | lunar nodes | رأس / ذنب "head / tail"; once رأس الجوزهر (ch. 37) | **ראש התלי וזנבו** (SH pp. 96, 98, 100 [0261, 0259, 0257]): the *Teli* of *Sefer Yeṣirah* 6:1 | ראש / זנב, defined in QH 16:1; **תלי never** | BH: D (*Teli*); both: C (head/tail) | **differ** on the distinctive element |
| 14 | lunar latitude | عرض | not yet found | רוחב, רוחב צפוני / דרומי (QH 16:8) | C | pending |
| 15 | epicycle | فلك التدوير (173×) | **גלגל ההקפה** "sphere of encircling" (SH pp. 72, 96, 98, 100) | no term in QH; YT 3:4: "גלגל קטן **שאינו מקיף** קבוע בגלגל הגדול המקיף" | BH: C/D (*tadwīr* → הקפה) | **differ**, and M uses the root נקף the opposite way (below) |
| 16 | eccentric | الخارج المركز (12×) | **האופן היוצא** (ממרכז הארץ) (SH pp. 79, 97–98) | no term: "אין הארץ באמצעו" (QH 11:13); M never uses מרכז, "centre", in QH or YT | BH: C | **differ** (M avoids the term) |
| 17 | sphere modelled on the ecliptic | الفلك الممثّل (ch. 30) | האופן הדומה (SH p. 99 [0258]) | — | C | not applicable |

## What the pilot shows so far

1. **Every agreement is on a calque.** These are degree, ecliptic, equator, declination, and the "height" for the apogee. All of them render the Arabic word for word, and a second Arabic reader would reach the same Hebrew independently.

2. **None of bar Ḥiyya's distinctive choices appears in Maimonides, although he needed words for the same things:**
   - שברי מעלה for minutes;
   - כדור and אופן for sphere and circle;
   - אופן המישור for the celestial equator;
   - the pair גובה הרום / שפל הרום for apogee and perigee;
   - ראש התלי for the ascending node;
   - גלגל ההקפה for the epicycle;
   - האופן היוצא for the eccentric.

3. **The epicycle is the sharpest case.** Bar Ḥiyya's word for the epicycle is the "sphere of *encircling*" (הקפה, root נקף). Maimonides divides the spheres into those that *encircle* the earth (מקיפין) and the small ones that are *not encircling* (אינו מקיף), which are the epicycles (YT 3:4). Someone who knew bar Ḥiyya's term would be unlikely to use the same root in the opposite sense without comment.

4. **Maimonides avoids geometric vocabulary altogether.** QH and YT contain no word for "centre", "circle-wheel", "eccentric" or "epicycle". His Hebrew is the vocabulary of a computing manual and of rabbinic Hebrew: גלגל, חלקים, תקופה, and חכמת חשבון תקופות ומזלות (YT 3:5). So the negative result in rows 3, 4, 15 and 16 partly reflects his genre, not only his sources.

**Interim verdict.** On cosmological vocabulary there is no sign that Maimonides drew on *Ṣurat ha-Areṣ*. That fits the dates and places: Maimonides read Arabic and had no need of a Hebrew digest. It does not settle the question.

## Still to fill

- **Bar Ḥiyya's computational terms:** true position, anomaly, equation, latitude, elongation, parallax, arc of visibility. These are in *Ḥeshbon Mahalakhot ha-Kokhavim* and *Sefer ha-ʿIbbur*, not in *Ṣurat ha-Areṣ*. Rows 11 and 12 are the real test. Maimonides' מסלול for the anomaly and מנה for the equation are distinctive, so finding either in bar Ḥiyya would be strong evidence of contact.
  - Penn, LJS 472 is a 15th-century manuscript of *Ḥeshbon*, part 2, and is on archive.org. Its downloads are blocked from this environment.
  - Filipowski's 1851 edition of *Sefer ha-ʿIbbur* is on HebrewBooks, which is also blocked here.
- **Maimonides' other computational terms,** to set against those sources: מרחק and המרחק הכפול (QH 15:1), שינוי המראה (17:6), קשת הראייה (17:12), and the four "longitudes" אורך ראשון … רביעי (17:1–12). קשת הראייה is the calque of al-Battānī's قوس الرؤية (ch. 41, 14×; ch. 48, 7×).
- **The Ibn Ezra column:** his *Sefer ha-ʿIbbur*, *Keli ha-Neḥoshet* and *Reshit Ḥokhmah*.
- **Manuscripts:**
  - Check the key terms in a manuscript of QH, because the Wikisource text may be normalised.
  - Check bar Ḥiyya against a manuscript (Penn LJS 498, dated 1542, is a manuscript of *Ṣurat ha-Areṣ*), because Münster's 1546 print may have normalised spellings.
