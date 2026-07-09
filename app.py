from flask import Flask, request, render_template, redirect, url_for
from db import add_review, add_app_review, get_reviews, get_average_rating

app = Flask(__name__)

# ---------------------------------------------------------------------------
# LANGUAGE NOTE:
# Sheng ("sheng") and Gikuyu ("ki") translations below are best-effort and
# were machine-generated. Sheng in particular is informal, code-switched,
# and drifts fast between neighborhoods/generations; Gikuyu also has
# dialectal variation. Please have a native speaker review copy before
# shipping to real users, especially for money/claims wording.
# ---------------------------------------------------------------------------

LANG_CODES = {'1': 'en', '2': 'sw', '3': 'sheng', '4': 'ki'}
DEFAULT_LANG = 'en'


def lang_of(parts):
    return LANG_CODES.get(parts[0], DEFAULT_LANG)


SERVICE_MENU = {
    'en': 'CON Choose a service\n1. Learn\n2. Check a word\n3. Estimate cost\n4. Claims help\n5. Leave a review\n0. Exit',
    'sw': 'CON Chagua huduma\n1. Jifunze\n2. Angalia neno\n3. Kadiria bei\n4. Msaada wa madai\n5. Acha maoni\n0. Ondoka',
    'sheng': 'CON Chagua service\n1. Jifunzi\n2. Chek neno\n3. Kadiria bei\n4. Msaada ya claim\n5. Dro review\n0. Toka',
    'ki': 'CON Thuura ũtungata\n1. Wĩrute\n2. Rora kiugo\n3. Ĩrio thogora\n4. Ũteithio wa magiciro\n5. Tiga ũguũrio\n0. Uma',
}

EXIT_TEXT = {
    'en': 'END Thank you for using Bima Msaada. Goodbye!',
    'sw': 'END Asante kwa kutumia Bima Msaada. Kwaheri!',
    'sheng': 'END Asante kwa kutumia Bima Msaada. Tutaonana!',
    'ki': 'END Nĩ ngũgũcookeria ngatho nĩ kũhũthĩra Bima Msaada. Tigwo na wega!',
}

LEARN_TEXT = {
    'en': "Insurance is a way to protect yourself financially. You pay a small amount regularly, and if something bad happens, the company helps cover the cost.",
    'sw': "Insurance ni njia ya kujilinda kifedha. Unalipa kidogo kila mwezi, na ukipata tatizo, kampuni inakusaidia kulipa gharama.",
    'sheng': "Insurance ni njia ya kujisave kifedha. Unalipa kidogo kila mwezi, na ukipatwa na shida, kampuni inakusaidia kulipa doo.",
    'ki': "Insurance nĩ njĩra ya kwĩgitĩra na mbeca. Ũrarĩha thendi kanini o mweri, na ũngĩkorwo na thĩĩna, kambuni nĩĩgũteithagia kũrĩha thogora.",
}

ASK_WORD = {
    'en': 'CON Type a word to check\n(e.g. premium)',
    'sw': 'CON Andika neno\n(mfano: premium)',
    'sheng': 'CON Andika neno\n(mfano: premium)',
    'ki': 'CON Andĩka kiugo\n(ta: premium)',
}

WORDS = {
    'en': {
        "premium": "Premium is the money you pay regularly to keep your cover active.",
        "excess": "Excess is a small amount you pay yourself before insurance covers the rest.",
        "claim": "A claim is a request you make asking the insurer to pay after something goes wrong.",
        "cover": "Cover is what your insurance actually protects you against.",
        "beneficiary": "A beneficiary is the person who receives the money if you pass away."
    },
    'sw': {
        "premium": "Premium ni pesa unayolipa kila mwezi au mwaka kupata bima.",
        "excess": "Excess ni pesa kidogo unayolipa mwenyewe kabla bima ikulipie.",
        "claim": "Claim ni ombi unaloomba bima ikulipe baada ya tatizo kutokea.",
        "cover": "Cover ni kile ambacho bima inakulinda dhidi yake.",
        "beneficiary": "Beneficiary ni mtu atakayepokea pesa ukiwa umefariki."
    },
    'sheng': {
        "premium": "Premium ni doo unayolipa kila mwezi ama mwaka kubaki na cover.",
        "excess": "Excess ni doo kidogo unalipa wewe mwenyewe kabla insurance ikulipie balance.",
        "claim": "Claim ni request unayotumia kuomba kampuni ikulipe baada shida kutokea.",
        "cover": "Cover ni vile insurance yako inakuprotect against.",
        "beneficiary": "Beneficiary ni mtu atakayepata doo ukiitwa na Mola."
    },
    'ki': {
        "premium": "Premium nĩ mbeca ũrarĩha o mweri kana o mwaka nĩguo ũtũũre na cover.",
        "excess": "Excess nĩ mbeca nini ũrĩrĩhaga wee mwene mbere ya insurance kũrĩha ũngĩ.",
        "claim": "Claim nĩ ũhooya ũreterera kambuni ĩrĩhe thutha wa thĩĩna kuoneka.",
        "cover": "Cover nĩ kĩrĩa insurance yaku ĩkũgitagĩra harĩ.",
        "beneficiary": "Beneficiary nĩ mũndũ ũkaheo mbeca ũngĩkua."
    },
}

WORD_NOT_FOUND = {
    'en': "Sorry, we don't have that word yet.",
    'sw': "Samahani, neno hilo halipo bado.",
    'sheng': "Sorry, hio word haiko bado.",
    'ki': "Nĩtwĩgũcĩrĩra, kiugo kĩu gĩtirĩ ho o rĩu.",
}

SECTOR_MENU = {
    'en': 'CON Choose sector\n1. Car\n2. Farm\n3. Health\n4. Life\n5. Property\n6. Travel',
    'sw': 'CON Chagua sekta\n1. Gari\n2. Shamba\n3. Afya\n4. Maisha\n5. Mali\n6. Safari',
    'sheng': 'CON Chagua sector\n1. Moti\n2. Shamba\n3. Health\n4. Maisha\n5. Mali\n6. Safari',
    'ki': 'CON Thuura mũhari\n1. Ngari\n2. Mũgũnda\n3. Ũgima\n4. Muoyo\n5. Indo\n6. Rũgendo',
}

SECTOR_KEYS = {'1': 'car', '2': 'farm', '3': 'health', '4': 'life', '5': 'property', '6': 'travel'}

TIER_MENU = {
    'en': 'CON Choose price range\n1. Budget\n2. Mid-range\n3. Premium',
    'sw': 'CON Chagua bei\n1. Budget\n2. Wastani\n3. Premium',
    'sheng': 'CON Chagua bei\n1. Budget\n2. Wastani\n3. Premium',
    'ki': 'CON Thuura thogora\n1. Budget\n2. Gatagatĩ\n3. Premium',
}

PRICE_RANGES = {
    ("car", "1"): "KES 5,000 - 8,000 / year",
    ("car", "2"): "KES 9,000 - 15,000 / year",
    ("car", "3"): "KES 16,000+ / year",
    ("farm", "1"): "KES 500 - 1,500 / season",
    ("farm", "2"): "KES 1,600 - 3,000 / season",
    ("farm", "3"): "KES 3,100+ / season",
    ("health", "1"): "KES 6,000 - 15,000 / year",
    ("health", "2"): "KES 16,000 - 40,000 / year",
    ("health", "3"): "KES 41,000+ / year",
    ("life", "1"): "KES 3,000 - 8,000 / year",
    ("life", "2"): "KES 9,000 - 20,000 / year",
    ("life", "3"): "KES 21,000+ / year",
    ("property", "1"): "KES 4,000 - 10,000 / year",
    ("property", "2"): "KES 11,000 - 25,000 / year",
    ("property", "3"): "KES 26,000+ / year",
    ("travel", "1"): "KES 1,000 - 2,500 / trip",
    ("travel", "2"): "KES 2,600 - 5,000 / trip",
    ("travel", "3"): "KES 5,100+ / trip",
}

COMPANIES = {
    ("car", "1"): ["Kenya Orient", "Directline"],
    ("car", "2"): ["Madison", "CIC"],
    ("car", "3"): ["Jubilee", "Britam"],
    ("farm", "1"): ["Kenya Orient", "APA"],
    ("farm", "2"): ["CIC", "Britam"],
    ("farm", "3"): ["Jubilee", "Sprout-backed"],
    ("health", "1"): ["AAR", "Jubilee"],
    ("health", "2"): ["CIC", "Britam"],
    ("health", "3"): ["Jubilee", "AAR"],
    ("life", "1"): ["Old Mutual", "Kenindia"],
    ("life", "2"): ["Britam", "ICEA Lion"],
    ("life", "3"): ["Jubilee", "Old Mutual"],
    ("property", "1"): ["CIC", "APA"],
    ("property", "2"): ["Madison", "Heritage"],
    ("property", "3"): ["Jubilee", "Britam"],
    ("travel", "1"): ["Resolution", "First Assurance"],
    ("travel", "2"): ["Jubilee", "CIC"],
    ("travel", "3"): ["AAR", "Britam"],
}

TIER_INFO = {
    'en': {
        ("car", "1"): "Budget: Covers damage you cause to others and theft. Does not cover your own car.",
        ("car", "2"): "Mid-range: Covers everything Budget does, plus your own car if damaged.",
        ("car", "3"): "Premium: Covers everything Mid-range does, plus a replacement car and extra perks.",
        ("farm", "1"): "Budget: Pays out only during severe drought, checked using satellite data.",
        ("farm", "2"): "Mid-range: Pays for drought and heavy rain, sometimes disease too.",
        ("farm", "3"): "Premium: Covers the widest range of risks, including livestock, with faster payouts.",
        ("health", "1"): "Budget: Covers basic outpatient visits and emergencies only.",
        ("health", "2"): "Mid-range: Covers outpatient, inpatient stays, and some specialist care.",
        ("health", "3"): "Premium: Covers everything Mid-range does, plus dental and optical extras.",
        ("life", "1"): "Budget: Pays a fixed lump sum to your family if you pass away.",
        ("life", "2"): "Mid-range: Same as Budget, plus a savings portion you can access later.",
        ("life", "3"): "Premium: Same as Mid-range, plus a larger payout and investment returns.",
        ("property", "1"): "Budget: Covers fire and theft damage to your home only.",
        ("property", "2"): "Mid-range: Covers fire, theft, and weather damage.",
        ("property", "3"): "Premium: Covers everything Mid-range does, plus contents and liability.",
        ("travel", "1"): "Budget: Covers medical emergencies abroad only.",
        ("travel", "2"): "Mid-range: Covers medical emergencies, plus lost luggage and delays.",
        ("travel", "3"): "Premium: Covers everything Mid-range does, plus trip cancellation.",
    },
    'sw': {
        ("car", "1"): "Budget: Inalipia gari la mwenzako ukigonga, na wizi. Haitalipia gari lako mwenyewe.",
        ("car", "2"): "Mid-range: Kama Budget, lakini pia inalipia gari lako mwenyewe likiharibika.",
        ("car", "3"): "Premium: Kama Mid-range, pamoja na gari la kubadilisha na huduma za ziada.",
        ("farm", "1"): "Budget: Inalipa tu ukikumbwa na ukame mkali, kwa kutumia data ya satellite.",
        ("farm", "2"): "Mid-range: Inalipa kwa ukame na mvua nyingi, wakati mwingine hata magonjwa.",
        ("farm", "3"): "Premium: Inashughulikia hatari nyingi zaidi, pamoja na mifugo, na malipo ya haraka.",
        ("health", "1"): "Budget: Inashughulikia matibabu ya kawaida na dharura pekee.",
        ("health", "2"): "Mid-range: Inashughulikia matibabu ya nje, ndani ya hospitali, na wataalamu wengine.",
        ("health", "3"): "Premium: Kama Mid-range, pamoja na meno na macho.",
        ("life", "1"): "Budget: Inalipa kiasi maalum kwa familia yako ukifariki.",
        ("life", "2"): "Mid-range: Kama Budget, pamoja na akiba unayoweza kutumia baadaye.",
        ("life", "3"): "Premium: Kama Mid-range, pamoja na malipo makubwa zaidi na faida za uwekezaji.",
        ("property", "1"): "Budget: Inashughulikia moto na wizi nyumbani tu.",
        ("property", "2"): "Mid-range: Inashughulikia moto, wizi, na uharibifu wa hali ya hewa.",
        ("property", "3"): "Premium: Kama Mid-range, pamoja na vitu vya ndani na madai ya wengine.",
        ("travel", "1"): "Budget: Inashughulikia dharura za matibabu nje ya nchi tu.",
        ("travel", "2"): "Mid-range: Inashughulikia dharura, mizigo iliyopotea, na ucheleweshaji.",
        ("travel", "3"): "Premium: Kama Mid-range, pamoja na kughairi safari.",
    },
    'sheng': {
        ("car", "1"): "Budget: Inalipia mtu mwingine ukimgonga, na wizi. Haiwesi lipa moti yako mwenyewe.",
        ("car", "2"): "Mid-range: Kama Budget, but pia inalipa moti yako ikiharibika.",
        ("car", "3"): "Premium: Kama Mid-range, plus moti ya kubadilisha na extra perks.",
        ("farm", "1"): "Budget: Inalipa tu ukipatwa na ukame mbaya, wanacheki na satellite.",
        ("farm", "2"): "Mid-range: Inalipa ukame na mvua nyingi, wakati mwingine na magonjwa.",
        ("farm", "3"): "Premium: Inacover risks nyingi zaidi, pamoja na mifugo, na malipo ya haraka.",
        ("health", "1"): "Budget: Inacover outpatient ya kawaida na emergency tu.",
        ("health", "2"): "Mid-range: Inacover outpatient, kulala hospitalini, na specialist kidogo.",
        ("health", "3"): "Premium: Kama Mid-range, plus meno na macho.",
        ("life", "1"): "Budget: Inalipa lump sum kwa fam yako ukiitwa na Mola.",
        ("life", "2"): "Mid-range: Kama Budget, plus savings unaweza tumia baadaye.",
        ("life", "3"): "Premium: Kama Mid-range, plus malipo makubwa na investment returns.",
        ("property", "1"): "Budget: Inacover moto na wizi nyumbani tu.",
        ("property", "2"): "Mid-range: Inacover moto, wizi, na uharibifu wa weather.",
        ("property", "3"): "Premium: Kama Mid-range, plus vitu vya ndani na liability.",
        ("travel", "1"): "Budget: Inacover emergency ya medical nje ya nchi tu.",
        ("travel", "2"): "Mid-range: Inacover emergency, mzigo ulipotea, na delays.",
        ("travel", "3"): "Premium: Kama Mid-range, plus kughairi safari.",
    },
    'ki': {
        ("car", "1"): "Budget: Ĩrĩhaga mwanangĩko ũrehagĩra mũndũ ũngĩ na ũici. Ndĩrĩhaga ngari yaku.",
        ("car", "2"): "Mid-range: Ta Budget, no ĩrĩhaga o na ngari yaku yaanangĩka.",
        ("car", "3"): "Premium: Ta Mid-range, hamwe na ngari ya kũgarũra na maũndũ mangĩ.",
        ("farm", "1"): "Budget: Ĩrĩhaga o rĩrĩa kwagĩa na ũmũnyũ mũnene, gũthimĩrwo na satellite.",
        ("farm", "2"): "Mid-range: Ĩrĩhaga ũmũnyũ na mbura nene, na rĩmwe mĩrimũ.",
        ("farm", "3"): "Premium: Ĩgitagĩra maũndũ maingĩ, hamwe na mahiũ, na malipo ma ihenya.",
        ("health", "1"): "Budget: Ĩgitagĩra ũthiĩ wa outpatient na emergency tu.",
        ("health", "2"): "Mid-range: Ĩgitagĩra outpatient, gũkoma thibitari, na ũteithio wa specialist.",
        ("health", "3"): "Premium: Ta Mid-range, hamwe na magego na maitho.",
        ("life", "1"): "Budget: Ĩrĩhaga mbeca cia rũciarĩ harĩ famĩlĩ yaku ũngĩkua.",
        ("life", "2"): "Mid-range: Ta Budget, hamwe na akiba ũngĩhũthĩra thutha ũyũ.",
        ("life", "3"): "Premium: Ta Mid-range, hamwe na mbeca nyingĩ na uumithio wa investment.",
        ("property", "1"): "Budget: Ĩgitagĩra mwaki na ũici mũciĩ tu.",
        ("property", "2"): "Mid-range: Ĩgitagĩra mwaki, ũici, na wanangĩki wa rera.",
        ("property", "3"): "Premium: Ta Mid-range, hamwe na indo cia thĩinĩ na liability.",
        ("travel", "1"): "Budget: Ĩgitagĩra emergency ya thĩĩna wa mwĩrĩ mũrĩ ngʼeno tu.",
        ("travel", "2"): "Mid-range: Ĩgitagĩra emergency, mĩrigo ĩorĩte, na gũtĩĩrĩrio.",
        ("travel", "3"): "Premium: Ta Mid-range, hamwe na kũhũrio rũgendo.",
    },
}

CLAIMS_STEPS = {
    'en': {
        "car": "1. Call your insurer immediately.\n2. Wait for an inspector to check the car.\n3. They'll give you a form to fill.\n4. Payment happens after inspection.",
        "farm": "1. The system checks rainfall data automatically.\n2. If drought is confirmed, payment is sent directly.\n3. No form needed.",
        "health": "1. Visit a partner hospital or clinic.\n2. Show your insurance card or number.\n3. The hospital bills the insurer directly.\n4. You only pay if something isn't covered.",
        "life": "1. Family reports the death to the insurer.\n2. Submit a death certificate.\n3. Insurer verifies the claim.\n4. Payment is sent to the beneficiary.",
        "property": "1. Report the damage immediately.\n2. Take photos as evidence.\n3. An assessor visits to inspect.\n4. Payment follows the assessment.",
        "travel": "1. Contact the insurer's emergency line.\n2. Keep all receipts and reports.\n3. Submit your claim with documents.\n4. Payment follows review.",
    },
    'sw': {
        "car": "1. Piga simu kampuni yako mara moja.\n2. Subiri afisa aje kuangalia gari.\n3. Watakupa fomu ya kujaza.\n4. Malipo yatafanywa baada ya ukaguzi.",
        "farm": "1. Mfumo unaangalia data ya mvua kiotomatiki.\n2. Ukame ukithibitishwa, malipo yanatumwa moja kwa moja.\n3. Hakuna fomu inayohitajika.",
        "health": "1. Nenda hospitali inayoshirikiana na kampuni.\n2. Onyesha namba yako ya bima.\n3. Hospitali inalipwa moja kwa moja na kampuni.\n4. Unalipa tu kama haijashughulikiwa.",
        "life": "1. Familia inaripoti kifo kwa kampuni.\n2. Wasilisha hati ya kifo.\n3. Kampuni inathibitisha madai.\n4. Malipo yanatumwa kwa beneficiary.",
        "property": "1. Ripoti uharibifu mara moja.\n2. Piga picha kama ushahidi.\n3. Mkaguzi anakuja kuangalia.\n4. Malipo yanafuata ukaguzi.",
        "travel": "1. Wasiliana na huduma ya dharura ya kampuni.\n2. Hifadhi risiti na ripoti zote.\n3. Wasilisha madai na hati zako.\n4. Malipo yanafuata ukaguzi.",
    },
    'sheng': {
        "car": "1. Piga simu ya insurance yako immediately.\n2. Subiri inspector aje kucheki moti.\n3. Wanakupea form ya kujaza.\n4. Malipo inakuja baada ya inspection.",
        "farm": "1. Mfumo inacheki mvua data automatically.\n2. Ukame ikithibitishwa, doo inatumwa direct.\n3. Hakuna form inahitajika.",
        "health": "1. Enda hospitali inayowork na kampuni yako.\n2. Onyesha card ama namba ya insurance.\n3. Hospitali inabilling kampuni directly.\n4. Unalipa tu kama kitu haiko covered.",
        "life": "1. Fam inareport death kwa kampuni.\n2. Peleka death certificate.\n3. Kampuni inaverify claim.\n4. Malipo inaenda kwa beneficiary.",
        "property": "1. Report uharibifu immediately.\n2. Piga picha as evidence.\n3. Assessor anakuja kucheck.\n4. Malipo inafuata assessment.",
        "travel": "1. Wasiliana na emergency line ya insurance.\n2. Hifadhi receipts na reports zote.\n3. Peleka claim na documents zako.\n4. Malipo inafuata review.",
    },
    'ki': {
        "car": "1. Hũrĩra thimũ ya kambuni yaku o rĩmwe.\n2. Etereria mũrori oke kũrora ngari.\n3. Nĩmagakũhe fomu ya kũiyũria.\n4. Malipo makoragwo thutha wa ũtuĩri.",
        "farm": "1. Mũtaratara nĩũrorage mbura na thĩ (satellite) wega.\n2. Ũmũnyũ ũngĩthibitio, mbeca ĩgatũmwo o rĩmwe.\n3. Gũtirĩ fomu ĩbataranaga.",
        "health": "1. Thiĩ thibitari kana clinic ĩrutithanagia wĩra na kambuni.\n2. Onania card kana namba yaku ya insurance.\n3. Thibitari nĩĩhandanagĩria na kambuni.\n4. Wĩrĩhaga o ũngĩkorwo kĩndũ gĩtiagitĩrĩirwo.",
        "life": "1. Famĩlĩ ĩrekagĩrĩria gĩkuũ kambuni.\n2. Ruta certificate ya gĩkuũ.\n3. Kambuni nĩĩthibitagia ũhooya.\n4. Mbeca igatũmwo kũrĩ beneficiary.",
        "property": "1. Rekagĩrĩria wanangĩki o rĩmwe.\n2. Oya mbica ta ũira.\n3. Mũthimi nĩokaga kũrora.\n4. Mbeca ikoragwo thutha wa ũthimi.",
        "travel": "1. Ĩgwatanie na mũhari wa emergency wa kambuni.\n2. Igiria receipts na ripoti ciothe.\n3. Ruta ũhooya wa claim na maandĩko maku.\n4. Mbeca ikoragwo thutha wa ũthuũri.",
    },
}

RATING_MENU = {
    'en': 'CON Rate this company\n1. ⭐\n2. ⭐⭐\n3. ⭐⭐⭐\n4. ⭐⭐⭐⭐\n5. ⭐⭐⭐⭐⭐',
    'sw': 'CON Toa nyota kwa kampuni hii\n1. ⭐\n2. ⭐⭐\n3. ⭐⭐⭐\n4. ⭐⭐⭐⭐\n5. ⭐⭐⭐⭐⭐',
    'sheng': 'CON Rate kampuni hii\n1. ⭐\n2. ⭐⭐\n3. ⭐⭐⭐\n4. ⭐⭐⭐⭐\n5. ⭐⭐⭐⭐⭐',
    'ki': 'CON He kambuni ĩno njata\n1. ⭐\n2. ⭐⭐\n3. ⭐⭐⭐\n4. ⭐⭐⭐⭐\n5. ⭐⭐⭐⭐⭐',
}

COMMENT_ASK = {
    'en': 'CON Add a comment?\n1. Yes\n2. No',
    'sw': 'CON Ongeza maoni?\n1. Ndio\n2. Hapana',
    'sheng': 'CON Ongeza comment?\n1. Ndio\n2. Hapana',
    'ki': 'CON Ongerera ũgwũrio?\n1. Ĩĩ\n2. Aca',
}

TYPE_REVIEW = {
    'en': 'CON Type your review',
    'sw': 'CON Andika maoni yako',
    'sheng': 'CON Andika review yako',
    'ki': 'CON Andĩka ũguũrio waku',
}

THANK_YOU_REVIEW = {
    'en': 'END Thanks for your review!',
    'sw': 'END Asante kwa maoni yako!',
    'sheng': 'END Asante kwa review yako!',
    'ki': 'END Nĩ ngatho nĩ ũguũrio waku!',
}

# builds one combined, no-duplicates company list per sector, used by the review flow
ALL_COMPANIES = {}
for (sector, tier), names in COMPANIES.items():
    ALL_COMPANIES.setdefault(sector, [])
    for name in names:
        if name not in ALL_COMPANIES[sector]:
            ALL_COMPANIES[sector].append(name)

# ---------------------------------------------------------------------------
# CLAIMS_PAID -- the "report card" number for the app's home/sector/company
# pages. These are placeholder figures for the demo; swap in real
# claim-settlement data (from IRA reports or insurer disclosures) before
# presenting this as fact to real users.
# ---------------------------------------------------------------------------
CLAIMS_PAID = {
    ("car", "Kenya Orient"): 78, ("car", "Directline"): 74,
    ("car", "Madison"): 83, ("car", "CIC"): 85,
    ("car", "Jubilee"): 91, ("car", "Britam"): 88,
    ("farm", "Kenya Orient"): 80, ("farm", "APA"): 86,
    ("farm", "CIC"): 84, ("farm", "Britam"): 87,
    ("farm", "Jubilee"): 92, ("farm", "Sprout-backed"): 89,
    ("health", "AAR"): 90, ("health", "Jubilee"): 93,
    ("health", "CIC"): 85, ("health", "Britam"): 88,
    ("life", "Old Mutual"): 87, ("life", "Kenindia"): 79,
    ("life", "Britam"): 88, ("life", "ICEA Lion"): 90,
    ("life", "Jubilee"): 92,
    ("property", "CIC"): 84, ("property", "APA"): 82,
    ("property", "Madison"): 80, ("property", "Heritage"): 86,
    ("property", "Jubilee"): 91, ("property", "Britam"): 88,
    ("travel", "Resolution"): 81, ("travel", "First Assurance"): 83,
    ("travel", "Jubilee"): 90, ("travel", "CIC"): 85,
    ("travel", "AAR"): 89, ("travel", "Britam"): 87,
}

SECTOR_LABELS = {
    "car": "Car",
    "farm": "Farm",
    "health": "Health",
    "life": "Life",
    "property": "Property",
    "travel": "Travel",
}

TIER_LABELS = {
    "1": "Budget",
    "2": "Mid-range",
    "3": "Premium",
}


def get_sector_packages(sector, lang=DEFAULT_LANG):
    packages = []
    for tier, label in TIER_LABELS.items():
        companies = COMPANIES.get((sector, tier), [])
        packages.append({
            "tier": tier,
            "label": label,
            "price": PRICE_RANGES.get((sector, tier), "N/A"),
            "summary": TIER_INFO[lang].get((sector, tier), ""),
            "companies": companies,
        })
    return packages


def get_company_packages(sector, company, lang=DEFAULT_LANG):
    packages = []
    for package in get_sector_packages(sector, lang):
        if company in package["companies"]:
            packages.append(package)
    return packages


@app.route('/ussd', methods=['POST', 'GET'])
def ussd_callback():
    text = request.values.get('text', '')
    phone_number = request.values.get('phoneNumber', '')
    parts = text.split('*') if text != '' else []
    level = len(parts)

    if text == '':
        response = 'CON Welcome\n1. English\n2. Kiswahili\n3. Sheng\n4. Gikuyu'
        return response

    lang = lang_of(parts)

    if level == 1:
        response = SERVICE_MENU[lang]

    elif level == 2 and parts[1] == '0':
        response = EXIT_TEXT[lang]

    elif level == 2 and parts[1] == '1':
        response = 'END ' + LEARN_TEXT[lang]

    elif level == 2 and parts[1] == '2':
        response = ASK_WORD[lang]

    elif level == 3 and parts[1] == '2':
        word = parts[2].strip().lower()
        meaning = WORDS[lang].get(word, WORD_NOT_FOUND[lang])
        response = 'END ' + meaning

    elif level == 2 and parts[1] == '3':
        response = SECTOR_MENU[lang]

    elif level == 3 and parts[1] == '3':
        response = TIER_MENU[lang]

    elif level == 4 and parts[1] == '3':
        sector = SECTOR_KEYS.get(parts[2], 'car')
        tier = parts[3]
        price = PRICE_RANGES.get((sector, tier), "N/A")
        companies = COMPANIES.get((sector, tier), [])
        lines = [f"{i+1}. {name}" for i, name in enumerate(companies)]
        label = {
            'en': 'Choose a company:',
            'sw': 'Chagua kampuni:',
            'sheng': 'Chagua kampuni:',
            'ki': 'Thuura kambuni:',
        }[lang]
        response = f'CON Est. price: {price}\n{label}\n' + '\n'.join(lines)

    elif level == 5 and parts[1] == '3':
        sector = SECTOR_KEYS.get(parts[2], 'car')
        tier = parts[3]
        info = TIER_INFO[lang][(sector, tier)]
        response = 'END ' + info

    elif level == 2 and parts[1] == '4':
        response = SECTOR_MENU[lang]

    elif level == 3 and parts[1] == '4':
        sector = SECTOR_KEYS.get(parts[2], 'car')
        steps = CLAIMS_STEPS[lang][sector]
        response = 'END ' + steps

    elif level == 2 and parts[1] == '5':
        response = SECTOR_MENU[lang]

    elif level == 3 and parts[1] == '5':
        sector = SECTOR_KEYS.get(parts[2], 'car')
        names = ALL_COMPANIES.get(sector, [])
        lines = [f"{i+1}. {name}" for i, name in enumerate(names)]
        label = {
            'en': 'Choose a company:',
            'sw': 'Chagua kampuni:',
            'sheng': 'Chagua kampuni:',
            'ki': 'Thuura kambuni:',
        }[lang]
        response = f'CON {label}\n' + '\n'.join(lines)

    elif level == 4 and parts[1] == '5':
        response = RATING_MENU[lang]

    elif level == 5 and parts[1] == '5':
        response = COMMENT_ASK[lang]

    elif level == 6 and parts[1] == '5':
        if parts[5] == '2':
            sector = SECTOR_KEYS.get(parts[2], 'car')
            names = ALL_COMPANIES.get(sector, [])
            company_index = int(parts[3]) - 1
            company = names[company_index] if 0 <= company_index < len(names) else "Unknown"
            rating = parts[4]
            add_review(phone_number, sector, company, rating, "")
            response = THANK_YOU_REVIEW[lang]
        else:
            response = TYPE_REVIEW[lang]

    elif level == 7 and parts[1] == '5':
        sector = SECTOR_KEYS.get(parts[2], 'car')
        names = ALL_COMPANIES.get(sector, [])
        company_index = int(parts[3]) - 1
        company = names[company_index] if 0 <= company_index < len(names) else "Unknown"
        rating = parts[4]
        comment = parts[6].strip()
        add_review(phone_number, sector, company, rating, comment)
        response = THANK_YOU_REVIEW[lang]

    else:
        response = {
            'en': 'END Invalid selection. Please try again.',
            'sw': 'END Chaguo si sahihi. Tafadhali jaribu tena.',
            'sheng': 'END Hio si sahii. Try tena.',
            'ki': 'END Ũthuũri ũyũ ti wa nema. Geria rĩngĩ.',
        }[lang]

    return response


@app.route('/')
def home():
    sectors = list(SECTOR_KEYS.values())
    glossary = [{"word": word, "meaning": meaning} for word, meaning in WORDS[DEFAULT_LANG].items()]
    return render_template(
        'home.html',
        sectors=sectors,
        sector_labels=SECTOR_LABELS,
        learn_text=LEARN_TEXT[DEFAULT_LANG],
        glossary=glossary,
    )


@app.route('/sector/<sector>')
def sector_page(sector):
    companies = ALL_COMPANIES.get(sector, [])
    company_data = []
    for name in companies:
        claims_paid = CLAIMS_PAID.get((sector, name), 0)
        average, count = get_average_rating(sector, name)
        company_data.append({
            "name": name,
            "claims_paid": claims_paid,
            "average": average if average else 0,
            "review_count": count
        })
    return render_template(
        'sector.html',
        sector=sector,
        sector_label=SECTOR_LABELS.get(sector, sector.title()),
        companies=company_data,
        packages=get_sector_packages(sector),
        claims_steps=CLAIMS_STEPS[DEFAULT_LANG].get(sector, ""),
    )


@app.route('/company/<sector>/<company>')
def company_page(sector, company):
    claims_paid = CLAIMS_PAID.get((sector, company), 0)
    average, count = get_average_rating(sector, company)
    reviews = get_reviews(sector, company)
    community_percent = round((average / 5) * 100) if average else 0
    return render_template(
        'company.html',
        sector=sector,
        company=company,
        sector_label=SECTOR_LABELS.get(sector, sector.title()),
        claims_paid=claims_paid,
        average=average,
        review_count=count,
        community_percent=community_percent,
        reviews=reviews,
        packages=get_company_packages(sector, company),
        claims_steps=CLAIMS_STEPS[DEFAULT_LANG].get(sector, ""),
        review_status=request.args.get("review"),
    )


@app.route('/company/<sector>/<company>/reviews', methods=['POST'])
def add_company_review(sector, company):
    username = request.form.get("username", "").strip()
    rating = request.form.get("rating", "").strip()
    comment = request.form.get("comment", "").strip()

    if not username or rating not in {"1", "2", "3", "4", "5"}:
        return redirect(url_for('company_page', sector=sector, company=company, review="missing"))

    add_app_review(username, sector, company, rating, comment)
    return redirect(url_for('company_page', sector=sector, company=company, review="added"))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
