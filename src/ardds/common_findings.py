"""Curated list of common clinical findings with Turkish labels (UI helper only, PLAN Revizyon 5).

This list does NOT change ranking or search. It lets users add frequent findings by their
Turkish or English name. Every ID was checked against hp.obo v2026-09-01 (non-obsolete);
`tests/test_common_findings.py` re-checks this on every run.
"""

from __future__ import annotations

import unicodedata

# (category, HPO ID, English HPO label, Turkish label)
COMMON_FINDINGS: tuple[tuple[str, str, str, str], ...] = (
    ("Nörolojik ve gelişim", "HP:0001250", "Seizure", "Nöbet (epileptik nöbet, havale)"),
    ("Nörolojik ve gelişim", "HP:0001263", "Global developmental delay", "Global gelişme geriliği"),
    ("Nörolojik ve gelişim", "HP:0001249", "Intellectual disability", "Zihinsel yetersizlik (zekâ geriliği)"),
    ("Nörolojik ve gelişim", "HP:0001256", "Mild intellectual disability", "Hafif zihinsel yetersizlik"),
    ("Nörolojik ve gelişim", "HP:0002376", "Developmental regression", "Gelişimsel gerileme (kazanılmış becerilerin kaybı)"),
    ("Nörolojik ve gelişim", "HP:0001252", "Hypotonia", "Hipotoni (kas tonusu azlığı, gevşek bebek)"),
    ("Nörolojik ve gelişim", "HP:0001257", "Spasticity", "Spastisite (kas sertliği)"),
    ("Nörolojik ve gelişim", "HP:0001251", "Ataxia", "Ataksi (denge ve koordinasyon bozukluğu)"),
    ("Nörolojik ve gelişim", "HP:0001324", "Muscle weakness", "Kas güçsüzlüğü"),
    ("Nörolojik ve gelişim", "HP:0001260", "Dysarthria", "Dizartri (konuşma bozukluğu)"),
    ("Nörolojik ve gelişim", "HP:0000729", "Autistic behavior", "Otistik davranış"),
    ("Nörolojik ve gelişim", "HP:0001272", "Cerebellar atrophy", "Serebellar atrofi (beyincik küçülmesi)"),
    ("Nörolojik ve gelişim", "HP:0000252", "Microcephaly", "Mikrosefali (küçük baş)"),
    ("Nörolojik ve gelişim", "HP:0000256", "Macrocephaly", "Makrosefali (büyük baş)"),
    ("Büyüme ve beslenme", "HP:0004322", "Short stature", "Boy kısalığı"),
    ("Büyüme ve beslenme", "HP:0001508", "Failure to thrive", "Büyüme geriliği (kilo alamama)"),
    ("Büyüme ve beslenme", "HP:0011968", "Feeding difficulties", "Beslenme güçlüğü"),
    ("Göz ve kulak", "HP:0000365", "Hearing impairment", "İşitme kaybı"),
    ("Göz ve kulak", "HP:0000505", "Visual impairment", "Görme bozukluğu"),
    ("Göz ve kulak", "HP:0000639", "Nystagmus", "Nistagmus (istemsiz göz titremesi)"),
    ("Göz ve kulak", "HP:0000486", "Strabismus", "Şaşılık"),
    ("Göz ve kulak", "HP:0000518", "Cataract", "Katarakt"),
    ("Göz ve kulak", "HP:0010729", "Cherry red spot of the macula", "Makulada kiraz kırmızısı leke"),
    ("Göz ve kulak", "HP:0000510", "Rod-cone dystrophy", "Rod-koni distrofisi (retinitis pigmentosa)"),
    ("Karın, metabolizma ve kan", "HP:0002240", "Hepatomegaly", "Hepatomegali (karaciğer büyüklüğü)"),
    ("Karın, metabolizma ve kan", "HP:0001744", "Splenomegaly", "Splenomegali (dalak büyüklüğü)"),
    ("Karın, metabolizma ve kan", "HP:0001943", "Hypoglycemia", "Hipoglisemi (düşük kan şekeri)"),
    ("Karın, metabolizma ve kan", "HP:0001987", "Hyperammonemia", "Hiperamonyemi (yüksek amonyak)"),
    ("Karın, metabolizma ve kan", "HP:0003128", "Lactic acidosis", "Laktik asidoz"),
    ("Karın, metabolizma ve kan", "HP:0003236", "Elevated circulating creatine kinase activity", "Yüksek CK (kreatin kinaz)"),
    ("Karın, metabolizma ve kan", "HP:0001903", "Anemia", "Anemi (kansızlık)"),
    ("Karın, metabolizma ve kan", "HP:0002719", "Recurrent infections", "Tekrarlayan enfeksiyonlar"),
    ("Karın, metabolizma ve kan", "HP:0002024", "Malabsorption", "Malabsorpsiyon (emilim bozukluğu)"),
    ("Kalp ve böbrek", "HP:0001627", "Abnormal heart morphology", "Yapısal kalp anomalisi (doğumsal kalp hastalığı)"),
    ("Kalp ve böbrek", "HP:0000093", "Proteinuria", "Proteinüri (idrarda protein)"),
    ("Kalp ve böbrek", "HP:0000083", "Renal insufficiency", "Böbrek yetmezliği"),
    ("İskelet, yüz ve cilt", "HP:0002650", "Scoliosis", "Skolyoz (omurga eğriliği)"),
    ("İskelet, yüz ve cilt", "HP:0000926", "Platyspondyly", "Platispondili (yassı omurlar)"),
    ("İskelet, yüz ve cilt", "HP:0001382", "Joint hypermobility", "Eklem hipermobilitesi (aşırı esnek eklemler)"),
    ("İskelet, yüz ve cilt", "HP:0000175", "Cleft palate", "Damak yarığı"),
    ("İskelet, yüz ve cilt", "HP:0000316", "Hypertelorism", "Hipertelorizm (gözler arası mesafe geniş)"),
    ("İskelet, yüz ve cilt", "HP:0010442", "Polydactyly", "Polidaktili (fazla parmak)"),
    ("İskelet, yüz ve cilt", "HP:0001159", "Syndactyly", "Sindaktili (yapışık parmak)"),
    ("İskelet, yüz ve cilt", "HP:0000957", "Cafe-au-lait spot", "Sütlü kahve lekesi (café-au-lait)"),
)

BY_ID: dict[str, tuple[str, str, str, str]] = {row[1]: row for row in COMMON_FINDINGS}

_TR_FOLD = str.maketrans({"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u"})


def fold(text: str) -> str:
    """Lowercase with Turkish dotted/dotless i handled, then strip diacritics."""
    text = text.replace("İ", "i").replace("I", "ı").lower().translate(_TR_FOLD)
    text = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def match_common(query: str, limit: int = 5) -> list[tuple[str, str, str, str]]:
    """Return common findings whose Turkish or English label contains the query (accent-insensitive)."""
    q = fold(query.strip())
    if len(q) < 2:
        return []
    hits = [row for row in COMMON_FINDINGS if q in fold(row[3]) or q in fold(row[2])]
    return hits[:limit]
