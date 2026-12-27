"""DD-09, AA-01, AA-10: description, symptoms, treatment and prevention for the 15 diseases.

Written from the sources listed below. No product names or doses are given: chemical
steps tell the farmer to use what the local agriculture department recommends and to
follow the label. The admin can correct any text in the Django admin site.
"""

from django.db import migrations

SOURCES = {
    "ut_wheat": ("Wheat Disease Identification and Management (W662)", "University of Tennessee Extension",
                 "https://utia.tennessee.edu/publications/wp-content/uploads/sites/269/2023/10/W662.pdf"),
    "unl_wheat": ("Wheat Disease Identification", "University of Nebraska-Lincoln CropWatch",
                  "https://cropwatch.unl.edu/documents/Wheat+Disease+Identification.pdf"),
    "philrice": ("Major Diseases of the Rice Plant in the Philippines", "Philippine Rice Research Institute (PhilRice)",
                 "https://www.philrice.gov.ph/wp-content/uploads/2023/02/Major-diseases-of-the-rice-plant-in-the-Philippines.pdf"),
    "ppp_rice": ("Rice brown leaf spot (Fact sheet 427)", "Pacific Pests, Pathogens and Weeds",
                 "https://apps.lucidcentral.org/pppw_v10/text/web_full/entities/rice_brown_leaf_spot_427.htm"),
    "psu_corn": ("Not Every Spot Is the Same: Identifying Corn Leaf Diseases", "Penn State Extension",
                 "https://extension.psu.edu/not-every-spot-is-the-same-identifying-corn-leaf-diseases"),
    "cornell_corn": ("Management of Corn Diseases", "Cornell University CALS",
                     "https://cals.cornell.edu/field-crops/corn/diseases-corn/management"),
    "cpn_slb": ("Southern Corn Leaf Blight of Corn", "Crop Protection Network",
                "https://cropprotectionnetwork.org/encyclopedia/southern-corn-leaf-blight-of-corn"),
    "ncipm_mango": ("Integrated Pest Management Package for Mango", "NCIPM (ICAR), via TNAU Agritech Portal",
                    "https://agritech.tnau.ac.in/horticulture/pdf/tech_bulletin/national/IPM-Mango-Revised-Sept2011.pdf"),
    "vikaspedia_mango": ("Mango diseases and symptoms", "Vikaspedia (Government of India)",
                         "https://vikaspedia.in/agriculture/crop-production/integrated-pest-managment/ipm-for-fruit-crops/ipm-strategies-for-mango/mango-diseases-and-symptoms"),
}

T, P = "treatment", "prevention"

# (crop code, disease code): description, symptoms, advice (kind, mentions chemical, source, English, Urdu)
CONTENT = {
    ("wheat", "yellow_rust"): {
        "en": "A fungal disease (Puccinia striiformis) that spreads quickly in cool, moist weather (about 10–18 °C with rain or dew) and can cause heavy yield loss.",
        "ur": "ایک پھپھوندی کی بیماری (Puccinia striiformis) جو ٹھنڈے اور مرطوب موسم (تقریباً 10 سے 18 ڈگری، بارش یا شبنم کے ساتھ) میں تیزی سے پھیلتی ہے اور پیداوار کو بہت نقصان پہنچا سکتی ہے۔",
        "sym_en": ["Yellow to orange powdery pustules in long stripes along the leaf veins",
                   "Starts as yellow patches on the upper leaves and can reach the ears in severe cases",
                   "Badly affected leaves turn yellow and dry early"],
        "sym_ur": ["پتوں کی رگوں کے ساتھ لمبی دھاریوں میں پیلے سے نارنجی رنگ کے سفوفی دانے",
                   "اوپر کے پتوں پر پیلے دھبوں سے شروع ہوتی ہے اور شدید حالت میں سٹوں تک پہنچ سکتی ہے",
                   "زیادہ متاثرہ پتے پیلے ہو کر جلد سوکھ جاتے ہیں"],
        "advice": [
            (T, True, "ut_wheat", "Spray a fungicide recommended by your local agriculture department as soon as stripes appear on the upper leaves.",
             "اوپر کے پتوں پر دھاریاں نظر آتے ہی اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا کا سپرے کریں۔"),
            (T, False, "ut_wheat", "Check the field every week during cool, wet weather so new patches are found early.",
             "ٹھنڈے اور مرطوب موسم میں ہر ہفتے کھیت کا معائنہ کریں تاکہ نئے دھبے جلد پکڑے جائیں۔"),
            (P, False, "ut_wheat", "Grow rust-resistant wheat varieties recommended for your area.",
             "اپنے علاقے کے لیے تجویز کردہ کنگی سے محفوظ گندم کی اقسام کاشت کریں۔"),
            (P, False, "ut_wheat", "Destroy self-grown (volunteer) wheat and grass hosts between seasons.",
             "فصلوں کے درمیان خود اگنے والی گندم اور میزبان گھاس کو تلف کریں۔"),
            (P, False, "ut_wheat", "Avoid too much irrigation and nitrogen fertilizer.",
             "ضرورت سے زیادہ پانی اور نائٹروجن کھاد سے پرہیز کریں۔"),
        ],
    },
    ("wheat", "brown_rust"): {
        "en": "A fungal disease (Puccinia triticina) favoured by mild to warm, humid weather (about 18–25 °C). Leaves can be infected within hours of dew.",
        "ur": "ایک پھپھوندی کی بیماری (Puccinia triticina) جو معتدل سے گرم اور مرطوب موسم (تقریباً 18 سے 25 ڈگری) میں بڑھتی ہے۔ شبنم کے چند گھنٹوں میں پتے متاثر ہو سکتے ہیں۔",
        "sym_en": ["Small, round, orange-brown pustules scattered on the leaves, not in stripes",
                   "Pustules appear mostly on the upper leaf surface and on leaf sheaths",
                   "Heavily affected leaves dry early, which reduces grain filling"],
        "sym_ur": ["پتوں پر بکھرے ہوئے چھوٹے، گول، نارنجی بھورے دانے جو دھاریوں میں نہیں ہوتے",
                   "دانے زیادہ تر پتے کی اوپری سطح اور پتے کے غلاف پر ہوتے ہیں",
                   "زیادہ متاثرہ پتے جلد سوکھ جاتے ہیں جس سے دانہ کم بنتا ہے"],
        "advice": [
            (T, True, "ut_wheat", "When pustules appear on the upper leaves, spray a fungicide recommended by your local agriculture department.",
             "جب اوپر کے پتوں پر دانے نظر آئیں تو اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا کا سپرے کریں۔"),
            (P, False, "unl_wheat", "Grow resistant varieties.",
             "بیماری سے محفوظ اقسام کاشت کریں۔"),
            (P, False, "ut_wheat", "Destroy volunteer wheat between seasons.",
             "فصلوں کے درمیان خود اگنے والی گندم کو تلف کریں۔"),
            (P, False, "ut_wheat", "Avoid too much irrigation and fertilizer.",
             "ضرورت سے زیادہ پانی اور کھاد سے پرہیز کریں۔"),
        ],
    },
    ("wheat", "septoria_leaf_blotch"): {
        "en": "A fungal disease (Zymoseptoria tritici) that moves up the plant from the lower leaves through rain splash in cool, wet weather (about 15–25 °C).",
        "ur": "ایک پھپھوندی کی بیماری (Zymoseptoria tritici) جو ٹھنڈے اور گیلے موسم (تقریباً 15 سے 25 ڈگری) میں بارش کے چھینٹوں سے نچلے پتوں سے اوپر کی طرف پھیلتی ہے۔",
        "sym_en": ["Tan to brown, long blotches on the leaves, often with a yellow edge",
                   "Small black dots (fungal fruiting bodies) visible inside the blotches",
                   "Starts on the lower leaves; blotches join and kill large parts of the leaf"],
        "sym_ur": ["پتوں پر ہلکے بھورے سے بھورے لمبے دھبے، اکثر پیلے کنارے کے ساتھ",
                   "دھبوں کے اندر چھوٹے سیاہ نقطے (پھپھوندی کے بیج دان) نظر آتے ہیں",
                   "نچلے پتوں سے شروع ہوتی ہے؛ دھبے مل کر پتے کے بڑے حصے کو ختم کر دیتے ہیں"],
        "advice": [
            (T, True, "ut_wheat", "Protect the upper leaves and flag leaf with a fungicide recommended by your local agriculture department.",
             "اوپر کے پتوں اور جھنڈا پتے کو اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا سے محفوظ کریں۔"),
            (P, False, "ut_wheat", "Rotate crops: avoid growing wheat in the same field every year (leave a two-year gap if possible).",
             "فصلوں کا ہیر پھیر کریں: ایک ہی کھیت میں ہر سال گندم نہ لگائیں (اگر ممکن ہو تو دو سال کا وقفہ دیں)۔"),
            (P, False, "unl_wheat", "Grow resistant varieties.",
             "بیماری سے محفوظ اقسام کاشت کریں۔"),
            (P, False, "ut_wheat", "Use balanced fertilizer and wider row spacing so leaves dry faster.",
             "متوازن کھاد استعمال کریں اور قطاروں میں زیادہ فاصلہ رکھیں تاکہ پتے جلد خشک ہوں۔"),
        ],
    },
    ("wheat", "powdery_mildew"): {
        "en": "A fungal disease (Blumeria graminis) favoured by mild weather (about 15–22 °C), high humidity and dense, heavily fertilized crops.",
        "ur": "ایک پھپھوندی کی بیماری (Blumeria graminis) جو معتدل موسم (تقریباً 15 سے 22 ڈگری)، زیادہ نمی اور گھنی، زیادہ کھاد والی فصل میں بڑھتی ہے۔",
        "sym_en": ["White, cottony patches on leaves and stems, mostly on the lower leaves first",
                   "The white growth can be wiped off with a finger",
                   "Patches later turn grey-brown with tiny black dots; in severe cases the ears are affected"],
        "sym_ur": ["پتوں اور تنوں پر سفید روئی جیسے دھبے، پہلے زیادہ تر نچلے پتوں پر",
                   "سفید تہہ انگلی سے صاف ہو جاتی ہے",
                   "بعد میں دھبے سرمئی بھورے ہو جاتے ہیں اور ان پر چھوٹے سیاہ نقطے بنتے ہیں؛ شدید حالت میں سٹے متاثر ہوتے ہیں"],
        "advice": [
            (T, True, "ut_wheat", "If the disease spreads to the upper leaves, spray a fungicide recommended by your local agriculture department.",
             "اگر بیماری اوپر کے پتوں تک پھیل جائے تو اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا کا سپرے کریں۔"),
            (P, False, "ut_wheat", "Grow resistant varieties.",
             "بیماری سے محفوظ اقسام کاشت کریں۔"),
            (P, False, "ut_wheat", "Use balanced nitrogen and avoid very dense sowing.",
             "نائٹروجن متوازن مقدار میں دیں اور بہت گھنی بوائی سے پرہیز کریں۔"),
            (P, False, "ut_wheat", "Destroy volunteer wheat between seasons.",
             "فصلوں کے درمیان خود اگنے والی گندم کو تلف کریں۔"),
        ],
    },
    ("rice", "bacterial_leaf_blight"): {
        "en": "A bacterial disease (Xanthomonas oryzae pv. oryzae) spread by wind, rain and flood water. It is worse with too much nitrogen, plant injuries and cloudy, humid weather.",
        "ur": "ایک بیکٹیریائی بیماری (Xanthomonas oryzae pv. oryzae) جو ہوا، بارش اور سیلابی پانی سے پھیلتی ہے۔ زیادہ نائٹروجن، پودوں کے زخموں اور ابر آلود، مرطوب موسم میں زیادہ ہوتی ہے۔",
        "sym_en": ["Water-soaked stripes along the leaf edges, starting near the tip",
                   "Stripes turn yellow, then straw-coloured or greyish-white, and spread down the leaf",
                   "Young plants can wilt and die (kresek)"],
        "sym_ur": ["پتوں کے کناروں کے ساتھ پانی میں بھیگی ہوئی سی دھاریاں، نوک کے قریب سے شروع",
                   "دھاریاں پہلے پیلی، پھر بھوسے جیسی یا سرمئی سفید ہو کر پتے پر نیچے کی طرف پھیلتی ہیں",
                   "چھوٹے پودے مرجھا کر مر سکتے ہیں (کریسک)"],
        "advice": [
            (T, False, "philrice", "Do not add extra nitrogen once the disease appears; apply fertilizer only at the recommended rate.",
             "بیماری ظاہر ہونے کے بعد اضافی نائٹروجن نہ دیں؛ کھاد صرف تجویز کردہ مقدار میں ڈالیں۔"),
            (T, False, "philrice", "Keep a shallow water level (about 2–3 cm) and stop water flowing from infected fields into healthy ones.",
             "پانی کی کم سطح (تقریباً 2 سے 3 سینٹی میٹر) رکھیں اور متاثرہ کھیت کا پانی صحت مند کھیت میں جانے سے روکیں۔"),
            (P, False, "philrice", "Plant resistant varieties.",
             "بیماری سے محفوظ اقسام کاشت کریں۔"),
            (P, False, "philrice", "Use treated seed or seed from healthy plants.",
             "علاج شدہ بیج یا صحت مند پودوں کا بیج استعمال کریں۔"),
            (P, False, "philrice", "Avoid injuring plants, keep the field free of weeds, and dry the field after harvest.",
             "پودوں کو زخمی ہونے سے بچائیں، کھیت کو جڑی بوٹیوں سے صاف رکھیں، اور کٹائی کے بعد کھیت کو خشک ہونے دیں۔"),
        ],
    },
    ("rice", "brown_spot"): {
        "en": "A fungal disease (Bipolaris oryzae) that is most common in poor, nutrient-deficient soils and in water-stressed crops. It spreads by wind and through infected seed.",
        "ur": "ایک پھپھوندی کی بیماری (Bipolaris oryzae) جو زیادہ تر کمزور، غذائی کمی والی زمین اور پانی کی کمی کا شکار فصل میں ہوتی ہے۔ یہ ہوا اور متاثرہ بیج سے پھیلتی ہے۔",
        "sym_en": ["Oval brown spots on the leaves, up to about 1 cm, with a grey centre and dark brown edge",
                   "Small brown spots on seedlings",
                   "Spotted grains that often do not fill properly"],
        "sym_ur": ["پتوں پر تقریباً 1 سینٹی میٹر تک کے بیضوی بھورے دھبے، درمیان سے سرمئی اور کنارے گہرے بھورے",
                   "پنیری پر چھوٹے بھورے دھبے",
                   "دانوں پر دھبے اور اکثر دانے پوری طرح نہیں بھرتے"],
        "advice": [
            (T, False, "ppp_rice", "Correct the soil nutrients first: apply balanced fertilizer based on local advice or a soil test.",
             "پہلے زمین کی غذائی کمی دور کریں: مقامی مشورے یا مٹی کے تجزیے کے مطابق متوازن کھاد ڈالیں۔"),
            (T, True, "ppp_rice", "Use a fungicide only after fixing nutrition, and only one recommended by your local agriculture department.",
             "غذائیت درست کرنے کے بعد ہی پھپھوندی کش دوا استعمال کریں، اور صرف وہی جو اپنے علاقے کا محکمہ زراعت تجویز کرے۔"),
            (P, False, "ppp_rice", "Use clean seed; hot-water seed treatment (53–54 °C for 10–12 minutes) reduces seed-borne infection.",
             "صاف بیج استعمال کریں؛ گرم پانی سے بیج کا علاج (53 سے 54 ڈگری پر 10 سے 12 منٹ) بیج سے پھیلنے والی بیماری کم کرتا ہے۔"),
            (P, False, "ppp_rice", "Remove or plough in straw and stubble after harvest.",
             "کٹائی کے بعد بھوسا اور مڈھ اکھاڑ دیں یا ہل چلا کر زمین میں ملا دیں۔"),
            (P, False, "ppp_rice", "Ask your local agriculture office about resistant varieties.",
             "بیماری سے محفوظ اقسام کے بارے میں اپنے مقامی زرعی دفتر سے پوچھیں۔"),
        ],
    },
    ("rice", "leaf_blast"): {
        "en": "A fungal disease (Pyricularia oryzae), one of the most damaging rice diseases. It is favoured by cloudy weather with light rain, long dew periods and too much nitrogen.",
        "ur": "ایک پھپھوندی کی بیماری (Pyricularia oryzae) جو چاول کی سب سے نقصان دہ بیماریوں میں سے ہے۔ ابر آلود موسم، ہلکی بارش، دیر تک شبنم اور زیادہ نائٹروجن میں بڑھتی ہے۔",
        "sym_en": ["Spindle- or diamond-shaped spots with a grey centre and brown border",
                   "Spots grow and join, and the leaf dries",
                   "It can also attack the neck of the panicle, which leaves the grains empty"],
        "sym_ur": ["تکلے یا ہیرے کی شکل کے دھبے جن کا درمیان سرمئی اور کنارہ بھورا ہوتا ہے",
                   "دھبے بڑھ کر آپس میں مل جاتے ہیں اور پتا سوکھ جاتا ہے",
                   "یہ خوشے کی گردن پر بھی حملہ کر سکتی ہے جس سے دانے خالی رہ جاتے ہیں"],
        "advice": [
            (T, True, "philrice", "At the first spots, spray a fungicide recommended by your local agriculture department.",
             "پہلے دھبے نظر آتے ہی اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا کا سپرے کریں۔"),
            (T, False, "philrice", "Do not add extra nitrogen while the disease is active, and keep the field properly watered.",
             "بیماری کے دوران اضافی نائٹروجن نہ دیں، اور کھیت میں پانی مناسب رکھیں۔"),
            (P, False, "philrice", "Plant resistant varieties.",
             "بیماری سے محفوظ اقسام کاشت کریں۔"),
            (P, False, "philrice", "Avoid close or dense planting, and use fertilizer at the recommended rate.",
             "بہت قریب یا گھنی پنیری لگانے سے پرہیز کریں، اور کھاد تجویز کردہ مقدار میں ڈالیں۔"),
            (P, False, "philrice", "Destroy infected crop residues.",
             "متاثرہ فصل کی باقیات کو تلف کریں۔"),
        ],
    },
    ("maize", "common_rust"): {
        "en": "A fungal disease (Puccinia sorghi) favoured by cool, humid weather. Most modern hybrids resist it well, so it is usually a minor problem.",
        "ur": "ایک پھپھوندی کی بیماری (Puccinia sorghi) جو ٹھنڈے اور مرطوب موسم میں بڑھتی ہے۔ زیادہ تر جدید ہائبرڈ اس کے خلاف اچھی مزاحمت رکھتے ہیں، اس لیے یہ عموماً معمولی مسئلہ ہوتی ہے۔",
        "sym_en": ["Small, raised, powdery pustules that are cinnamon-brown to brick-red",
                   "Pustules are scattered on both sides of the leaf, sometimes with a yellow ring",
                   "Heavy infection makes leaves turn yellow and dry"],
        "sym_ur": ["چھوٹے، ابھرے ہوئے، سفوفی دانے جو دارچینی جیسے بھورے سے اینٹ جیسے سرخ ہوتے ہیں",
                   "دانے پتے کی دونوں سطحوں پر بکھرے ہوتے ہیں، کبھی پیلے حلقے کے ساتھ",
                   "شدید حملے میں پتے پیلے ہو کر سوکھ جاتے ہیں"],
        "advice": [
            (T, True, "cornell_corn", "A fungicide is rarely needed. On a susceptible crop with heavy rust before tasselling, use one recommended by your local agriculture department.",
             "پھپھوندی کش دوا کی ضرورت کم ہی پڑتی ہے۔ اگر حساس فصل پر نر پھول نکلنے سے پہلے شدید کنگی ہو تو اپنے علاقے کے محکمہ زراعت کی تجویز کردہ دوا استعمال کریں۔"),
            (P, False, "psu_corn", "Grow resistant hybrids.",
             "بیماری سے محفوظ ہائبرڈ کاشت کریں۔"),
            (P, False, "cornell_corn", "Scout the crop regularly, especially in cool, humid weather.",
             "فصل کا باقاعدگی سے معائنہ کریں، خاص طور پر ٹھنڈے اور مرطوب موسم میں۔"),
        ],
    },
    ("maize", "leaf_blight"): {
        "en": "Two fungal diseases: northern leaf blight (Exserohilum turcicum) and southern leaf blight (Bipolaris maydis). Both are favoured by humid weather and long dew, and survive on maize residue.",
        "ur": "دو پھپھوندی کی بیماریاں: شمالی پتوں کا جھلساؤ (Exserohilum turcicum) اور جنوبی پتوں کا جھلساؤ (Bipolaris maydis)۔ دونوں مرطوب موسم اور دیر تک شبنم میں بڑھتی ہیں اور مکئی کی باقیات پر زندہ رہتی ہیں۔",
        "sym_en": ["Northern: long, grey-green to tan, cigar-shaped lesions, up to about 15 cm",
                   "Southern: smaller tan, rectangular lesions between the veins, with reddish-brown edges",
                   "Severe infection dries large parts of the leaves early"],
        "sym_ur": ["شمالی: لمبے، سرمئی سبز سے ہلکے بھورے، سگار نما دھبے، تقریباً 15 سینٹی میٹر تک",
                   "جنوبی: رگوں کے درمیان چھوٹے ہلکے بھورے مستطیل دھبے، سرخی مائل بھورے کناروں کے ساتھ",
                   "شدید حملے میں پتوں کے بڑے حصے جلد سوکھ جاتے ہیں"],
        "advice": [
            (T, True, "cornell_corn", "If the disease is found on most plants by tasselling, use a fungicide recommended by your local agriculture department, from late vegetative growth to early grain filling.",
             "اگر نر پھول نکلنے تک زیادہ تر پودوں پر بیماری ہو تو بڑھوتری کے آخری مرحلے سے دانہ بننے کے شروع تک اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا استعمال کریں۔"),
            (P, False, "cpn_slb", "Grow resistant hybrids.",
             "بیماری سے محفوظ ہائبرڈ کاشت کریں۔"),
            (P, False, "cornell_corn", "Avoid growing maize after maize in the same field.",
             "ایک ہی کھیت میں مکئی کے بعد دوبارہ مکئی نہ لگائیں۔"),
            (P, False, "cornell_corn", "Plough the previous crop's residue well into the soil.",
             "پچھلی فصل کی باقیات کو ہل چلا کر اچھی طرح زمین میں ملا دیں۔"),
        ],
    },
    ("maize", "gray_leaf_spot"): {
        "en": "A fungal disease (Cercospora zeae-maydis) favoured by wet, humid weather with long morning dew, especially where maize follows maize and residue is left on the field.",
        "ur": "ایک پھپھوندی کی بیماری (Cercospora zeae-maydis) جو گیلے، مرطوب موسم اور صبح دیر تک رہنے والی شبنم میں بڑھتی ہے، خاص طور پر جہاں مکئی کے بعد مکئی لگے اور باقیات کھیت میں رہیں۔",
        "sym_en": ["Early: small tan spots with a yellow halo",
                   "Later: long, narrow, rectangular grey-tan lesions running between and along the veins",
                   "Lesions join and whole leaves die"],
        "sym_ur": ["شروع میں: پیلے ہالے کے ساتھ چھوٹے ہلکے بھورے دھبے",
                   "بعد میں: رگوں کے درمیان اور ساتھ ساتھ لمبے، تنگ، مستطیل سرمئی بھورے دھبے",
                   "دھبے مل جاتے ہیں اور پورے پتے مر جاتے ہیں"],
        "advice": [
            (T, True, "cornell_corn", "If spots are found on most plants at or below the ear leaf by tasselling, use a fungicide recommended by your local agriculture department.",
             "اگر نر پھول نکلنے تک زیادہ تر پودوں پر بھٹے والے پتے یا اس سے نیچے دھبے ہوں تو اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا استعمال کریں۔"),
            (P, False, "psu_corn", "Grow resistant hybrids.",
             "بیماری سے محفوظ ہائبرڈ کاشت کریں۔"),
            (P, False, "cornell_corn", "Rotate crops instead of growing maize after maize.",
             "مکئی کے بعد مکئی کی بجائے فصلوں کا ہیر پھیر کریں۔"),
            (P, False, "cornell_corn", "Plough the previous crop's residue well into the soil.",
             "پچھلی فصل کی باقیات کو ہل چلا کر اچھی طرح زمین میں ملا دیں۔"),
        ],
    },
    ("mango", "anthracnose"): {
        "en": "A fungal disease (Colletotrichum gloeosporioides), the most serious disease of mango. It spreads by rain splash in warm (about 25–30 °C), very humid weather.",
        "ur": "ایک پھپھوندی کی بیماری (Colletotrichum gloeosporioides) جو آم کی سب سے سنگین بیماری ہے۔ یہ گرم (تقریباً 25 سے 30 ڈگری) اور بہت مرطوب موسم میں بارش کے چھینٹوں سے پھیلتی ہے۔",
        "sym_en": ["Brown to black irregular spots on young leaves; the centres may fall out, leaving holes",
                   "Black spots on flowers (blossom blight), so flowers and young fruit drop",
                   "Black, sunken spots on ripening fruit that rot in storage"],
        "sym_ur": ["نئے پتوں پر بھورے سے سیاہ بے ترتیب دھبے؛ درمیانی حصہ گر کر سوراخ بن سکتے ہیں",
                   "پھولوں پر سیاہ دھبے (بور کا جھلساؤ)، جس سے پھول اور چھوٹے پھل گر جاتے ہیں",
                   "پکتے ہوئے پھل پر سیاہ دبے ہوئے دھبے جو ذخیرے میں گل جاتے ہیں"],
        "advice": [
            (T, False, "ncipm_mango", "Collect and burn infected leaves, twigs and fruit.",
             "متاثرہ پتے، ٹہنیاں اور پھل اکٹھے کر کے جلا دیں۔"),
            (T, True, "ncipm_mango", "Spray a fungicide recommended by your local agriculture department; keep to the waiting time before harvest on the label.",
             "اپنے علاقے کے محکمہ زراعت کی تجویز کردہ پھپھوندی کش دوا کا سپرے کریں؛ لیبل پر درج کٹائی سے پہلے کے وقفے کا خیال رکھیں۔"),
            (P, False, "ncipm_mango", "Prune trees to keep the canopy open, and avoid dense planting.",
             "درختوں کی کانٹ چھانٹ کر کے چھتری کھلی رکھیں، اور بہت گھنے پودے لگانے سے پرہیز کریں۔"),
            (P, False, "ncipm_mango", "Keep the orchard clean of fallen leaves, twigs and fruit.",
             "باغ کو گرے ہوئے پتوں، ٹہنیوں اور پھلوں سے صاف رکھیں۔"),
            (P, False, "ncipm_mango", "Hot-water treatment of harvested fruit reduces rot in storage.",
             "توڑے گئے پھل کا گرم پانی سے علاج ذخیرے میں گلنے کو کم کرتا ہے۔"),
        ],
    },
    ("mango", "powdery_mildew"): {
        "en": "A fungal disease (Oidium mangiferae) that attacks flowers and young fruit. It is favoured by cloudy, humid weather with cool nights during flowering, and spreads by wind.",
        "ur": "ایک پھپھوندی کی بیماری (Oidium mangiferae) جو بور اور چھوٹے پھلوں پر حملہ کرتی ہے۔ پھول آنے کے دوران ابر آلود، مرطوب موسم اور ٹھنڈی راتوں میں بڑھتی ہے اور ہوا سے پھیلتی ہے۔",
        "sym_en": ["White powdery growth on flower clusters, young fruit and leaves",
                   "Flowers fail to open and drop; young fruit drop at marble size",
                   "Purplish-brown patches on young leaves"],
        "sym_ur": ["بور کے گچھوں، چھوٹے پھلوں اور پتوں پر سفید سفوفی تہہ",
                   "پھول نہیں کھلتے اور گر جاتے ہیں؛ چھوٹے پھل کنچے کے برابر ہو کر گر جاتے ہیں",
                   "نئے پتوں پر جامنی بھورے دھبے"],
        "advice": [
            (T, True, "ncipm_mango", "Spray a sulphur-based or other fungicide recommended by your local agriculture department when the flower clusters appear, and repeat as advised. Avoid spraying at full bloom.",
             "بور نکلنے پر اپنے علاقے کے محکمہ زراعت کی تجویز کردہ گندھک والی یا کوئی اور پھپھوندی کش دوا کا سپرے کریں، اور مشورے کے مطابق دہرائیں۔ پورے بور کے وقت سپرے سے پرہیز کریں۔"),
            (P, False, "ncipm_mango", "Prune diseased leaves and malformed flower clusters.",
             "بیمار پتے اور بگڑے ہوئے بور کے گچھے کاٹ دیں۔"),
            (P, False, "ncipm_mango", "Keep the canopy open, and check trees closely during flowering.",
             "چھتری کھلی رکھیں، اور پھول آنے کے دوران درختوں کا غور سے معائنہ کریں۔"),
        ],
    },
    ("mango", "sooty_mould"): {
        "en": "A black fungus (Capnodium mangiferae) that grows on the sticky honeydew left by hoppers, mealybugs and scale insects. It blocks sunlight from the leaves.",
        "ur": "ایک سیاہ پھپھوندی (Capnodium mangiferae) جو تیلے، سفید جوؤں (مِیلی بگ) اور سکیل کیڑوں کے چھوڑے ہوئے چپچپے میٹھے مادے پر اگتی ہے۔ یہ پتوں تک دھوپ پہنچنے سے روکتی ہے۔",
        "sym_en": ["Black, velvety coating on leaves, twigs and fruit",
                   "In severe cases the whole tree looks black",
                   "Leaves are sticky, and insects are often seen on them"],
        "sym_ur": ["پتوں، ٹہنیوں اور پھلوں پر سیاہ مخملی تہہ",
                   "شدید حالت میں پورا درخت سیاہ نظر آتا ہے",
                   "پتے چپچپے ہوتے ہیں اور اکثر ان پر کیڑے نظر آتے ہیں"],
        "advice": [
            (T, True, "ncipm_mango", "Control the honeydew insects first, with an insecticide recommended by your local agriculture department; the mould then dies out.",
             "پہلے میٹھا مادہ چھوڑنے والے کیڑوں کو اپنے علاقے کے محکمہ زراعت کی تجویز کردہ کیڑے مار دوا سے کنٹرول کریں؛ اس کے بعد پھپھوندی خود ختم ہو جاتی ہے۔"),
            (T, False, "ncipm_mango", "A starch spray, as advised locally, helps the black layer peel off the leaves.",
             "مقامی مشورے کے مطابق نشاستے کا سپرے سیاہ تہہ کو پتوں سے اترنے میں مدد دیتا ہے۔"),
            (P, False, "ncipm_mango", "Prune to let light into the canopy, and check regularly for hoppers, mealybugs and scale insects.",
             "کانٹ چھانٹ کر کے چھتری میں روشنی آنے دیں، اور تیلے، مِیلی بگ اور سکیل کیڑوں کا باقاعدگی سے معائنہ کریں۔"),
        ],
    },
    ("mango", "die_back"): {
        "en": "A fungal disease (Lasiodiplodia theobromae) that enters stressed or wounded trees. It is most visible in October and November.",
        "ur": "ایک پھپھوندی کی بیماری (Lasiodiplodia theobromae) جو کمزور یا زخمی درختوں میں داخل ہوتی ہے۔ یہ اکتوبر اور نومبر میں سب سے زیادہ نظر آتی ہے۔",
        "sym_en": ["Twigs dry from the tip downwards",
                   "Leaves turn brown and look scorched by fire",
                   "Brown wood inside, and cracks on branches that ooze gum"],
        "sym_ur": ["ٹہنیاں نوک سے نیچے کی طرف سوکھتی ہیں",
                   "پتے بھورے ہو کر آگ سے جلے ہوئے لگتے ہیں",
                   "اندر سے لکڑی بھوری، اور شاخوں پر دراڑیں جن سے گوند نکلتا ہے"],
        "advice": [
            (T, False, "ncipm_mango", "Cut off infected twigs a few centimetres into healthy wood below the infection, and burn them.",
             "متاثرہ ٹہنیوں کو بیماری سے چند سینٹی میٹر نیچے صحت مند لکڑی تک کاٹ کر جلا دیں۔"),
            (T, True, "ncipm_mango", "Seal the cut ends with a copper-based paste, and spray a copper-based fungicide as advised by your local agriculture department.",
             "کٹے ہوئے سروں پر تانبے والا لیپ لگائیں، اور اپنے علاقے کے محکمہ زراعت کے مشورے سے تانبے والی پھپھوندی کش دوا کا سپرے کریں۔"),
            (P, False, "ncipm_mango", "Use disease-free plants and budwood, and clean pruning tools.",
             "بیماری سے پاک پودے اور پیوند کی لکڑی استعمال کریں، اور کانٹ چھانٹ کے اوزار صاف رکھیں۔"),
            (P, False, "ncipm_mango", "Keep trees healthy with good nutrition and irrigation, and control stem borers.",
             "اچھی خوراک اور آبپاشی سے درختوں کو صحت مند رکھیں، اور تنے کے سنڈی کو کنٹرول کریں۔"),
        ],
    },
    ("mango", "bacterial_canker"): {
        "en": "A bacterial disease (Xanthomonas campestris pv. mangiferaeindicae) spread by wind-driven rain and infected plants. It enters through wounds.",
        "ur": "ایک بیکٹیریائی بیماری (Xanthomonas campestris pv. mangiferaeindicae) جو ہوا کے ساتھ بارش اور متاثرہ پودوں سے پھیلتی ہے۔ یہ زخموں کے راستے داخل ہوتی ہے۔",
        "sym_en": ["Small water-soaked spots on leaves that become raised, dark, corky lesions with a yellow halo",
                   "Dark, cracked spots on fruit that can ooze gum",
                   "Cankers on twigs and stems"],
        "sym_ur": ["پتوں پر پانی میں بھیگے ہوئے سے چھوٹے دھبے جو ابھرے ہوئے، گہرے، کارک جیسے زخم بن جاتے ہیں، پیلے ہالے کے ساتھ",
                   "پھل پر گہرے، پھٹے ہوئے دھبے جن سے گوند نکل سکتا ہے",
                   "ٹہنیوں اور تنوں پر ناسور"],
        "advice": [
            (T, False, "ncipm_mango", "Cut off and burn affected branches.",
             "متاثرہ شاخیں کاٹ کر جلا دیں۔"),
            (T, True, "ncipm_mango", "Spray a copper-based product as advised by your local agriculture department.",
             "اپنے علاقے کے محکمہ زراعت کے مشورے سے تانبے والی دوا کا سپرے کریں۔"),
            (P, False, "ncipm_mango", "Plant certified, healthy saplings.",
             "تصدیق شدہ، صحت مند پودے لگائیں۔"),
            (P, False, "ncipm_mango", "Plant windbreaks to reduce wounds from wind, and remove weeds.",
             "ہوا سے لگنے والے زخم کم کرنے کے لیے ہوا روک باڑ لگائیں، اور جڑی بوٹیاں نکال دیں۔"),
        ],
    },
}


def add_content(apps, schema_editor):
    Disease = apps.get_model("farms", "Disease")
    Source = apps.get_model("farms", "KnowledgeSource")
    Advice = apps.get_model("farms", "DiseaseAdvice")
    sources = {}
    for key, (title, publisher, url) in SOURCES.items():
        sources[key], _ = Source.objects.get_or_create(url=url, defaults={"title": title, "publisher": publisher})
    for (crop, code), item in CONTENT.items():
        disease = Disease.objects.filter(crop__code=crop, code=code).first()
        if not disease:
            continue
        disease.description_en = item["en"]
        disease.description_ur = item["ur"]
        disease.symptoms_en = "\n".join(item["sym_en"])
        disease.symptoms_ur = "\n".join(item["sym_ur"])
        disease.save()
        for order, (kind, chemical, source, en, ur) in enumerate(item["advice"], start=1):
            Advice.objects.create(
                disease=disease, kind=kind, mentions_chemical=chemical, source=sources[source],
                text_en=en, text_ur=ur, sort_order=order,
            )


def remove_content(apps, schema_editor):
    apps.get_model("farms", "DiseaseAdvice").objects.all().delete()
    apps.get_model("farms", "KnowledgeSource").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("farms", "0005_disease_knowledge")]
    operations = [migrations.RunPython(add_content, remove_content)]
