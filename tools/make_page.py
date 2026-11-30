"""make_page - owner 17 Nov: "for chennai i want the same like kovai minnal ... when we create new pages then follow it".

A new Minnal page = a COPY of this repo (Kovai Minnal) with only the district's words / values changed - the reference's way
(news360-tn runs Coimbatore, Tirupur, Salem, Erode, Karur, Trichy, Namakkal as copies of one code). Values come from
districts/districts.json (the page) + districts/locations.json (place ids) + the PAGE dict below (ids found with the bot token).

  python tools/make_page.py chennai ~/chennaiminnal-autopost        # writes the copy (the folder must not exist)

What changes (everything else is byte-identical to Kovai):
  - names / handle / hashtags / follow lines / Cloudinary folder / bot name / repo name  (districts/pipeline.swaps - the table
    the Chennai engine has used live since 13 Nov, + branding)
  - research_free/allnews.py district lists (places, other districts, searches) - the engine's own values
  - poster/config.json page values (Instagram account id, Facebook page id, hashtags, place ids); no district engine
  - files named after the page (kit/logo_<key>.png ...), the page's logo
  - state: none of Kovai's; the page's power-cut memory and Facebook record come from districts/state/<key>/;
    START_AT = now (older news never posts); NO LIVE / ENABLED file (switched on at the cutover)
Left out of a copy: the district engine (districts/, district_powercut.yml, Code.districts.gs, make_bridge.py), Kovai's state.
"""
import ast, json, re, shutil, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "districts"), str(ROOT / "research_free"), str(ROOT / "poster")]
IST = timezone(timedelta(hours=5, minutes=30))

# a power-cut-only page runs these workflows only (powercut.yml finds + writes + starts post.yml; comments; Cloudinary clean-up; tests)
POWERCUT_JOBS = ["powercut.yml", "post.yml", "comments.yml", "insights.yml", "cloudclean.yml", "tests.yml"]      # owner 19 Nov: "add insight also"

# found with the minnal-bot token (me/accounts, 17 Nov): the page's Facebook page id; Instagram id is in districts.json
PAGE = {"chennai": {"fb_page_id": "1450975134763291", "repo": "nithiyananthamQA/chennaiminnal-autopost", "folder": "chennaiminnal",
                    "bot": "chennaiminnal-bot"},
        # owner 19 Nov: "pages for only the powercut for that particular city" - the same code, but only the power-cut jobs run (`jobs`:
        # the only workflows the timer starts and GitHub keeps on); its OWN Apps Script + Sheet (BRIDGE_URL) and its OWN Meta app token
        # (IG_SYSTEM_TOKEN secret, `own_token`: never the Minnal bridge's shared token) - a problem on one page never reaches another.
        # Ids filled when the owner has made the Facebook page + Instagram (empty = not yet).
        "salem": {"fb_page_id": "1415768578293777", "ig_user_id": "17841453291685225", "handle": "salem_minnal",      # 19 Nov, salem-bot token
                  "repo": "nithiyananthamQA/salemminnal-autopost", "folder": "salemminnal",
                  "bot": "salemminnal-bot", "own_token": True, "ref": "news360-tn/salem360-autopost",
                  "jobs": POWERCUT_JOBS},
        # owner 30 Nov: Tiruvallur is a POWER-CUT page ("salem also use the seperate ai setup becuase there is more to come unders this
        # powercut") - it was planned as full news on 20 Nov. All power-cut pages share ONE separate AI set (.env POWERCUT_*) and ONE Apps
        # Script (apps_script/Code.powercut.gs = Salem's own script, same URL; the page is the key's ending). The reference has no Tiruvallur
        # page (no `ref`). Runs on the owner's Cloudflare account, never on GitHub Actions.
        "tiruvallur": {"fb_page_id": "1455129871018647", "ig_user_id": "",      # 20 Nov: Facebook page made by Claude (profile 61596457243906)
                       "handle": "tiruvallur_minnal",
                       "dinamani": "edition-chennai/thiruvallur",      # 30 Nov: Dinamani files Tiruvallur under its Chennai edition
                       "repo": "nithiyananthamQA/tiruvallurminnal-autopost", "folder": "tiruvallurminnal",
                       "bot": "tiruvallurminnal-bot", "own_token": True, "jobs": POWERCUT_JOBS,
                       "live": False},      # owner 20 Nov: "dont live as of now ... only finish setups" - no job runs (timer, sync) until True
        # owner 30 Nov (docs/NEW_PAGE.md): power-cut page, common set. Made by the fast runbook; runs only on Cloudflare.
        "madurai": {"fb_page_id": "1497938096737563", "ig_user_id": "17841434599398334", "handle": "madurai_minnal", "repo": "nithiyananthamQA/maduraiminnal-autopost",
                    "folder": "maduraiminnal", "bot": "maduraiminnal-bot", "own_token": True, "jobs": POWERCUT_JOBS, "live": False}}

# owner 18 Nov ("chennai is the most populated city ... add even more small areas", suburbs: yes): the copy had only "சென்னை" as a
# place word, so the page could not tell a Chennai area story from a state story datelined Chennai, and every pin said "சென்னை".
# Chennai city + its small areas + the suburbs people call Chennai (Tambaram, Avadi, Pallavaram, Chromepet, Poonamallee ...).
# Names that are also towns elsewhere (திருமங்கலம், கே.கே.நகர், எம்.ஜி.ஆர். நகர், அசோக் நகர், பாடி, அக்கரை) are left out.
AREAS = {"chennai": {
    "ta": ["சென்னை", "மெட்ராஸ்", "எழும்பூர்", "சென்ட்ரல்", "பாரிமுனை", "பிராட்வே", "ஜார்ஜ் டவுன்", "மண்ணடி", "சவுகார்பேட்டை", "சௌகார்பேட்டை",
           "வேப்பேரி", "புரசைவாக்கம்", "கீழ்ப்பாக்கம்", "அயனாவரம்", "பெரம்பூர்", "ஓட்டேரி", "புளியந்தோப்பு", "வியாசர்பாடி", "கொடுங்கையூர்",
           "கொருக்குப்பேட்டை", "தண்டையார்பேட்டை", "வண்ணாரப்பேட்டை", "ராயபுரம்", "காசிமேடு", "திருவொற்றியூர்", "எண்ணூர்", "மணலி", "மாதவரம்",
           "புழல்", "செங்குன்றம்", "ரெட்ஹில்ஸ்", "மூலக்கடை", "கொளத்தூர்", "வில்லிவாக்கம்", "அண்ணா நகர்", "அமைந்தகரை", "அரும்பாக்கம்",
           "கோயம்பேடு", "முகப்பேர்", "அம்பத்தூர்", "அயப்பாக்கம்", "திருமுல்லைவாயல்", "ஆவடி", "பட்டாபிராம்", "திருநின்றவூர்", "பூந்தமல்லி",
           "பூவிருந்தவல்லி", "திருவேற்காடு", "மதுரவாயல்", "வளசரவாக்கம்", "போரூர்", "ராமாபுரம்", "நெற்குன்றம்", "விருகம்பாக்கம்", "சாலிகிராமம்",
           "வடபழனி", "கோடம்பாக்கம்", "மேற்கு மாம்பலம்", "மாம்பலம்", "தி.நகர்", "தி. நகர்", "தியாகராய நகர்", "சைதாப்பேட்டை", "நந்தனம்",
           "தேனாம்பேட்டை", "நுங்கம்பாக்கம்", "சூளைமேடு", "ஆயிரம் விளக்கு", "சேப்பாக்கம்", "திருவல்லிக்கேணி", "மயிலாப்பூர்", "மந்தைவெளி",
           "ராயப்பேட்டை", "ஆழ்வார்பேட்டை", "அடையாறு", "அடையார்", "பெசன்ட் நகர்", "சாந்தோம்", "பட்டினப்பாக்கம்", "கோட்டூர்புரம்", "கிண்டி",
           "ஈக்காட்டுத்தாங்கல்", "ஆலந்தூர்", "பரங்கிமலை", "நங்கநல்லூர்", "ஆதம்பாக்கம்", "மடிப்பாக்கம்", "வேளச்சேரி", "தரமணி", "திருவான்மியூர்",
           "கொட்டிவாக்கம்", "பாலவாக்கம்", "நீலாங்கரை", "ஈஞ்சம்பாக்கம்", "உத்தண்டி", "கானத்தூர்", "துரைப்பாக்கம்", "பெருங்குடி", "கந்தன்சாவடி",
           "சோழிங்கநல்லூர்", "செம்மஞ்சேரி", "நாவலூர்", "சிறுசேரி", "கேளம்பாக்கம்", "பள்ளிக்கரணை", "மேடவாக்கம்", "ஜல்லடியன்பேட்டை",
           "கோவிலம்பாக்கம்", "கீழ்க்கட்டளை", "மீனம்பாக்கம்", "பல்லாவரம்", "குரோம்பேட்டை", "தாம்பரம்", "சேலையூர்", "சிட்லபாக்கம்", "பம்மல்",
           "அனகாபுத்தூர்", "பொழிச்சலூர்", "பெருங்களத்தூர்", "வண்டலூர்", "ஊரப்பாக்கம்", "கூடுவாஞ்சேரி", "முடிச்சூர்", "குன்றத்தூர்", "மாங்காடு",
           "ஐயப்பன்தாங்கல்", "காட்டுப்பாக்கம்", "மெரினா", "கிழக்கு கடற்கரை சாலை", "ஓ.எம்.ஆர்", "அண்ணா சாலை", "ஜி.எஸ்.டி. சாலை", "மீஞ்சூர்",
           "நந்தம்பாக்கம்", "திருநீர்மலை", "நெசப்பாக்கம்"],
    # city services: a story about them is Chennai news even without an area name
    "services": ["சென்னை மாநகராட்சி", "மாநகராட்சி மேயர்", "மெட்ரோ ரயில்", "மெட்ரோ குடிநீர்", "சென்னை குடிநீர் வாரியம்", "மாநகர பேருந்து",
                 "எம்டிசி", "புறநகர் ரயில்", "மின்சார ரயில்", "சென்னை காவல்", "சென்னை போலீஸ்", "சென்னை விமான நிலைய", "சென்னை துறைமுக",
                 "சென்னை சூப்பர் கிங்ஸ்", "சேப்பாக்கம் மைதான"],
    "en": ["Chennai", "Madras", "Egmore", "Parrys", "Broadway", "George Town", "Mannady", "Sowcarpet", "Vepery", "Purasawalkam", "Kilpauk",
           "Ayanavaram", "Perambur", "Otteri", "Pulianthope", "Vyasarpadi", "Kodungaiyur", "Korukkupet", "Tondiarpet", "Washermanpet",
           "Royapuram", "Kasimedu", "Tiruvottiyur", "Thiruvottiyur", "Ennore", "Manali", "Madhavaram", "Puzhal", "Redhills", "Red Hills",
           "Kolathur", "Villivakkam", "Anna Nagar", "Aminjikarai", "Arumbakkam", "Koyambedu", "Mogappair", "Ambattur", "Ayapakkam",
           "Thirumullaivoyal", "Avadi", "Pattabiram", "Thiruninravur", "Poonamallee", "Thiruverkadu", "Maduravoyal", "Valasaravakkam",
           "Porur", "Ramapuram", "Nerkundram", "Virugambakkam", "Saligramam", "Vadapalani", "Kodambakkam", "West Mambalam", "T Nagar",
           "T. Nagar", "Saidapet", "Nandanam", "Teynampet", "Nungambakkam", "Choolaimedu", "Chepauk", "Triplicane", "Mylapore",
           "Mandaveli", "Royapettah", "Alwarpet", "Adyar", "Besant Nagar", "Santhome", "Pattinapakkam", "Kotturpuram", "Guindy",
           "Ekkaduthangal", "Alandur", "St Thomas Mount", "Nanganallur", "Adambakkam", "Madipakkam", "Velachery", "Taramani",
           "Thiruvanmiyur", "Kottivakkam", "Palavakkam", "Neelankarai", "Injambakkam", "Uthandi", "Kanathur", "Thoraipakkam",
           "Perungudi", "Kandanchavadi", "Sholinganallur", "Semmancheri", "Navalur", "Siruseri", "Kelambakkam", "Pallikaranai",
           "Medavakkam", "Kovilambakkam", "Keelkattalai", "Meenambakkam", "Pallavaram", "Chromepet", "Tambaram", "Selaiyur",
           "Chitlapakkam", "Pammal", "Anakaputhur", "Pozhichalur", "Perungalathur", "Vandalur", "Urapakkam", "Guduvanchery",
           "Mudichur", "Kundrathur", "Mangadu", "Iyyappanthangal", "Kattupakkam", "Marina", "Anna Salai", "Minjur", "Nandambakkam"],
    # municipal bodies / big suburbs: a power-cut notice filed under Chengalpattu / Tiruvallur passes with one of these in its title
    "section": ["சென்னை", "தாம்பரம்", "ஆவடி", "பல்லாவரம்", "குரோம்பேட்டை", "பூந்தமல்லி", "அம்பத்தூர்", "திருவொற்றியூர்", "மாதவரம்",
                "சோழிங்கநல்லூர்", "போரூர்", "வேளச்சேரி", "பெருங்களத்தூர்", "வண்டலூர்", "கூடுவாஞ்சேரி", "குன்றத்தூர்", "மாங்காடு", "செங்குன்றம்"],
    # state politics datelined Chennai is not Chennai news (21:00 list 17 Nov: TVK / Mekedatu / Thiruparankundram statements)
    "politics": ["தவெக", "திமுக", "அதிமுக", "பாஜக", "காங்கிரஸ்", "நாம் தமிழர்", "பாமக", "விசிக", "மதிமுக", "தேமுதிக", "சட்டப்பேரவை",
                 "தலைமைச் செயலக", "ஆளுநர்"],
},
    # owner 20 Nov: Tiruvallur district = 9 taluks since the 2018 Chennai expansion - Avadi, Poonamallee, Tiruvallur,
    # Uthukottai, Ponneri, Gummidipoondi, Tiruttani, Pallipattu, R.K. Pet. Avadi / Poonamallee / Thiruverkadu / Minjur / Redhills are in
    # Chennai's list too (the suburbs people call Chennai) - owner 20 Nov: such news goes on both pages. Names that are also towns
    # elsewhere (திருவாலங்காடு, பூண்டி alone, அத்திப்பட்டு, வல்லூர், ஆரம்பாக்கம்) are left out.
    "tiruvallur": {
        "ta": ["திருவள்ளூர்", "திருவள்ளுர்", "ஆவடி", "பட்டாபிராம்", "திருநின்றவூர்", "திருமுல்லைவாயல்", "திருமுல்லைவாயில்", "கோவில்பதாகை",
               "மிட்டனமல்லி", "நெமிலிச்சேரி", "பூந்தமல்லி", "பூவிருந்தவல்லி", "திருவேற்காடு", "திருமழிசை", "ஐயப்பன்தாங்கல்", "நசரத்பேட்டை",
               "வேலப்பன்சாவடி", "குமணன்சாவடி", "வெள்ளவேடு", "மணவாளநகர்", "மணவாள நகர்", "காக்களூர்", "புட்லூர்", "திருப்பாச்சூர்",
               "செவ்வாப்பேட்டை", "வேப்பம்பட்டு", "கடம்பத்தூர்", "பெரியபாளையம்", "ஊத்துக்கோட்டை", "தாமரைப்பாக்கம்", "பொன்னேரி", "மீஞ்சூர்",
               "பழவேற்காடு", "கும்மிடிப்பூண்டி", "கும்மிடிபூண்டி", "கவரைப்பேட்டை", "எளாவூர்", "சோழவரம்", "காட்டுப்பள்ளி", "செங்குன்றம்",
               "திருத்தணி", "பள்ளிப்பட்டு", "ஆர்.கே.பேட்டை", "ஆர்.கே. பேட்டை", "ஆர்கே பேட்டை", "பொதட்டூர்பேட்டை", "கனகம்மாசத்திரம்"],
        # district services / landmarks: a story about them is Tiruvallur news even without a town name
        "services": ["ஆவடி மாநகராட்சி", "ஆவடி காவல் ஆணையரக", "திருத்தணி முருகன்", "வீரராகவ பெருமாள்", "பூண்டி ஏரி", "புழல் ஏரி", "சோழவரம் ஏரி",
                     "பழவேற்காடு ஏரி", "கும்மிடிப்பூண்டி சிப்காட்", "காமராஜர் துறைமுக", "காட்டுப்பள்ளி துறைமுக", "கனரக வாகன தொழிற்சாலை",
                     "பெரியபாளையம் பவானி அம்மன்"],
        "en": ["Tiruvallur", "Thiruvallur", "Avadi", "Pattabiram", "Thiruninravur", "Tirunindravur", "Thirumullaivoyal", "Poonamallee",
               "Thiruverkadu", "Tiruverkadu", "Thirumazhisai", "Iyyappanthangal", "Nazarethpet", "Velappanchavadi", "Kumananchavadi",
               "Manavalanagar", "Kakkalur", "Putlur", "Sevvapet", "Veppampattu", "Kadambathur", "Periyapalayam", "Uthukottai", "Ponneri",
               "Minjur", "Pulicat", "Pazhaverkadu", "Gummidipoondi", "Kavaraipettai", "Elavur", "Sholavaram", "Kattupalli", "Red Hills",
               "Redhills", "Tiruttani", "Thiruttani", "Pallipattu", "R.K. Pet", "RK Pet", "Pothatturpet", "Nemilichery", "Thamaraipakkam"],
        # a power-cut notice filed under Chennai / a state-wide list passes with one of these in its title (the big towns of the district)
        "section": ["திருவள்ளூர்", "ஆவடி", "பூந்தமல்லி", "பொன்னேரி", "கும்மிடிப்பூண்டி", "திருத்தணி", "திருவேற்காடு", "மீஞ்சூர்"],
        # "சென்னையை அடுத்த ஆவடியில்" (Avadi, near Chennai) is how the papers write Tiruvallur news: these words are taken out before the
        # other-district / state check (CITY_ROADS), else every such story counted as Chennai news and never made a round's top
        "roads": ["சென்னையை அடுத்துள்ள", "சென்னையை அடுத்த", "சென்னை அருகே", "சென்னை அருகில்", "சென்னை புறநகர்", "சென்னை-திருவள்ளூர்",
                  "சென்னை - திருவள்ளூர்", "சென்னை-திருப்பதி", "சென்னை - திருப்பதி", "சென்னை-பெங்களூரு", "சென்னை - பெங்களூரு",
                  "சென்னை-கொல்கத்தா", "சென்னை - கொல்கத்தா", "சென்னை வெளிவட்ட சாலை", "சென்னை புறவழிச்சாலை", "near Chennai"],
    },
    # owner 30 Nov: "each district antha antha oorlam add pannu ... chinna oora vitrukalam ... thappana oora add panna koodathu". Sources: the
    # district's 11 taluks, 3 municipalities, 9 town panchayats and 13 unions, the city's own areas, and every village of Madurai's own
    # EB notices (27 Oct - 30 Nov) that no other district's notice names. Names other districts share (புதுப்பட்டி, கோவில்பட்டி, விக்கிரமங்கலம்,
    # ஆனையூர், மீனாட்சிபுரம் ...) are left out; a notice of Madurai's own paper page passes without them.
    "madurai": {
        "ta": ["மதுரை", "மேலூர்", "திருமங்கலம்", "உசிலம்பட்டி", "வாடிப்பட்டி", "வாடிபட்டி", "பேரையூர்", "கள்ளிக்குடி", "கள்ளிகுடி",
               "திருப்பரங்குன்றம்", "அலங்காநல்லூர்", "சோழவந்தான்", "டி.கல்லுப்பட்டி", "டி. கல்லுப்பட்டி", "தே.கல்லுப்பட்டி", "தே. கல்லுப்பட்டி",
               "எழுமலை", "பாலமேடு", "பரவை", "வெள்ளாளப்பட்டி", "கொட்டாம்பட்டி", "செல்லம்பட்டி", "சேடபட்டி", "சேடப்பட்டி", "தல்லாகுளம்",
               "மாட்டுத்தாவணி", "கோரிப்பாளையம்", "சிம்மக்கல்", "அரசரடி", "காளவாசல்", "பழங்காநத்தம்", "பெத்தானியாபுரம்", "எல்லீஸ் நகர்",
               "எல்லீஸ்நகர்", "பொன்மேனி", "ஜெய்ஹிந்த்புரம்", "அனுப்பானடி", "கீரைத்துறை", "முனிச்சாலை", "தத்தனேரி", "விளாங்குடி", "கூடல்நகர்",
               "கூடல் நகர்", "ஐயர்பங்களா", "அய்யர்பங்களா", "நாகனாகுளம்", "திருப்பாலை", "ஊமச்சிகுளம்", "கடச்சனேந்தல்", "ஒத்தக்கடை", "யானைமலை",
               "உத்தங்குடி", "வண்டியூர்", "கருப்பாயூரணி", "வரிச்சியூர்", "சிலைமான்", "விரகனூர்", "ஐராவதநல்லூர்", "வில்லாபுரம்", "அவனியாபுரம்",
               "ஹார்விபட்டி", "தனக்கன்குளம்", "தோப்பூர்", "நிலையூர்", "கப்பலூர்", "பசுமலை", "நாகமலை", "துவரிமான்", "கோச்சடை", "மேலக்கால்",
               "அழகர்கோவில்", "அழகர்கோயில்", "அழகர் கோவில்", "அழகர் கோயில்", "மேலமடை", "கோமதிபுரம்", "மாடக்குளம்", "விராட்டிபத்து", "சம்மட்டிபுரம்",
               "ஆரப்பாளையம்", "மாகாளிப்பட்டி", "நரிமேடு", "நெல்பேட்டை", "சமயநல்லூர்", "செக்கானூரணி", "கருமாத்தூர்", "கொக்குளம்", "நாட்டாமங்கலம்",
               "வாலாந்தூர்", "சாப்டூர்", "கோ.புதூர்", "கே.புதூர்", "அங்கப்பண்கோட்டை", "அதிகாரிபட்டி", "அத்திபட்டி", "அம்பட்டையன்பட்டி",
               "அம்பட்டையம்பட்டி", "அம்பலகாரப்பட்டி", "அம்பலத்தடி", "அயோத்திபட்டி", "அய்யனகவுண்டம்பட்டி", "அய்யனார்குளம்", "அல்லிகுண்டம்",
               "ஆரியபட்டி", "ஆலங்கொட்டாரம்", "ஆவலசேரி", "இலந்தைகுளம்", "உச்சபட்டி", "உடன்காட்டுப்பட்டி", "உறங்கான்பட்டி", "உலகநேரி", "உலைப்பட்டி",
               "எர்ரம்பட்டி", "எலியார்பத்தி", "எழுவம்பட்டி", "கச்சைகட்டி", "கட்ராபாளையம்", "கண்மாய்பட்டி", "கன்னியம்பட்டி", "கரடிக்கல்",
               "கருங்காலக்குடி", "கரையிப்பட்டி", "கலுங்குப்பட்டி", "கல்புளிச்சான்பட்டி", "கள்ளர்மடம்", "கள்வேலிப்பட்டி", "கழுங்குபட்டி",
               "கிண்ணிமங்கலம்", "கீழநாப்பாளையம்", "கீழபெருமாள்பட்டி", "கீழவளவு", "குசவன்குண்டு", "குடிசேரி", "குட்டிமேய்க்கிப்பட்டி",
               "குட்லாடம்பட்டி", "குத்தாலக்குடி", "குப்பணம்பட்டி", "குப்பல்நத்தம்", "குறவகுடி", "குறவக்குடி", "குறவன்குளம்", "குறிச்சிபட்டி",
               "குலசேகரன்கோட்டை", "கூலாண்டிப்பட்டி", "கேத்துவார்பட்டி", "கொங்கம்பட்டி", "கொசவபட்டி", "கொட்டகுடி", "கொம்பாடி", "கோடநாயக்கன்பட்டி",
               "கோடாங்கிபட்டி", "கோட்டநத்தாம்பட்டி", "கோணபட்டி", "கோழிப்பட்டி", "சக்கரப்பநாயக்கனூர்", "சத்திரவெள்ளாளப்பட்டி", "சந்தைப்பட்டி",
               "சம்பக்குளம்", "சரந்தாங்கி", "சருகுவலையபட்டி", "சலுப்பபட்டி", "சாக்கலிப்பட்டி", "சாக்கிலிபட்டி", "சாணாம்பட்டி", "சிக்கம்பட்டி",
               "சித்தாலங்குடி", "சின்னக்கட்டளை", "சின்னபாலமேடு", "சிலையனேரி", "செக்கான்கோவில்பட்டி", "செட்டியூரணி", "செம்பரணி", "செம்புகுடிபட்டி",
               "செம்மினிபட்டி", "செல்லக்கவுண்டன்பட்டி", "சொக்கத்தேவன்பட்டி", "சோளங்குருணி", "ஜோதிநாயக்கனூர்", "ஜோதிமாணிக்கம்", "தனிச்சியம்",
               "தனியாமங்கலம்", "தர்மதானப்பட்டி", "தாடையம்பட்டி", "தாதகவுண்டன்பட்டி", "தாதப்பநாயக்கன்பட்டி", "தாதம்பட்டி", "திடியன்", "திருமாணிக்கம்",
               "திருமால்நத்தம்", "திருவாலவாயநல்லூர்", "தென்பழஞ்சி", "தேங்கல்பட்டி", "தேவசேரி", "தோடனேரி", "நடுமுதலைக்குளம்", "நரியம்பட்டி",
               "நாவினிபட்டி", "நெடுமதுரை", "பண்ணைக்குடி", "பதினெட்டாங்குடி", "பன்னியான்", "பரமன்பட்டி", "பாண்டாங்குடி", "பாப்பிநாயக்கன்பட்டி",
               "பாம்மனம்பட்டி", "பாரபத்தி", "பாலூத்துபட்டி", "பாலூத்துப்பட்டி", "பிரவியம்பட்டி", "பூச்சம்பட்டி", "பெரியஇலந்தைக்குளம்", "பெரியகட்டளை",
               "பெருங்காமநல்லூர்", "பொட்டப்பட்டி", "பொட்டுலுபட்டி", "பொதும்பு", "பொந்துகம்பட்டி", "மங்கல்ரேவு", "மணப்பச்சேரி", "மணல்மேட்டுப்பட்டி",
               "மம்மூட்டிபட்டி", "மறவர்ச்சாவடி", "மறவர்பட்டி", "மலம்பட்டி", "மாகாளிபட்டி", "மாணிக்கம்பட்டி", "மானூத்து", "மாலைப்பட்டி",
               "மாவிலிபட்டி", "மீனாட்சிபட்டி", "முடுவார்பட்டி", "முத்துசாமிபட்டி", "முலக்குறிச்சி", "மூணான்டிபட்டி", "மூனாண்டிபட்டி",
               "ராமநாயக்கன்பட்டி", "ராமையன்பட்டி", "வகுரணி", "வடபழஞ்சி", "வண்டப்புலி", "வண்ணாம்பாறைப்பட்டி", "வலங்காகுளம்", "வலங்கான்குளம்",
               "வலையங்குளம்", "வின்னகுடி", "வின்னக்குடி", "வீராளம்பட்டி", "வெள்ளநாயக்கம்பட்டி", "வெள்ளினிபட்டி", "வைகாசிப்பட்டி", "வையத்தான்",
               "வைரவநத்தம்"],
        "services": ["மதுரை மாநகராட்சி", "மீனாட்சி அம்மன் கோவில்", "மீனாட்சி அம்மன் கோயில்", "மீனாட்சி சுந்தரேசுவரர்", "மதுரை பெருநகர் மின்"],
        "en": ["Madurai", "Melur", "Thirumangalam", "Tirumangalam", "Usilampatti", "Vadipatti", "Peraiyur", "Kalligudi", "Thiruparankundram",
               "Tirupparankundram", "Alanganallur", "Sholavandan", "Cholavandan", "T.Kallupatti", "T. Kallupatti", "Ezhumalai", "Elumalai",
               "Palamedu", "Paravai", "Kottampatti", "Chellampatti", "Sedapatti", "Tallakulam", "Mattuthavani", "Goripalayam", "Simmakkal",
               "Arasaradi", "Kalavasal", "Palanganatham", "Bethaniapuram", "Ellis Nagar", "Ponmeni", "Jaihindpuram", "Anuppanadi", "Vilangudi",
               "Thiruppalai", "Oomachikulam", "Othakadai", "Vandiyur", "Karuppayurani", "Silaiman", "Viraganur", "Villapuram", "Avaniyapuram",
               "Thoppur", "Kappalur", "Pasumalai", "Nagamalai", "Kochadai", "Alagarkovil", "Azhagarkovil", "Samayanallur", "Chekkanurani",
               "Karumathur", "Arapalayam"],
        "section": ["மதுரை", "அலங்காநல்லூர்", "சோழவந்தான்", "திருப்பரங்குன்றம்", "உசிலம்பட்டி", "சமயநல்லூர்", "செக்கானூரணி"],
    }}

SKIP = re.compile(r"^(districts/|apps_script/Code\.(districts|powercut)\.gs$|\.github/workflows/district_powercut\.yml$|tests/test_district|"
                  r"tests/test_districts|tests/test_kovai_timer|tests/test_kovai_unified|research_free/archive/|research_free/results/|poster/insights/history\.json$|poster/fb_posted/|"
                  r"poster/prebuilt/|poster/fixed/|poster/queue|poster/story_shared\.json$|poster/comments_ignored\.json$|goldrate/state/posted_|"
                  r"rasipalan/state/|LIVE$|research_free/ENABLED$|\.last_check$|docs/(GO_LIVE_CHENNAI|KOVAI_AUDIT|SETUP_KOVAI_MINNAL)\.md$|"
                  r"brand/|tools/make_page\.py$|tools/make_brand\.py$|tools/meta_fb_token\.sh$|tools/sync_pages\.py$|tests/test_sync_pages\.py$|tests/test_powercut_bridge\.py$|tools/city_supply\.py$|tests/test_city_supply\.py$|docs/NEW_PAGE\.md$|tests/powercut_bridge_harness\.js$|workers/|tools/make_timer\.py$|tests/test_timer_worker\.py$)")
TEXT = re.compile(r"\.(py|yml|yaml|json|md|gs|txt|sh|html|css|js|cfg|toml)$|^[A-Z_]+$|^\.gitignore$")
# tests of Kovai's own places / city-only rule / the district engine: the word swap makes them meaningless on another page
KOVAI_ONLY_TESTS = {"test_regressions.py": ["test_posting_gate_city_only", "test_towns_outside_the_city_skipped", "test_places",
                                            "test_town_topic_tamil", "test_other_district_not_posted", "test_five_focused_hashtags",
                                            "test_list", "test_different_towns_are_different_news", "test_city_story_wins_a_tie",
                                            "test_same_cut", "test_other_day_or_other_areas_are_new_news"],
                    "test_powercut.py": ["test_shared_place_name_is_not_enough"]}
# 19 Nov: a page on the reference's own district lists (districts/ref_lists) refuses Kovai's places, as his own copy does - these
# tests use Coimbatore areas (Kalappatti, Sulur, a Coimbatore town in a Salem-district story) to stand for "our district"
REF_PLACE_TESTS = {"test_powercut.py": ["test_new_cut_once_and_never_late"],
                   "test_hold_before_posting.py": ["test_district_only_with_town_in_story_posts"],
                   "test_regressions.py": ["test_state_list_without_our_part_is_still_cut", "test_the_four_kinds_are_kept"]}
KEEP_ASIS = {"goldrate/state/history.json", "research_free/sources.json",      # sources.json: swapped by the engine's own rule below
             "poster/insights/reference_learned.json"}      # the reference page's insights (his own words, never swapped)


PAGE_TEST = '''"""tools/make_page.py: this page's own values (a copy of Kovai Minnal with the district's words)"""
import re, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "research_free"), str(ROOT / "poster")]
import allnews, post, validate      # noqa: E402


class PageValues(unittest.TestCase):
    def test_names(self):
        self.assertEqual(post.PAGE, "{key}")
        self.assertEqual(post.TAG, "{tag}")
        self.assertEqual(validate.LAST, "மேலும் செய்திகளுக்கு {name_ta} பக்கத்தை பின்தொடருங்கள்.")
        self.assertEqual(post.FOLLOW_LINE, validate.LAST)

    def test_own_district_only(self):
        self.assertTrue(allnews.has_place("{ta}யில் பேருந்து விபத்து"))
        self.assertTrue(allnews.other_district("கோவையில் பேருந்து விபத்து"))
        self.assertTrue(allnews.other_district("செங்கல்பட்டு அருகே விபத்து") or "{key}" == "chengalpattu")

    def test_area_news_in_state_news_out(self):      # owner 18 Nov: Chennai's real headlines (17 Nov list + its best reels)
        if "{key}" != "chennai":
            return
        own = ["சென்னையில் நாளை மிக கனமழை: ஆரஞ்ச் அலர்ட்", "வடபழனியில் பிரியாணி கடையில் தீ விபத்து", "தாம்பரம் அருகே லாரி மோதி இருவர் பலி",
               "சென்னையில் 1,610 தெருவிளக்குகள் எரியவில்லை", "வேளச்சேரியில் குடிநீர் விநியோகம் நிறுத்தம்", "அரும்பாக்கத்தில் பெண்ணுக்கு தொல்லை",
               "எண்ணூரில் பறவை மோதி ஆளில்லா விமானம் நொறுங்கியது", "கொருக்குப்பேட்டையில் போதை மாத்திரை விற்ற மூவர் கைது",
               "திருவான்மியூரில் டிஜிட்டல் மோசடி விழிப்புணர்வு", "அம்பத்தூர் அருகே லாரி மோதி மாணவி பலி", "ஆவடியில் வீட்டில் திருட்டு",
               "கூடுவாஞ்சேரி அருகே தகராறில் ஒருவர் உயிரிழப்பு", "ஓய்வுபெற்றார் தோனி! சென்னை சூப்பர் கிங்ஸ் ஆலோசகராக நியமனம்!",
               "மெட்ரோ ரயில் சேவை நாளை மாற்றம்", "குரோம்பேட்டையில் நாளை மின்தடை"]
        for t in own:
            self.assertTrue(allnews.has_place(t), t)
            self.assertFalse(allnews.outside_district(t), t)
        state = ["“சமூக நீதி என்ற பெயரில் மத அரசியல் செய்கிறதா தவெக அரசு?” - நயினார் நாகேந்திரன்",
                 "மேகேதாட்டு விவகாரத்தில் தமிழக அரசு ஏன் இன்னும் அனைத்துக்கட்சி கூட்டத்தை கூட்டவில்லை",
                 "திருச்செந்தூர் சூரசம்ஹார விவகாரம்: எடப்பாடி பழனிசாமி கண்டனம்", "“ரீல்ஸ் மோகத்தில் அமைச்சர்கள் காவல் நிலையங்களில் ஆய்வு செய்வது தவறு”"]
        for t in state:
            self.assertTrue(allnews.statewide(t) or allnews.outside_district(t), t)
        self.assertTrue(allnews.other_district("செங்கல்பட்டு அருகே விபத்து"))      # the far town stays another district
        self.assertTrue(len(allnews.COIMBATORE_WORDS) > 150)
        import sys as _s
        _s.path.insert(0, str(ROOT / "poster"))
        import freshness as F      # 19 Nov: the same cut from a second paper; the city name alone never makes two cuts one
        a_h, a_s = "சென்னையில் நாளை மின்தடை", "நாளை (நவம்பர் 21) வேளச்சேரி, தரமணி, அடையாறு பகுதிகளில் மின்தடை."
        self.assertTrue(F.same_cut_areas(a_h, a_s, "2026-11-20", "சென்னை: நாளை மின்தடை", "நாளை (நவம்பர் 21) அடையாறு, வேளச்சேரி பகுதிகள்.", "2026-11-20"))
        self.assertFalse(F.same_cut_areas(a_h, a_s, "2026-11-20", "சென்னையில் நாளை மின்தடை", "நாளை (நவம்பர் 21) தாம்பரம், குரோம்பேட்டை பகுதிகளில் மின்தடை.", "2026-11-20"))

    def test_tiruvallur_area_news(self):      # owner 20 Nov: "சென்னையை அடுத்த ஆவடியில்" is Tiruvallur news; Chennai city news is not
        if "{key}" != "tiruvallur":
            return
        own = ["ஆவடியில் லாரி மோதி இளைஞர் உயிரிழப்பு", "சென்னையை அடுத்த பூந்தமல்லியில் கடையில் தீ விபத்து",
               "சென்னை அருகே திருவேற்காட்டில் வீட்டில் திருட்டு", "திருத்தணி முருகன் கோயிலில் கிருத்திகை விழா",
               "பொன்னேரியில் நாளை மின்தடை", "கும்மிடிப்பூண்டி சிப்காட்டில் தொழிலாளி உயிரிழப்பு",
               "பழவேற்காடு ஏரியில் படகு கவிழ்ந்து மீனவர் மாயம்", "Avadi: lorry hits bike, youth dies"]
        for t in own:
            self.assertTrue(allnews.has_place(t), t)
            self.assertFalse(allnews.outside_district(t), t)
            self.assertFalse(allnews.statewide(t), t)
        for t in ["சென்னையில் நாளை மிக கனமழை: ஆரஞ்ச் அலர்ட்", "வடபழனியில் பிரியாணி கடையில் தீ விபத்து"]:
            self.assertFalse(allnews.has_place(t), t)
        self.assertTrue(allnews.statewide("சென்னையில் நாளை மிக கனமழை: ஆரஞ்ச் அலர்ட்"))
        self.assertTrue(allnews.other_district("தாம்பரத்தில் பேருந்து விபத்து: செங்கல்பட்டு போலீஸ் விசாரணை"))

    def test_no_kovai_name_left_in_code(self):
        out = subprocess.run(["grep", "-rIlE", "Kovai Minnal|கோவை மின்னல்|kovai_minnal|KovaiMinnal|kovaiminnal", str(ROOT), "--include=*.py",
                              "--include=*.yml", "--include=*.json", "--exclude-dir=fb_posted", "--exclude-dir=.git", "--exclude-dir=tests"],
                             capture_output=True, text=True).stdout.split()
        self.assertEqual(out, [])


if __name__ == "__main__":
    unittest.main()
'''

# the page's own look for the picture prompt (collect.py BRIEF_SYSTEM "CITY LOOK") - Kovai's names Coimbatore landmarks
CITY_LOOK = {"chennai": (
    "CITY LOOK (Chennai city): Koyambedu (CMBT) and Broadway bus terminuses with MTC buses, Anna Salai (Mount Road) and Kathipara with flyovers\n"
    " and heavy traffic, T. Nagar and Purasaiwalkam shopping streets, Ripon Building (Greater Chennai Corporation), Chennai Central and Egmore\n"
    " stations, Metro Rail and MRTS lines, Marina beach and the Cooum / Adyar rivers, IT corridor (OMR) offices, the port and Royapuram,\n"
    " TNEB substations and transformers on concrete poles; two-wheelers, autorickshaws, MTC and private buses; men in shirts with veshti or\n"
    " trousers, women in sarees or salwar; Tamil Nadu police in khaki; corporation workers; TNEB linemen.\n"),
    "madurai": (
    "CITY LOOK (Madurai): the four tall painted gopurams of the Meenakshi Amman temple above the Masi and Veli streets, the Vandiyur\n"
    " Teppakulam tank, Thirumalai Nayakkar Mahal arches, the Vaigai river with the Albert Victor bridge at Goripalayam, Mattuthavani and Periyar\n"
    " bus stands with TNSTC buses, Simmakkal and Town Hall Road shops, jasmine flower sellers, the Thiruparankundram and Yanaimalai rock hills,\n"
    " Alagarkovil foothills, villages of Melur, Usilampatti and Vadipatti with palm trees, paddy and tanks, TNEB substations and transformers on\n"
    " concrete poles; two-wheelers, autorickshaws, share autos; men in shirts with veshti or trousers, women in sarees or salwar; Tamil Nadu\n"
    " police in khaki; corporation workers; TNEB linemen.\n"),
    "tiruvallur": (
    "CITY LOOK (Tiruvallur district): Tiruvallur town with the Veeraraghava Perumal temple and its tank, the Tiruttani Murugan hill temple and its\n"
    " steps, Avadi and Pattabiram with suburban EMU trains and the Heavy Vehicles Factory walls, Poonamallee and Thiruverkadu on the busy\n"
    " Chennai-Bengaluru highway, Ponneri, Minjur and Pulicat lake with fishing boats, Gummidipoondi SIPCOT factories, Kattupalli port cranes and\n"
    " power-plant chimneys, Poondi and Puzhal reservoirs, paddy fields and village roads with palm trees, TNEB substations and transformers on\n"
    " concrete poles; two-wheelers, share autos, MTC and TNSTC buses; men in shirts with veshti or trousers, women in sarees or salwar; Tamil Nadu\n"
    " police in khaki; panchayat and municipality workers; TNEB linemen.\n")}


def ref_lists(key):
    """the reference's own values for this district (tools/ref_lists.py -> districts/ref_lists/<key>.json), or {}"""
    p = ROOT / "districts" / "ref_lists" / f"{key}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def page_values(key):
    import pipeline as PL
    d = PL.page(key)
    if PAGE[key].get("ig_user_id") is not None:
        d = dict(d, instagram={"user_id": PAGE[key]["ig_user_id"]})
    # owner 17 Nov "same like kovai minnal": Kovai's own closing lines with the page's name (never the old engine's news line)
    d = dict(d, follow_spoken=f"மேலும் செய்திகளுக்கு {d['name_ta']} பக்கத்தை பின்தொடருங்கள்.",
             follow_caption="உள்ளூர் செய்திகளுக்கு Follow செய்யுங்கள் 🙏", **PAGE[key])
    return d, PL


def branding(d):
    """Kovai Minnal's own names that districts/pipeline.swaps does not cover (handle, bot, repo, English capitals)"""
    return [("kovaiminnal-autopost", d["repo"].split("/")[1]), ("kovaiminnal-bot", d["bot"]), ("kovai_minnal", d["handle"]),
            ("KOVAI MINNAL", d["name_en"].upper()), ("KovaiMinnal", re.sub(r"[^A-Za-z0-9]", "", d["name_en"])),
            ("Kovai", d["en"]), ("kovai", d["key"]), ("KOVAI", d["en"].upper())]


REF_REPO = "news360-tn/coimbatore360-autopost"      # the reference's own repo name is never a word to swap (every page learns from it)


def swap_text(text, d, PL):
    text = text.replace(REF_REPO, "\x00REF\x00")
    for pat, rep in PL.swaps(d):
        text = re.sub(pat, lambda _m, r=rep: r, text)
    for a, b in branding(d):
        text = text.replace(a, b)
    return text.replace("\x00REF\x00", REF_REPO)


def set_assign_src(src, name, seg):
    """replace the whole top-level assignment `name = ...` with `name = <seg>` (the reference's own source text)"""
    t = ast.parse(src)
    for n in t.body:
        if isinstance(n, ast.Assign) and any(getattr(x, "id", "") == name for x in n.targets):
            lines = src.splitlines(keepends=True)
            return "".join(lines[:n.lineno - 1]) + f"{name} = {seg}      # {d_note}\n" + "".join(lines[n.end_lineno:])
    raise SystemExit(f"{name} not found")


def set_assign(src, name, value):
    """replace the whole top-level assignment `name = ...` with `name = <value>`"""
    t = ast.parse(src)
    for n in t.body:
        if isinstance(n, ast.Assign) and any(getattr(x, "id", "") == name for x in n.targets):
            lines = src.splitlines(keepends=True)
            new = f"{name} = {value!r}      # {d_note}\n"
            return "".join(lines[:n.lineno - 1]) + new + "".join(lines[n.end_lineno:])
    raise SystemExit(f"allnews.py: {name} not found")


d_note = ""


def powercut_values(src, key=""):
    """17 Nov: covaimail.com is a Coimbatore paper - not a power-cut source (or the 'own district page') of any other page.
    19 Nov: a district the reference runs takes HIS searches / papers / district page links (districts/ref_lists/<key>.json)."""
    ref = ref_lists(key).get("powercut") or {}
    if not ref:
        return src.replace(', "covaimail.com")', ")")
    global d_note
    d_note = f"the reference's own value ({ref_lists(key)['from']})"
    for name, seg in ref.items():
        src = set_assign_src(src, name, seg)
    return src


def allnews_values(src, d, PL):
    """the district lists, as the Chennai engine sets them (districts/pipeline.apply) - everything else in allnews.py stays Kovai's"""
    global d_note
    d_note = f"{d['name_en']}: tools/make_page.py"
    others = {k: x for k, x in PL.districts().items() if k != d["key"]}
    words = [d["ta"], d["en"]]
    vals = {
        "DISTRICT_SLUGS": (d["dinamalar"], d["key"]),
        "QUERIES": list(d["queries"]),
        "SITE_QUERIES": [d["ta"]],
        "COIMBATORE_WORDS": list(dict.fromkeys(words + (AREAS.get(d["key"], {}).get("ta") or []) + (AREAS.get(d["key"], {}).get("services") or [])
                                               + (AREAS.get(d["key"], {}).get("en") or []))),
        "TOWNS": [], "TOWN_ROADS": [], "CITY_ROADS": list(AREAS.get(d["key"], {}).get("roads") or []), "NOT_PLACE": [],
        "CITY_AREAS": [w for w in (AREAS.get(d["key"], {}).get("ta") or []) if w != d["ta"]],
        "OTHER_PLACES": [x["ta"] for x in others.values()] + ["கோவை", "கோயம்புத்தூர்"],
        "OTHER_EN": sorted({w for x in others.values() for w in (x["en"].lower(), x["dinamalar"]) if w.isalpha()} | {"coimbatore", "kovai"}),
        "SECTION_NAMES": tuple(AREAS.get(d["key"], {}).get("section") or (d["ta"],)),
        "OWN_NAMES": tuple(dict.fromkeys([d["ta"]] + (["மெட்ராஸ்"] if d["key"] == "chennai" else []))),      # 19 Nov: never an "area"
        "SITES": {k: v for k, v in ast.literal_eval(ast.get_source_segment(src, next(
            n for n in ast.parse(src).body if isinstance(n, ast.Assign) and any(getattr(x, "id", "") == "SITES" for x in n.targets))).split("=", 1)[1]).items()
                  if "covaimail" not in v},      # Kovai Mail is a Coimbatore paper
    }
    pol = AREAS.get(d["key"], {}).get("politics") or []
    if pol:
        seg = next(n for n in ast.parse(src).body if isinstance(n, ast.Assign) and any(getattr(x, "id", "") == "STATE_NEWS" for x in n.targets))
        vals["STATE_NEWS"] = list(dict.fromkeys(ast.literal_eval(ast.get_source_segment(src, seg).split("=", 1)[1]) + pol))
    for k, v in vals.items():
        src = set_assign(src, k, v)
    ref = ref_lists(d["key"])
    if ref.get("allnews"):      # 19 Nov: a district the reference runs - HIS own lists for it (tools/ref_lists.py), over the engine's
        d_note = f"{d['name_en']}: the reference's own value ({ref['from']})"
        for k, seg in ref["allnews"].items():
            src = set_assign_src(src, k, seg)
        d_note = f"{d['name_en']}: tools/make_page.py"
    for a, b in branding(d)[:5] + [("Kovai Minnal", d["name_en"]), ("கோவை மின்னல்", d["name_ta"])]:
        src = src.replace(a, b)      # names in comments / docstrings only - the lists of OTHER districts keep கோவை
    return src


def config_values(cfg, d, PL):
    cfg.pop("district_powercut", None)      # no district engine in a page copy
    if d.get("own_token"):      # owner 17/19 Nov: a new page = its own Meta app; the token is ONLY its own IG_SYSTEM_TOKEN secret
        cfg["instagram"] = {"api": "unified", "user_id": str(d["instagram"]["user_id"]), "shared_token_page": "",
                            "note": f"{d['name_en']}: Meta Unified login, its OWN Meta app token (GitHub secret IG_SYSTEM_TOKEN)"}
    else:
        cfg["instagram"] = {"api": "unified", "user_id": str(d["instagram"]["user_id"]), "shared_token_page": "chennai",
                            "note": f"{d['name_en']}: Meta Unified login, the one minnal-bot token (Minnal bridge / IG_SYSTEM_TOKEN)"}
    cfg["facebook"] = {"page_ids": {d["key"]: d["fb_page_id"]},
                       "note": f"{d['name_en']}: the Page token comes from the one minnal-bot token (no FB secrets)"}
    et = d["en_tag"]
    reach = cfg.get("reach") or {}
    reach.update({"hashtag_profiles": {d["tag"].lower(): {"page": d["tag"], "area": "#" + et, "news": f"#{et}News", "tamil": d["ta_tag"],
                                                          "fallback": f"#{et}News", "topic": {"power_cut": f"#{et}PowerCut", "weather": f"#{et}Rain"}}},
                  "place_tags": {}, "district_tag": "#" + et, "broad_tag": f"#{et}News"})
    cfg["reach"] = reach
    words, _ = PL.place_ids(d["key"], set())
    cfg["locations"] = words
    cfg["location_tags"] = bool(words)
    return cfg


def skip_tests(out, table, why):
    for tf, names in table.items():
        p = out / "tests" / tf
        t = p.read_text(encoding="utf-8")
        for nm in names:
            t, k = re.subn(rf"^(    def {nm}\(self)", lambda m: f'    @unittest.skip("{why}")\n' + m.group(1), t, count=1, flags=re.M)
            if not k:
                raise SystemExit(f"{tf}: {nm} not found")
        p.write_text(t, encoding="utf-8")


def paper_addresses(out, key, d):
    """30 Nov: the papers do not always spell a district as we do (Dinamalar: thiruvallur; our key: tiruvallur -> 404, the page never read
    its own Dinamalar list). Every Dinamalar / Dinamani address of the copy gets the paper's own name (7 districts differ)."""
    dm = d.get("dinamani") or f"edition-{d['dinamalar']}/{d['dinamalar']}"
    if d["dinamalar"] == key and not d.get("dinamani"):
        return
    pairs = [(rf"district-news-{key}\b", f"district-news-{d['dinamalar']}"),
             (rf"edition-(?:{key}/{key}|{d['dinamalar']}/{d['dinamalar']})\b", dm), (rf"\bedition-(?:{key}|{d['dinamalar']})(?![\w/])", dm)]
    post = out / "poster" / "post.py"      # the last gate before posting knows both spellings (else: "source filed under thiruvallur")
    src = post.read_text(encoding="utf-8")
    new, k = re.subn(r'^DISTRICTS = \(.*?\)', f'DISTRICTS = ("{d["dinamalar"]}", "{key}")', src, flags=re.M)
    if k != 1:
        raise SystemExit(f"poster/post.py: DISTRICTS not found ({k})")
    post.write_text(new, encoding="utf-8")
    reg = out / "tests" / "test_regressions.py"
    reg.write_text(reg.read_text(encoding="utf-8").replace(f'assertEqual("{key}", allnews.url_district(', f'assertEqual("{d["dinamalar"]}", allnews.url_district('), encoding="utf-8")
    for p in list(out.glob("research_free/*.py")) + list(out.glob("research_free/*.json")) + list(out.glob("tests/*.py")):
        t = p.read_text(encoding="utf-8")
        n = t
        for a, b in pairs:
            n = re.sub(a, b, n)
        if n != t:
            p.write_text(n, encoding="utf-8")


def main(key, out):
    d, PL = page_values(key)
    out = Path(out).expanduser()
    if out.exists():
        raise SystemExit(f"{out} exists - give a new folder")
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    n = 0
    for f in files:
        if SKIP.search(f):
            continue
        src = ROOT / f
        if not src.is_file():
            continue
        dst = out / swap_text(f, d, PL)      # kit/logo_coimbatore.png -> kit/logo_chennai.png
        dst.parent.mkdir(parents=True, exist_ok=True)
        if f == "research_free/allnews.py":
            dst.write_text(allnews_values(src.read_text(encoding="utf-8"), d, PL), encoding="utf-8")
        elif f == "research_free/powercut.py":
            dst.write_text(powercut_values(swap_text(src.read_text(encoding="utf-8"), d, PL), key), encoding="utf-8")
        elif f == "research_free/sources.json":      # the engine's rule: each outlet's district page with this district's name
            dst.write_text(src.read_text(encoding="utf-8").replace("coimbatore", d["dinamalar"]).replace("கோவை", d["ta"]), encoding="utf-8")
        elif f == "poster/config.json":
            cfg = json.loads(swap_text(src.read_text(encoding="utf-8"), d, PL))
            dst.write_text(json.dumps(config_values(cfg, d, PL), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif f == "research_free/collect.py":      # + the page's own city look in the picture prompt
            t = src.read_text(encoding="utf-8")
            a = t.index("CITY LOOK (Coimbatore city):")
            b = t.index("CATEGORY GUIDE:", a)
            look = CITY_LOOK.get(key) or ref_lists(key).get("city_look")      # 19 Nov: the reference's own city look for his districts
            if not look:
                raise SystemExit(f"{key}: no CITY LOOK - add it to CITY_LOOK in tools/make_page.py")
            dst.write_text(swap_text(t[:a] + look + t[b:], d, PL), encoding="utf-8")
        elif f == "research_free/pick.py":      # the page's search words once each (the swap turns Kovai's 4 town names into one name)
            t = swap_text(src.read_text(encoding="utf-8"), d, PL)
            t = re.sub(r"for q in \(([^)]*)\)", lambda m: "for q in (" + ", ".join(dict.fromkeys(x.strip() for x in m.group(1).split(",") if x.strip())) + ",)", t, count=1)
            dst.write_text(t, encoding="utf-8")
        elif f in KEEP_ASIS or not TEXT.search(Path(f).name):
            shutil.copy2(src, dst)
        else:
            try:
                dst.write_text(swap_text(src.read_text(encoding="utf-8"), d, PL), encoding="utf-8")
            except UnicodeDecodeError:
                shutil.copy2(src, dst)
        n += 1
    # Kovai-only tests are skipped on a copy (the page's own checks: tests/test_page_values.py)
    skip_tests(out, KOVAI_ONLY_TESTS, "the Coimbatore page\\'s own places (tools/make_page.py)")
    if ref_lists(key):
        skip_tests(out, REF_PLACE_TESTS, "Coimbatore places - this page uses the reference's own district lists (tools/make_page.py)")
    if d.get("jobs") and "goldrate.yml" not in d["jobs"]:      # a power-cut-only page: the gold-rate job never runs here
        p = out / "tests" / "test_goldrate.py"
        t = p.read_text(encoding="utf-8")
        p.write_text('import unittest\nraise unittest.SkipTest("no gold rate on a power-cut-only page (tools/make_page.py POWERCUT_JOBS)")\n' + t,
                     encoding="utf-8")
    if d.get("gold_city"):      # 20 Nov: the gold-rate sites have no page for this town - its rate is gold_city's (Tiruvallur = Chennai)
        p = out / "goldrate" / "gold_daily.py"
        t, k = re.subn(rf'"city": "{key}"', f'"city": "{d["gold_city"]}"', p.read_text(encoding="utf-8"))
        if k != 1:
            raise SystemExit(f"goldrate/gold_daily.py: the page's \"city\": \"{key}\" not found ({k})")
        p.write_text(t, encoding="utf-8")
    paper_addresses(out, key, d)
    # no district engine in a copy: keeper does not start it
    for f, pat in (("tools/keeper.py", r'^    "district_powercut\.yml": .*\n'),
                   ("tests/test_keeper.py", r'"district_powercut\.yml": 34,\s*|^        self\.assertEqual\(first\["district_powercut\.yml"\], "05:35"\)\n')):
        p = out / f
        p.write_text(re.sub(pat, "", p.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")
    (out / "tests" / "test_page_values.py").write_text(PAGE_TEST.format(**{k: d[k] for k in ("key", "ta", "name_ta", "handle", "tag")}),
                                                       encoding="utf-8")
    # the page's own logo (the reel and the gold-rate slides read kit/logo_<key>.png)
    shutil.copy2(d["logo"], out / "kit" / f"logo_{key}.png")
    # state: the page's own power-cut memory + Facebook record; news only from now on; switched OFF until the cutover
    st = ROOT / "districts" / "state" / key
    (out / "research_free" / "archive").mkdir(parents=True, exist_ok=True)
    if (st / "powercut_state.json").exists():
        shutil.copy2(st / "powercut_state.json", out / "research_free" / "archive" / "powercut_state.json")
    if (st / "fb_posted").is_dir():
        shutil.copytree(st / "fb_posted", out / "poster" / "fb_posted", dirs_exist_ok=True)
    for f in ("pick_state.json", "state.json", "last_run.json"):      # the same empty shapes Kovai started with (11 Nov)
        k = subprocess.run(["git", "show", f"f6bccc2:research_free/archive/{f}"], cwd=ROOT, capture_output=True, text=True)
        if k.returncode == 0:
            (out / "research_free" / "archive" / f).write_text(k.stdout, encoding="utf-8")
    (out / "research_free" / "archive" / "pick_state.json").write_text(      # 17 Nov: the shape pick.py works with (was {})
        json.dumps({"last_end": "", "pool": {}, "rounds": {}}) + "\n", encoding="utf-8")
    (out / "research_free" / "START_AT").write_text(datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "\n", encoding="utf-8")      # UTC, like Kovai's
    for f in ("LIVE", "research_free/ENABLED"):
        (out / f).unlink(missing_ok=True)
    (out / "poster" / "insights").mkdir(parents=True, exist_ok=True)
    (out / "poster" / "insights" / "history.json").write_text("{}\n", encoding="utf-8")
    # a new page has no reels yet: its learned.json = the reference page's live insights alone (poster/reference_insights.py)
    sys.path.insert(0, str(ROOT / "poster"))
    import reference_insights
    his = reference_insights.fetch() if not (out / "poster" / "insights" / "reference_learned.json").exists() else \
        json.loads((out / "poster" / "insights" / "reference_learned.json").read_text(encoding="utf-8"))
    first = reference_insights.blend({"updated": datetime.now(timezone.utc).isoformat(timespec="minutes"), "posts_measured": 0}, his, 5, 12)
    (out / "research_free" / "learned.json").write_text(json.dumps(first, ensure_ascii=False, indent=1), encoding="utf-8")
    leftovers = subprocess.run(["grep", "-rIlE", r"Kovai Minnal|கோவை மின்னல்|kovai_minnal|KovaiMinnal|kovaiminnal", str(out),
                                "--exclude-dir=.git"], capture_output=True, text=True).stdout.split()
    print(f"{n} files -> {out}")
    print("left with a Kovai name (check):", [str(Path(x).relative_to(out)) for x in leftovers] or "none")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
