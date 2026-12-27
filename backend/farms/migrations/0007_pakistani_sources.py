"""Prefer Pakistani sources: AARI (Punjab), Sindh Agriculture Department and Pakistani research.

Rewrites the description and advice of the diseases these sources cover. The other
diseases keep their earlier sources, because no Pakistani source covers them in detail.
"""

from django.db import migrations

SOURCES = {
    "aari_rust": ("Wheat Rust Advisory No. 6 (March 2024)", "Ayub Agricultural Research Institute (AARI), Punjab",
                  "https://aari.punjab.gov.pk/system/files/wheat_rust_advisory_6_Pakistan_20240320_0.pdf"),
    "sindh_rice": ("Diseases of Rice Crop and their Control", "Agriculture, Supply & Prices Department, Government of Sindh",
                   "https://agri.sindh.gov.pk/Rice-Diseases"),
    "sindh_mango": ("Mango Diseases", "Agriculture, Supply & Prices Department, Government of Sindh",
                    "https://agri.sindh.gov.pk/mango-disea"),
    "sja_nclb": ("Study of Northern Corn Leaf Blight on Maize Genotypes and its Effect on Yield (Sarhad Journal of Agriculture, 2019)",
                 "University of Poonch, Rawalakot, AJK",
                 "https://researcherslinks.com/current-issues/Study-of-Northern-Corn-Leaf-Blight/14/1/2553/html"),
}
OLD = {
    "ut_wheat": "https://utia.tennessee.edu/publications/wp-content/uploads/sites/269/2023/10/W662.pdf",
    "unl_wheat": "https://cropwatch.unl.edu/documents/Wheat+Disease+Identification.pdf",
    "philrice": "https://www.philrice.gov.ph/wp-content/uploads/2023/02/Major-diseases-of-the-rice-plant-in-the-Philippines.pdf",
    "ppp_rice": "https://apps.lucidcentral.org/pppw_v10/text/web_full/entities/rice_brown_leaf_spot_427.htm",
    "cornell_corn": "https://cals.cornell.edu/field-crops/corn/diseases-corn/management",
    "ncipm_mango": "https://agritech.tnau.ac.in/horticulture/pdf/tech_bulletin/national/IPM-Mango-Revised-Sept2011.pdf",
}

T, P = "treatment", "prevention"

UPDATES = {
    ("wheat", "yellow_rust"): {
        "en": "A fungal disease (Puccinia striiformis) that spreads quickly in cool, moist weather (about 10–18 °C with rain or dew) and can cause heavy yield loss. In Pakistan it is found mostly in the cooler central and northern wheat areas in late winter.",
        "ur": "ایک پھپھوندی کی بیماری (Puccinia striiformis) جو ٹھنڈے اور مرطوب موسم (تقریباً 10 سے 18 ڈگری، بارش یا شبنم کے ساتھ) میں تیزی سے پھیلتی ہے اور پیداوار کو بہت نقصان پہنچا سکتی ہے۔ پاکستان میں یہ زیادہ تر سردیوں کے آخر میں وسطی اور شمالی ٹھنڈے علاقوں کی گندم میں پائی جاتی ہے۔",
        "advice": [
            (T, False, "aari_rust", "Scout fields regularly in late winter, especially young crops of susceptible varieties.",
             "سردیوں کے آخر میں کھیتوں کا باقاعدگی سے معائنہ کریں، خاص طور پر حساس اقسام کی چھوٹی فصل کا۔"),
            (T, True, "aari_rust", "If rust appears, start control early so it does not spread. Consult a local agriculture expert before using a fungicide.",
             "اگر کنگی نظر آئے تو جلد کنٹرول شروع کریں تاکہ یہ نہ پھیلے۔ پھپھوندی کش دوا استعمال کرنے سے پہلے مقامی زرعی ماہر سے مشورہ کریں۔"),
            (P, False, "aari_rust", "Grow rust-resistant varieties recommended for your area; resistant varieties lower the risk.",
             "اپنے علاقے کے لیے تجویز کردہ کنگی سے محفوظ اقسام کاشت کریں؛ محفوظ اقسام خطرہ کم کرتی ہیں۔"),
            (P, False, "ut_wheat", "Destroy self-grown (volunteer) wheat and grass hosts between seasons.",
             "فصلوں کے درمیان خود اگنے والی گندم اور میزبان گھاس کو تلف کریں۔"),
            (P, False, "ut_wheat", "Avoid too much irrigation and nitrogen fertilizer.",
             "ضرورت سے زیادہ پانی اور نائٹروجن کھاد سے پرہیز کریں۔"),
        ],
    },
    ("wheat", "brown_rust"): {
        "en": "A fungal disease (Puccinia triticina) favoured by mild to warm, humid weather (about 18–25 °C). Leaves can be infected within hours of dew. In Pakistan it is usually more common in Sindh and the warmer southern areas.",
        "ur": "ایک پھپھوندی کی بیماری (Puccinia triticina) جو معتدل سے گرم اور مرطوب موسم (تقریباً 18 سے 25 ڈگری) میں بڑھتی ہے۔ شبنم کے چند گھنٹوں میں پتے متاثر ہو سکتے ہیں۔ پاکستان میں یہ عموماً سندھ اور گرم جنوبی علاقوں میں زیادہ ہوتی ہے۔",
        "advice": [
            (T, False, "aari_rust", "Scout fields regularly, especially young crops of susceptible varieties.",
             "کھیتوں کا باقاعدگی سے معائنہ کریں، خاص طور پر حساس اقسام کی چھوٹی فصل کا۔"),
            (T, True, "aari_rust", "If rust appears on the upper leaves, start control early. Consult a local agriculture expert before using a fungicide.",
             "اگر اوپر کے پتوں پر کنگی نظر آئے تو جلد کنٹرول شروع کریں۔ پھپھوندی کش دوا استعمال کرنے سے پہلے مقامی زرعی ماہر سے مشورہ کریں۔"),
            (P, False, "aari_rust", "Grow resistant varieties recommended for your area.",
             "اپنے علاقے کے لیے تجویز کردہ محفوظ اقسام کاشت کریں۔"),
            (P, False, "ut_wheat", "Destroy volunteer wheat between seasons.",
             "فصلوں کے درمیان خود اگنے والی گندم کو تلف کریں۔"),
            (P, False, "ut_wheat", "Avoid too much irrigation and fertilizer.",
             "ضرورت سے زیادہ پانی اور کھاد سے پرہیز کریں۔"),
        ],
    },
    ("rice", "brown_spot"): {
        "en": "A fungal disease (Bipolaris oryzae, also called Helminthosporium oryzae) that is most common in poor, nutrient-deficient soils and water-stressed crops. It spreads through diseased seed, plant debris, air and irrigation water.",
        "ur": "ایک پھپھوندی کی بیماری (Bipolaris oryzae، جسے Helminthosporium oryzae بھی کہتے ہیں) جو زیادہ تر کمزور، غذائی کمی والی زمین اور پانی کی کمی کا شکار فصل میں ہوتی ہے۔ یہ بیمار بیج، پودوں کی باقیات، ہوا اور آبپاشی کے پانی سے پھیلتی ہے۔",
        "advice": [
            (T, False, "ppp_rice", "Correct the soil nutrients first: apply balanced fertilizer based on local advice or a soil test.",
             "پہلے زمین کی غذائی کمی دور کریں: مقامی مشورے یا مٹی کے تجزیے کے مطابق متوازن کھاد ڈالیں۔"),
            (T, True, "sindh_rice", "If needed, spray a copper-based or other suitable fungicide recommended by your local agriculture department.",
             "ضرورت ہو تو اپنے علاقے کے محکمہ زراعت کی تجویز کردہ تانبے والی یا کوئی اور مناسب پھپھوندی کش دوا کا سپرے کریں۔"),
            (P, True, "sindh_rice", "Use resistant varieties or disease-free seed. Treat seed with hot water (about 54 °C for 10 minutes) or a recommended seed-dressing fungicide.",
             "محفوظ اقسام یا بیماری سے پاک بیج استعمال کریں۔ بیج کو گرم پانی (تقریباً 54 ڈگری پر 10 منٹ) یا تجویز کردہ بیج کو لگانے والی پھپھوندی کش دوا سے علاج کریں۔"),
            (P, False, "sindh_rice", "Collect and destroy stubble after harvest, and keep the field clean.",
             "کٹائی کے بعد مڈھ اکٹھے کر کے تلف کریں، اور کھیت صاف رکھیں۔"),
            (P, False, "sindh_rice", "Rotate crops.",
             "فصلوں کا ہیر پھیر کریں۔"),
        ],
    },
    ("rice", "leaf_blast"): {
        "en": "A fungal disease (Pyricularia oryzae), one of the most damaging rice diseases. It is favoured by cloudy weather with light rain, long dew periods and too much nitrogen. It survives on diseased plant debris, seed and wild grasses.",
        "ur": "ایک پھپھوندی کی بیماری (Pyricularia oryzae) جو چاول کی سب سے نقصان دہ بیماریوں میں سے ہے۔ ابر آلود موسم، ہلکی بارش، دیر تک شبنم اور زیادہ نائٹروجن میں بڑھتی ہے۔ یہ بیمار پودوں کی باقیات، بیج اور جنگلی گھاس پر زندہ رہتی ہے۔",
        "advice": [
            (T, True, "philrice", "At the first spots, spray a fungicide recommended by your local agriculture department.",
             "پہلے دھبے نظر آتے ہی اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا کا سپرے کریں۔"),
            (T, False, "philrice", "Do not add extra nitrogen while the disease is active.",
             "بیماری کے دوران اضافی نائٹروجن نہ دیں۔"),
            (P, False, "sindh_rice", "Plant early, and use resistant varieties and healthy seed.",
             "اگیتی کاشت کریں، اور محفوظ اقسام اور صحت مند بیج استعمال کریں۔"),
            (P, False, "sindh_rice", "Avoid too deep water and too many plants, and control grasses and weeds.",
             "بہت گہرے پانی اور بہت زیادہ پودوں سے پرہیز کریں، اور گھاس اور جڑی بوٹیوں کو کنٹرول کریں۔"),
            (P, False, "sindh_rice", "Destroy diseased plant debris and stubble.",
             "بیمار پودوں کی باقیات اور مڈھ تلف کریں۔"),
        ],
    },
    ("maize", "leaf_blight"): {
        "en": "Two fungal diseases: northern leaf blight (Exserohilum turcicum) and southern leaf blight (Bipolaris maydis). They are favoured by humid weather, frequent rain and long dew, and survive on maize residue. In Pakistan northern leaf blight is a major disease in humid, higher-altitude maize areas; an early attack can cut yield by half.",
        "ur": "دو پھپھوندی کی بیماریاں: شمالی پتوں کا جھلساؤ (Exserohilum turcicum) اور جنوبی پتوں کا جھلساؤ (Bipolaris maydis)۔ یہ مرطوب موسم، بار بار بارش اور دیر تک شبنم میں بڑھتی ہیں اور مکئی کی باقیات پر زندہ رہتی ہیں۔ پاکستان میں شمالی پتوں کا جھلساؤ مرطوب، بلند علاقوں کی مکئی کی بڑی بیماری ہے؛ جلد حملہ پیداوار آدھی کر سکتا ہے۔",
        "advice": [
            (T, True, "cornell_corn", "If the disease is found on most plants by tasselling, use a fungicide recommended by your local agriculture department, from late vegetative growth to early grain filling.",
             "اگر نر پھول نکلنے تک زیادہ تر پودوں پر بیماری ہو تو بڑھوتری کے آخری مرحلے سے دانہ بننے کے شروع تک اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا استعمال کریں۔"),
            (T, False, "sja_nclb", "Watch young crops closely: infection in the first 35–45 days after sowing causes the biggest losses.",
             "چھوٹی فصل پر کڑی نظر رکھیں: بوائی کے بعد پہلے 35 سے 45 دنوں میں حملہ سب سے زیادہ نقصان کرتا ہے۔"),
            (P, False, "sja_nclb", "Grow resistant hybrids: this is the most effective and economical control.",
             "محفوظ ہائبرڈ کاشت کریں: یہ سب سے مؤثر اور سستا طریقہ ہے۔"),
            (P, False, "cornell_corn", "Avoid growing maize after maize in the same field.",
             "ایک ہی کھیت میں مکئی کے بعد دوبارہ مکئی نہ لگائیں۔"),
            (P, False, "cornell_corn", "Plough the previous crop's residue well into the soil.",
             "پچھلی فصل کی باقیات کو ہل چلا کر اچھی طرح زمین میں ملا دیں۔"),
        ],
    },
    ("mango", "anthracnose"): {
        "en": "A fungal disease (Colletotrichum gloeosporioides), the most serious disease of mango. It is favoured by high temperature and humidity, spreads by rain splash, and attacks weak trees most.",
        "ur": "ایک پھپھوندی کی بیماری (Colletotrichum gloeosporioides) جو آم کی سب سے سنگین بیماری ہے۔ یہ زیادہ درجہ حرارت اور نمی میں بڑھتی ہے، بارش کے چھینٹوں سے پھیلتی ہے، اور کمزور درختوں پر زیادہ حملہ کرتی ہے۔",
        "advice": [
            (T, False, "sindh_mango", "Remove and burn diseased leaves, twigs and fruit.",
             "بیمار پتے، ٹہنیاں اور پھل نکال کر جلا دیں۔"),
            (T, True, "ncipm_mango", "Spray a fungicide recommended by your local agriculture department; keep to the waiting time before harvest on the label.",
             "اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا کا سپرے کریں؛ لیبل پر درج کٹائی سے پہلے کے وقفے کا خیال رکھیں۔"),
            (P, False, "sindh_mango", "Prune the trees and keep the orchard clean.",
             "درختوں کی کانٹ چھانٹ کریں اور باغ صاف رکھیں۔"),
            (P, False, "sindh_mango", "Keep trees strong: irrigate according to need and use balanced fertilizer, avoiding too much nitrogen.",
             "درختوں کو مضبوط رکھیں: ضرورت کے مطابق پانی دیں اور متوازن کھاد ڈالیں، زیادہ نائٹروجن سے بچیں۔"),
            (P, False, "ncipm_mango", "Hot-water treatment of harvested fruit reduces rot in storage.",
             "توڑے گئے پھل کا گرم پانی سے علاج ذخیرے میں گلنے کو کم کرتا ہے۔"),
        ],
    },
    ("mango", "powdery_mildew"): {
        "en": "A fungal disease (Oidium mangiferae) that attacks flowers and young fruit. In Pakistan it appears from December to March, around flowering, in cloudy, humid weather with cool nights. It spreads by wind.",
        "ur": "ایک پھپھوندی کی بیماری (Oidium mangiferae) جو بور اور چھوٹے پھلوں پر حملہ کرتی ہے۔ پاکستان میں یہ دسمبر سے مارچ تک، پھول آنے کے دنوں میں، ابر آلود مرطوب موسم اور ٹھنڈی راتوں میں ظاہر ہوتی ہے۔ یہ ہوا سے پھیلتی ہے۔",
        "advice": [
            (T, True, "ncipm_mango", "Spray a sulphur-based or other fungicide recommended by your local agriculture department when the flower clusters appear, and repeat as advised. Avoid spraying at full bloom.",
             "بور نکلنے پر اپنے علاقے کے محکمہ زراعت کی تجویز کردہ گندھک والی یا کوئی اور پھپھوندی کش دوا کا سپرے کریں، اور مشورے کے مطابق دہرائیں۔ پورے بور کے وقت سپرے سے پرہیز کریں۔"),
            (T, False, "sindh_mango", "For serious attacks, consult a plant disease expert.",
             "شدید حملے کی صورت میں پودوں کی بیماریوں کے ماہر سے مشورہ کریں۔"),
            (P, False, "ncipm_mango", "Prune diseased leaves and malformed flower clusters.",
             "بیمار پتے اور بگڑے ہوئے بور کے گچھے کاٹ دیں۔"),
            (P, False, "sindh_mango", "Keep the orchard clean, and check trees closely from December to March.",
             "باغ صاف رکھیں، اور دسمبر سے مارچ تک درختوں کا غور سے معائنہ کریں۔"),
        ],
    },
    ("mango", "die_back"): {
        "en": "A fungal disease (Lasiodiplodia theobromae) that enters stressed or wounded trees. It is worse in hot, humid weather and in weak, neglected orchards, and is most visible in October and November.",
        "ur": "ایک پھپھوندی کی بیماری (Lasiodiplodia theobromae) جو کمزور یا زخمی درختوں میں داخل ہوتی ہے۔ یہ گرم، مرطوب موسم اور کمزور، لاپرواہی والے باغوں میں زیادہ ہوتی ہے، اور اکتوبر اور نومبر میں سب سے زیادہ نظر آتی ہے۔",
        "advice": [
            (T, False, "sindh_mango", "Prune and remove diseased parts, cutting a few centimetres into healthy wood, and burn them.",
             "بیمار حصوں کو صحت مند لکڑی میں چند سینٹی میٹر تک کاٹ کر نکال دیں اور جلا دیں۔"),
            (T, True, "ncipm_mango", "Seal the cut ends with a copper-based paste, and spray a copper-based fungicide as advised by your local agriculture department.",
             "کٹے ہوئے سروں پر تانبے والا لیپ لگائیں، اور اپنے علاقے کے محکمہ زراعت کے مشورے سے تانبے والی پھپھوندی کش دوا کا سپرے کریں۔"),
            (P, False, "sindh_mango", "Use healthy planting material, and keep the orchard clean.",
             "صحت مند پودے استعمال کریں، اور باغ صاف رکھیں۔"),
            (P, False, "sindh_mango", "Keep trees strong: irrigate according to need and use balanced fertilizer, avoiding too much nitrogen.",
             "درختوں کو مضبوط رکھیں: ضرورت کے مطابق پانی دیں اور متوازن کھاد ڈالیں، زیادہ نائٹروجن سے بچیں۔"),
            (P, False, "ncipm_mango", "Clean pruning tools, and control stem borers.",
             "کانٹ چھانٹ کے اوزار صاف رکھیں، اور تنے کی سنڈی کو کنٹرول کریں۔"),
        ],
    },
}


def apply(apps, schema_editor):
    Disease = apps.get_model("farms", "Disease")
    Source = apps.get_model("farms", "KnowledgeSource")
    Advice = apps.get_model("farms", "DiseaseAdvice")
    sources = {key: Source.objects.filter(url=url).first() for key, url in OLD.items()}
    for key, (title, publisher, url) in SOURCES.items():
        sources[key], _ = Source.objects.get_or_create(url=url, defaults={"title": title, "publisher": publisher})
    for (crop, code), item in UPDATES.items():
        disease = Disease.objects.filter(crop__code=crop, code=code).first()
        if not disease:
            continue
        disease.description_en = item["en"]
        disease.description_ur = item["ur"]
        disease.save()
        disease.advice.all().delete()
        for order, (kind, chemical, source, en, ur) in enumerate(item["advice"], start=1):
            Advice.objects.create(
                disease=disease, kind=kind, mentions_chemical=chemical, source=sources[source],
                text_en=en, text_ur=ur, sort_order=order,
            )


class Migration(migrations.Migration):
    dependencies = [("farms", "0006_disease_content")]
    operations = [migrations.RunPython(apply, migrations.RunPython.noop)]
