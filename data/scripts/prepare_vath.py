r"""
Dynamic catalog-driven processor for Vath's Khmer / Khmer-English recordings.
Outputs the canonical 12-column TSV schema used by Team_80_New_Recordings.tsv.

Workflow:
  1) Generate the 80-script catalog (already saved in data/metadata/scripts_catalog.tsv):
       .\.venv\Scripts\python.exe data\scripts\prepare_vath.py --init-catalog
  2) Process whatever audio files exist in data/raw/panhavath (30, 50, 80, or 160+):
       .\.venv\Scripts\python.exe data\scripts\prepare_vath.py
"""

from __future__ import annotations

import argparse
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from utils import (
    TSV_COLUMNS,
    clean_transcript,
    configure_utf8_stdio,
    convert_to_wav_16k,
    ensure_ffmpeg,
    get_duration_sec,
    handle_existing_tsvs,
    index_audio_by_stem,
    read_tsv,
    to_posix_relpath,
    write_tsv,
)

CATALOG_COLUMNS = [
    "script_id",
    "filename_stem",
    "category",
    "condition",
    "transcript",
]

# Default 80 Khmer-English scripts (categories 1-8, 10 scripts each)
DEFAULT_80_SCRIPTS: list[tuple[str, str, str, str]] = [
    # 1-10: Everyday
    ("Everyday_1", "Everyday", "khmer_english", "សួស្តីអ្នកទាំងអស់គ្នា ព្រឹកនេះខ្ញុំភ្ញាក់ពីគេងតាំងពីម៉ោងប្រាំកន្លះ ដើម្បីចេញទៅ workout នៅក្បែរផ្ទះ។ ថ្ងៃនេះ weather ខាងក្រៅពិតជា fresh ហើយមិនសូវមានមនុស្សដើរឆ្លងកាត់ផ្លូវច្រើនទេ។ ក្រោយពេលហាត់ប្រាណរួច ខ្ញុំនឹងងូតទឹក រៀបចំ breakfast ងាយៗ ហើយចេញដំណើរទៅសាលាឱ្យទាន់ schedule ពេលព្រឹក។"),
    ("Everyday_2", "Everyday", "khmer_english", "ថ្ងៃ weekend នេះ ខ្ញុំមិនមាន plan ចេញទៅដើរលេងឆ្ងាយទេ ព្រោះចង់ stay home និង relax ឱ្យបានពេញលេញ។ ពេលព្រឹកខ្ញុំនឹងជួយឪពុកម្តាយ clean បន្ទប់ បោកខោអាវ និង organize ឥវ៉ាន់ចាស់ៗឱ្យមានរបៀប។ ចំណែកពេលរសៀល ខ្ញុំប្រហែលជាអានសៀវភៅខ្លះ ឬមើល comedy movie ជាមួយគ្រួសារ។"),
    ("Everyday_3", "Everyday", "khmer_english", "បើអ្នក free នៅល្ងាចនេះ យើងអាច meetup គ្នានៅ coffee shop ជិតសាកលវិទ្យាល័យបាន។ ខ្ញុំមានរឿងច្រើនណាស់ចង់ share និងសួរនាំពី update ការងារថ្មីរបស់អ្នកក្នុងខែនេះ។ កុំភ្លេច text មកប្រាប់ខ្ញុំជាមុនផង ប្រសិនបើអ្នក busy ឬត្រូវមកដល់ late ជាងម៉ោងណាត់។"),
    ("Everyday_4", "Everyday", "khmer_english", "រាល់ល្ងាចពេលចេញពី office វិញ ខ្ញុំតែងតែឈប់ទិញបន្លែ fresh និងត្រីសាច់នៅផ្សារតូចមួយក្បែរផ្លូវ។ ការ cook អាហារញ៉ាំដោយខ្លួនឯងនៅផ្ទះ មិនត្រឹមតែជួយ save budget បានច្រើនទេ ថែមទាំងមាន hygiene ល្អទៀតផង។ លើសពីនេះ ខ្ញុំអាច control រសជាតិ និងបរិមាណអំបិល ឬស្ករបានតាមចំណូលចិត្ត។"),
    ("Everyday_5", "Everyday", "khmer_english", "យប់មិញភ្លៀងធ្លាក់ខ្លាំងរហូតដល់ midnight ធ្វើឱ្យ weather នៅព្រឹកនេះត្រជាក់ខុសពីសព្វមួយដង។ ពេលខ្ញុំបើក window មក មានក្លិនដីសើម និងខ្យល់បក់ចូលមកក្នុងបន្ទប់យ៉ាង fresh ស្រួល។ សង្ឃឹមថាថ្ងៃនេះមេឃនឹង clear ល្អ ដើម្បីកុំឱ្យមាន traffic jam ខ្លាំងនៅពេលព្រឹក។"),
    ("Everyday_6", "Everyday", "khmer_english", "Sorry បង ព្រឹកមិញខ្ញុំមិនបានលើក phone ទេ ព្រោះទូរស័ព្ទអស់ battery ហើយភ្លេចដោត charge តាំងពីយប់។ ឥឡូវនេះខ្ញុំបានបើកទូរស័ព្ទឡើងវិញ និង check notification ព្រមទាំង message របស់បងអស់ហើយ។ តើបងមានការងារ urgent អ្វីចង់ឱ្យខ្ញុំជួយមែនទេ សូមប្រាប់មកបាន ខ្ញុំនឹង handle ជូនភ្លាម។"),
    ("Everyday_7", "Everyday", "khmer_english", "តាំងពីខ្ញុំចាប់ផ្តើម change routine ចូលគេងមុនម៉ោងដប់មួយយប់មក ខ្ញុំសង្កេតឃើញថា health កាន់តែ improve ជាងមុន។ រៀងរាល់ព្រឹកខ្ញុំភ្ញាក់ឡើងដោយមាន energy ពេញលេញ មិនសូវងងុយគេង និងអាច focus ពេលរៀនបានល្អ។ ដូច្នេះ ការ rest ឱ្យបានគ្រប់គ្រាន់ពិតជាមានសារៈសំខាន់ណាស់សម្រាប់ lifestyle ប្រចាំថ្ងៃ។"),
    ("Everyday_8", "Everyday", "khmer_english", "នៅផ្ទះខ្ញុំមានចិញ្ចឹម pet ឆ្មាមួយក្បាលដែលឆ្លាត ហើយ super active ចូលចិត្តលេងជាមួយមនុស្សគ្រប់គ្នា។ ពេលខ្ញុំត្រឡប់មកផ្ទះវិញម្តងៗ វាតែងតែរត់មកចាំនៅមាត់ទ្វារ និងស្រែកហៅរក cat food ភ្លាមៗ។ ទោះបីជាពេលខ្លះវាធ្វើឱ្យខូចរបស់របរ ឬ mess បន្តិចក៏ដោយ ក៏វាជួយកាត់ stress ឱ្យគ្រួសារខ្ញុំបានដែរ។"),
    ("Everyday_9", "Everyday", "khmer_english", "Thank you អ្នកច្រើនណាស់ ដែលបានចំណាយពេលមកជួយ move ផ្ទះ និងរៀបចំ furniture ជាមួយខ្ញុំកាលពីម្សិលមិញ។ បើគ្មាន support ពីអ្នកនិងក្រុម friends ផ្សេងទៀតទេ ខ្ញុំប្រហែលជាមិនអាច finish ការងារទាំងអស់នោះក្នុងមួយថ្ងៃឡើយ។ ថ្ងៃណាអ្នក free ខ្ញុំនឹង treat lunch មួយពេលដើម្បីអរគុណវិញ។"),
    ("Everyday_10", "Everyday", "khmer_english", "តើអ្នកធ្លាប់មាន feeling ថាពេលវេលាដើរលឿនណាស់ដែរឬទេ នៅពេលយើង busy ជាមួយ project ច្រើនពេក។ មួយរយៈនេះ ខ្ញុំរវល់ស្ទើរតែរាល់ថ្ងៃ រហូតភ្លេច send message សួរសុខទុក្ខ old friends ដែលរៀនជាមួយគ្នាពីមុន។ យប់នេះខ្ញុំត្រូវតែយកពេលបន្តិចដើម្បី call ទៅ catch up ជាមួយពួកគេឡើងវិញ។"),
    # 11-20: Food
    ("Food_1", "Food", "khmer_english", "បងស្រីអើយ ថ្ងៃនេះខ្ញុំចង់ order បាយសាច់ជ្រូកអាំងពីរប្រអប់ ដាក់ពងមាន់ចៀន extra និងស៊ុបក្តៅៗពីរចានផង។ សូមកុំដាក់ម្ទេស spicy ពេក ព្រោះប្អូនប្រុសខ្ញុំញ៉ាំហឹរមិនសូវបានទេ ហើយដាក់ទឹកត្រីផ្អែម separate ផ្សេងពីប្រអប់បាយ។ តើ total ទាំងអស់នេះអស់ប៉ុន្មានដែរបង ខ្ញុំសុំ pay តាមការ scan QR code បានទេ។"),
    ("Food_2", "Food", "khmer_english", "ពេលដើរចូល supermarket ខ្ញុំតែងតែ check មើល expire date និង label ព័ត៌មាននៅលើ product ជានិច្ច។ ការធ្វើបែបនេះជួយការពារ health គ្រួសារយើងពីទំនិញខូច quality ឬទំនិញដែលហួសសុពលភាពប្រើប្រាស់។ លើសពីនេះ យើងគួរតែរៀបចំ shopping list ទុកជាមុន ដើម្បី save budget ពីរបស់ដែលមិនចាំបាច់។"),
    ("Food_3", "Food", "khmer_english", "ម្ហូប traditional ខ្មែរមានច្រើន menu ណាស់ ដូចជាអាម៉ុកត្រី សម្លកកូរ ប្រហុកខ្ទិះ និងនំបញ្ចុកសម្លប្រហើរជាដើម។ មុខម្ហូបនីមួយៗសុទ្ធតែមាន flavor ឆ្ងាញ់ប្លែកពីគ្នា និងប្រើប្រាស់ natural ingredient ដូចជាស្លឹកគ្រៃ រមៀត រំដេង និងខ្ទឹមស។ នៅពេលមាន foreigner មកលេងស្រុកខ្មែរ ខ្ញុំតែងតែ recommend ពួកគេឱ្យ try ម្ហូបទាំងនេះ។"),
    ("Food_4", "Food", "khmer_english", "បងតើអាវយឺតពណ៌សមួយនេះមាន size large ទេ ព្រោះ size medium ហាក់ដូចជាតឹងស្មាបន្តិចសម្រាប់ខ្ញុំ។ បើសិនជាមានពណ៌ black ឬពណ៌ grey ខ្ញុំសុំយកពីរអាវតែម្តង ហើយជួយដាក់ paper bag ឱ្យខ្ញុំផង។ តើហាងបងមាន exchange policy អនុញ្ញាតឱ្យប្តូរ size វិញបានដែរឬទេ ក្នុងរយៈពេលប្រាំពីរថ្ងៃ។"),
    ("Food_5", "Food", "khmer_english", "សូមឱ្យ iced latte មួយកែវ ដោយបន្ថយជាតិ sugar មកត្រឹមម្ភៃប្រាំ percent និង hot green tea មួយកែវ។ ខ្ញុំសុំអង្គុយនៅជាន់ទីពីរក្បែរ window ព្រោះទីនោះស្ងាត់ល្អ ហើយមាន power outlet សម្រាប់ charge laptop របស់ខ្ញុំ។ នៅពេល drink ធ្វើរួចរាល់ សូមជួយហៅលេខតុ ឬយកមកជូននៅខាងលើផង thank you ច្រើន។"),
    ("Food_6", "Food", "khmer_english", "ត្រី fresh នៅផ្សារព្រឹកនេះមាន price សមរម្យណាស់ បើធៀបនឹង last week ដែលភ្លៀងធ្លាក់ខ្លាំងមិនសូវមានអ្នកនេសាទ។ ខ្ញុំបានទិញត្រីរ៉ស់មួយគីឡូកន្លះ សម្រាប់យកទៅស្ងោរជ្រក់ និងសាច់មាន់ស្រែមួយគីឡូទុកសម្រាប់ឆាខ្ញី។ អ្នកលក់ក៏បានថែមស្លឹកខ្ទឹម និងម្ទេសបន្តិចបន្តួចជា free extra ឱ្យខ្ញុំដែរ។"),
    ("Food_7", "Food", "khmer_english", "ការ online shopping ពិតជា convenient និង save time ណាស់សម្រាប់អ្នកដែល busy ជាមួយការងារ។ ប៉ុន្តែមុននឹងសម្រេចចិត្ត confirm order យើងគួរតែអាន customer review មុនៗ និង check rating របស់ shop ឱ្យច្បាស់។ ដូច្នេះ យើងអាចកាត់បន្ថយ risk នៃការទទួលបាន fake product ឬទំនិញមិនដូចរូបភាព។"),
    ("Food_8", "Food", "khmer_english", "Sorry បងប្រុស ផ្លែស្វាយទុំទាំងនេះលក់ក្នុងមួយគីឡូប៉ុន្មានរៀលដែរ ហើយវាមានរសជាតិ sweet ឆ្ងាញ់ដែរឬទេ។ បើខ្ញុំទិញបីគីឡូ តើបងអាច give discount ឱ្យខ្ញុំបន្តិចបានទេ ព្រោះខ្ញុំចង់ផ្ញើទៅឱ្យបងប្អូននៅ hometown។ អរគុណបង ចាំខ្ញុំជួយរើសយកផ្លែណាដែលរឹងល្អ ដើម្បីកុំឱ្យ damage តាមផ្លូវ delivery។"),
    ("Food_9", "Food", "khmer_english", "ពេលល្ងាចថ្ងៃសៅរ៍ គ្រួសារខ្ញុំតែងតែនាំគ្នាទៅញ៉ាំ dinner ជុំគ្នានៅ restaurant មួយកន្លែងដែលមាន outdoor atmosphere ស្រឡះល្អ។ ពួកយើងចូលចិត្ត order ស៊ុបគោ ត្រីបឹងកញ្ឆែត និងបន្លែស្រុសទឹកគ្រឿងសម្រាប់ share គ្នា។ Quality time បែបនេះជួយឱ្យសមាជិកគ្រប់គ្នាមានឱកាសជជែកគ្នា chill និងបំបាត់ភាពនឿយហត់ពីការងារប្រចាំសប្តាហ៍។"),
    ("Food_10", "Food", "khmer_english", "តើ stationery shop មួយនេះ open ចាប់ពីម៉ោងប៉ុន្មានដល់ close ម៉ោងប៉ុន្មានដែរ។ ខ្ញុំចង់ទិញ notebook ចំនួនដប់ក្បាល blue pen មួយប្រអប់ និងក្រដាស A4 មួយដុំសម្រាប់ print ឯកសារ។ បើសិនជាទិញច្រើនបែបនេះ តើហាងមានចេញ official receipt សម្រាប់យកទៅ claim នៅ company ដែរឬទេ។"),
    # 21-30: Transportation
    ("Transportation_1", "Transportation", "khmer_english", "នៅពេល rush hour ម៉ោងប្រាំល្ងាចម្តងៗ main road នៅកណ្តាលរាជធានីភ្នំពេញតែងតែមាន traffic jam យ៉ាងខ្លាំង។ ដូច្នេះ អ្នកដំណើរគួរតែចេញដំណើរឱ្យបានមុនពេលកំណត់ ឬរកផ្លូវ shortcut ផ្សេងៗដើម្បីចៀសវាង delay។ ទន្ទឹមនឹងនេះ យើងត្រូវតែគោរពច្បាប់ចរាចរណ៍ ពាក់ helmet ដើម្បី safety និងកុំបើកបរប្រជែងគ្នា។"),
    ("Transportation_2", "Transportation", "khmer_english", "បើអ្នកចង់ធ្វើ trip ទៅកាន់ខេត្តសៀមរាប អ្នកអាចជ្រើសរើសជិះ bus, private car, ឬជិះ flight បានតាមតម្រូវការ។ ការធ្វើដំណើរតាមរថយន្តលើផ្លូវជាតិលេខប្រាំមួយ ប្រើពេលប្រហែលប្រាំទៅប្រាំមួយម៉ោង ដោយអ្នកអាចមើល view វាលស្រែតាមដងផ្លូវបាន។ ពេលទៅដល់ទីនោះ កុំភ្លេចទៅមើល sunrise នៅ Angkor Wat និងទស្សនាប្រាសាទបាយ័នពេលព្រឹក។"),
    ("Transportation_3", "Transportation", "khmer_english", "Excuse me ពូ តើផ្លូវទៅកាន់មន្ទីរពេទ្យកាល់ម៉ែតត្រូវ turn left ឬទៅ straight ទៀត។ ខ្ញុំទើបតែមកពីខេត្ត មិនសូវស្គាល់ direction នៅក្នុងទីក្រុងច្បាស់ទេ ហើយ Google Maps នៅលើទូរស័ព្ទក៏បាត់ GPS signal ដែរ។ Thank you ពូច្រើនណាស់ដែលបានជួយ guide ផ្លូវយ៉ាងលម្អិត ខ្ញុំសូមជូនពរឱ្យពូមានសុខភាពល្អ។"),
    ("Transportation_4", "Transportation", "khmer_english", "ខេត្តកំពត និងខេត្តកែប ជា holiday destination មាត់សមុទ្រដ៏ popular សម្រាប់ប្រជាជនកម្ពុជានៅថ្ងៃឈប់សម្រាក។ Tourist ចូលចិត្តឡើងភ្នំបូកគោដើម្បីស្រូប fresh air និងទៅទិញ local pepper ដែលល្បីឈ្មោះទូទាំងពិភពលោក។ នៅពេលទៅដល់ឆ្នេរកែប គ្រប់គ្នាមិនដែលភ្លេចញ៉ាំ fresh seafood ដូចជាក្តាមសេះឆាម្រេចខ្ចីដ៏ឈ្ងុយឆ្ងាញ់ឡើយ។"),
    ("Transportation_5", "Transportation", "khmer_english", "ព្រឹកនេះខ្ញុំត្រូវជិះ bicycle ទៅសាលារៀន ព្រោះម៉ូតូរបស់ខ្ញុំបែកកង់ flat tire កាលពីល្ងាចម្សិលមិញ។ ចម្ងាយ distance ប្រហែលជាងពីរគីឡូម៉ែត្រ មិនសូវឆ្ងាយទេ ហើយថែមទាំងជួយឱ្យខ្ញុំបាន light workout ទៀតផង។ នៅពេលចប់ម៉ោងរៀន ខ្ញុំនឹងយកម៉ូតូទៅ repair shop និងឱ្យជាង check brake ឱ្យបានត្រឹមត្រូវ។"),
    ("Transportation_6", "Transportation", "khmer_english", "ផ្លូវ expressway ភ្នំពេញ ក្រុងព្រះសីហនុ បានជួយ save time ធ្វើដំណើរយ៉ាងច្រើនសម្រាប់ប្រជាពលរដ្ឋ និងវិស័យ logistics ដឹកជញ្ជូនទំនិញ។ ពីមុនយើងត្រូវចំណាយពេលប្រាំទៅប្រាំមួយម៉ោង ប៉ុន្តែឥឡូវអាចទៅដល់ destination ក្នុងរយៈពេលត្រឹមតែប្រហែលពីរម៉ោងប៉ុណ្ណោះ។ ទោះជាយ៉ាងណា driver ត្រូវតែ check tire pressure និង fuel ឱ្យបានគ្រប់គ្រាន់មុនពេលឡើងផ្លូវ។"),
    ("Transportation_7", "Transportation", "khmer_english", "ខេត្តមណ្ឌលគិរី និងខេត្តរតនគិរី ស្ថិតនៅតំបន់ highland ភាគឦសាននៃប្រទេសកម្ពុជា ដែលសម្បូរទៅដោយ nature ព្រៃភ្នំ និង waterfall ធម្មជាតិ។ នៅរដូវ winter អាកាសធាតុនៅទីនោះត្រជាក់ខ្លាំង ជាពិសេសនៅពេលព្រឹកព្រលឹមដែលមាន fog គ្របដណ្តប់លើកំពូលភ្នំ។ ប្រជាជននៅទីនោះភាគច្រើនដាំដំណាំ coffee, ម្រេច, avocado និងដំណាំកសិឧស្សាហកម្មផ្សេងៗទៀត។"),
    ("Transportation_8", "Transportation", "khmer_english", "បើសិនជាអ្នកចង់ទៅលេងខេត្តបាត់ដំបង អ្នកគួរតែសាកជិះ bamboo train និងទៅមើល bat cave នៅភ្នំសំពៅពេល sunset។ នៅម៉ោងប្រហែលប្រាំមួយល្ងាច អ្នកនឹងបានឃើញហ្វូងប្រចៀវរាប់លានក្បាលហើរចេញពីរូងភ្នំយ៉ាងវែងអន្លាយលើផ្ទៃមេឃ។ View ធម្មជាតិដ៏អស្ចារ្យនេះ បានទាក់ទាញទាំង local និង international tourist ឱ្យមកទស្សនាមិនដែលដាច់ឡើយ។"),
    ("Transportation_9", "Transportation", "khmer_english", "ពូ tuk-tuk សូមជួយជូនខ្ញុំទៅ train station ភ្នំពេញបន្តិចបានទេ ព្រោះខ្ញុំប្រញាប់ទៅឱ្យទាន់ម៉ោង depart។ បើអាចសូមជួយជិះតាមផ្លូវណាដែលមិនសូវមាន traffic ទោះបីជាផ្លូវនោះវែងជាងបន្តិចក៏មិនអីដែរ។ នៅពេលទៅដល់ច្រកចូលខាងមុខ សូម drop off ខ្ញុំនៅជិត ticket counter ដើម្បីងាយស្រួលទាញ luggage ចុះ។"),
    ("Transportation_10", "Transportation", "khmer_english", "ទន្លេមេគង្គ និងបឹងទន្លេសាប ដើរតួនាទីយ៉ាងសំខាន់បំផុតក្នុងវិស័យ agriculture, នេសាទ និង transport នៅកម្ពុជា។ នៅ rainy season ទឹកទន្លេមេគង្គហូរច្រាលចូលទៅក្នុងបឹងទន្លេសាប ធ្វើឱ្យបឹងនេះរីកធំ និងសម្បូរទៅដោយមច្ឆជាតិគ្រប់ប្រភេទ។ ផ្ទុយទៅវិញ នៅ dry season ទឹកក៏ហូរត្រឡប់មកវិញតាម natural phenomenon ដ៏កម្រមួយនៅលើពិភពលោក។"),
    # 31-40: Numbers
    ("Numbers_1", "Numbers", "khmer_english", "សូម confirm phone number របស់ខ្ញុំម្តងទៀត គឺសូន្យមួយពីរ បីបួនប្រាំ ប្រាំមួយប្រាំពីរប្រាំបី សូន្យ។ ប្រសិនបើអ្នកហៅមក line នោះមិនចូលទេ សូមសាក contact ទៅកាន់ backup number សូន្យប្រាំបួនប្រាំពីរ ប្រាំពីរប្រាំបីប្រាំបួន មួយពីរបី បួនវិញ។ ខ្ញុំតែងតែ available ទាំងពីរខ្សែនេះចាប់ពីម៉ោងប្រាំបីព្រឹក រហូតដល់ម៉ោងប្រាំបួនយប់។"),
    ("Numbers_2", "Numbers", "khmer_english", "Total cost នៃ service ជួសជុលរថយន្តរបស់អ្នកនៅថ្ងៃនេះគឺបីសែនប្រាំម៉ឺនប្រាំពាន់រៀល ដែលរួមមានទាំងថ្លៃប្តូរ engine oil និង air filter ថ្មី។ ប្រសិនបើអ្នកចង់ pay ជាប្រាក់ដុល្លារអាមេរិក គឺស្មើនឹងប្រហែលប៉ែតសិបប្រាំពីរដុល្លារកន្លះ តាម exchange rate ថ្ងៃនេះ។ ខ្ញុំនឹងចេញ receipt បង់ប្រាក់ និង warranty card រយៈពេលប្រាំមួយខែជូនអ្នកនៅពេលនេះ។"),
    ("Numbers_3", "Numbers", "khmer_english", "Quarterly meeting របស់ team យើង នឹងត្រូវរៀបចំឡើងនៅថ្ងៃអង្គារ ទីដប់ប្រាំ ខែមករា ឆ្នាំពីរពាន់ម្ភៃប្រាំពីរ។ កម្មវិធីនឹង start នៅម៉ោងប្រាំបី និងសាមសិបនាទីព្រឹក នៅក្នុង meeting room ជាន់ទីបួន building លេខម្ភៃប្រាំបី។ សូមសមាជិកទាំងអស់មកដល់ឱ្យបានមុនដប់ប្រាំនាទី ដើម្បី register និងទទួល agenda ឯកសារ។"),
    ("Numbers_4", "Numbers", "khmer_english", "ក្នុងឆ្នាំកន្លងទៅ monthly revenue របស់ហាងយើងបាន grow ប្រមាណម្ភៃប្រាំ percent បើធៀបនឹងរយៈពេលដូចគ្នាកាលពីឆ្នាំមុន។ ជាក់ស្តែង ក្នុងខែធ្នូតែមួយ យើងសម្រេចបាន sales target សរុបចំនួនមួយពាន់ពីររយសែសិបប្រាំឈុត ជូនអតិថិជនទាំងក្នុងនិងក្រៅទីក្រុង។ Result នេះកើតចេញពីការខិតខំ និង customer service ដ៏ល្អរបស់ staff គ្រប់រូប។"),
    ("Numbers_5", "Numbers", "khmer_english", "Flight ពីភ្នំពេញទៅកាន់ទីក្រុងបាងកក នឹង boarding និងចេញដំណើរនៅម៉ោងដប់មួយ និងសែសិបនាទីព្រឹក។ អ្នកដំណើរត្រូវតែទៅដល់ check-in counter ដើម្បីពិនិត្យ passport យ៉ាងយូរបំផុតម៉ោងប្រាំបួន និងសាមសិបនាទី។ ទម្ងន់ baggage ដែលអនុញ្ញាតឱ្យ check-in ចូលឃ្លាំងមិនត្រូវលើសពីម្ភៃគីឡូក្រាមក្នុងម្នាក់ឡើយ។"),
    ("Numbers_6", "Numbers", "khmer_english", "Address office ថ្មីរបស់យើងស្ថិតនៅសង្កាត់ទួលទំពូង ផ្លូវលេខបួនរយសាមសិបពីរ ផ្ទះលេខដប់ប្រាំបួន រាជធានីភ្នំពេញ។ ហាង open ទទួលភ្ញៀវចាប់ពីថ្ងៃចន្ទ ទីមួយ ខែមិថុនា រហូតដល់ថ្ងៃសៅរ៍ ទីសាមសិប ពីម៉ោងប្រាំបីព្រឹកដល់ close ម៉ោងប្រាំពីរល្ងាច។ ប្រសិនបើលោកអ្នកផ្ញើ package មក សូមប្រាប់ delivery driver ឱ្យ parking នៅមុខ main gate ខាងកើត។"),
    ("Numbers_7", "Numbers", "khmer_english", "នៅក្នុង lab experiment នេះ temperature ក្នុងបន្ទប់ត្រូវតែរក្សានៅ range ចន្លោះពីម្ភៃពីរ ទៅម្ភៃបួនអង្សាសេជាប្រចាំ។ ចំណែក volume ទឹកដែលត្រូវប្រើសម្រាប់លាយសារធាតុគីមី គឺចំនួនបីរយហាសិបមិល្លីលីត្រ ដោយប្រើ measuring cup ឱ្យបានត្រឹមត្រូវ។ ប្រសិនបើមាន error ឬការប្រែប្រួលខុសប្រក្រតី អ្នកត្រូវតែ record ពេលវេលាទុកក្នុង data sheet។"),
    ("Numbers_8", "Numbers", "khmer_english", "Project សាងសង់ស្ពានថ្មីនេះមានប្រវែងសរុបមួយពាន់ប្រាំពីររយហុកសិបម៉ែត្រ និងមានទទឹងម្ភៃប្រាំមួយម៉ែត្រសម្រាប់ផ្លូវបួន lanes។ Timeline ត្រូវបាន estimate ថានឹងបញ្ចប់ជាស្ថាពរនៅ quarter ទីបី នៃឆ្នាំពីរពាន់ម្ភៃប្រាំបី ក្រោយពេល construction រយៈពេលសាមសិបប្រាំមួយខែ។ នៅពេលដាក់ឱ្យប្រើប្រាស់ ស្ពាននេះនឹងសម្រួល daily traffic របស់ប្រជាពលរដ្ឋជាងប្រាំម៉ឺននាក់។"),
    ("Numbers_9", "Numbers", "khmer_english", "ខ្ញុំសូម transfer ប្រាក់ចំនួនមួយលានពីរសែនរៀល ពី saving account របស់ខ្ញុំទៅកាន់ account របស់ supplier ទំនិញ។ មុននឹងចុច confirm សូម double check account number និងឈ្មោះអ្នកទទួលឱ្យបានច្បាស់ ដើម្បីចៀសវាងការផ្ញើខុសមនុស្ស។ បន្ទាប់មក កុំភ្លេច screenshot receipt ទុកជាភស្តុតាងសម្រាប់ផ្ទៀងផ្ទាត់នៅពេលក្រោយ។"),
    ("Numbers_10", "Numbers", "khmer_english", "កម្មវិធី event ប្រកួតរត់ marathon អន្តរជាតិនៅខេត្តសៀមរាប នឹងមានចម្ងាយរត់បី category គឺប្រាំគីឡូម៉ែត្រ ដប់គីឡូម៉ែត្រ និងម្ភៃមួយគីឡូម៉ែត្រ។ Runner ទាំងអស់ត្រូវមកប្រមូលផ្តុំគ្នានៅ start line មុខប្រាសាទអង្គរវត្តចាប់ពីម៉ោងប្រាំ និងដប់ប្រាំនាទីព្រឹកមុនពេលចេញដំណើរ។ រហូតមកដល់ពេលនេះ មាន registration សរុបជាងប្រាំពាន់ប្រាំបីរយនាក់មកពីសែសិបប្រាំប្រទេសហើយ។"),
    # 41-50: Education
    ("Education_1", "Education", "khmer_english", "ក្នុងនាមជានិស្សិត final year ខ្ញុំត្រូវចំណាយពេលភាគច្រើនទៅលើ research និងការសរសេរ thesis បញ្ចប់ការសិក្សា។ ជារៀងរាល់សប្តាហ៍ ខ្ញុំត្រូវមាន weekly meeting ជាមួយ advisor ដើម្បីរាយការណ៍ពី progress និងទទួល feedback មកកែលម្អ។ ខ្ញុំសង្ឃឹមថា project មួយនេះនឹងទទួលបាន result ល្អ និងមាន real impact ដល់សង្គម។"),
    ("Education_2", "Education", "khmer_english", "សួស្តី team ទាំងអស់គ្នា ថ្ងៃស្អែកម៉ោងប្រាំបួនព្រឹក យើងមាន standup meeting ដើម្បីពិភាក្សាពី plan ការងារសម្រាប់សប្តាហ៍ក្រោយ។ សូមអ្នកទាំងអស់គ្នារៀបចំ slide presentation សង្ខេបអំពី update ដែលខ្លួនសម្រេចបាន និង blocker នានាដែលបានជួប។ ប្រសិនបើមាន idea ថ្មីណាមួយសម្រាប់បង្កើន efficiency ការងារ សូមលើកយកមកជជែកគ្នានៅក្នុង meeting នោះ។"),
    ("Education_3", "Education", "khmer_english", "នៅពេលទៅ job interview អ្នកគួរតែរៀបចំ dress code ឱ្យបានសមរម្យ និងមកដល់ early មុនម៉ោងកំណត់យ៉ាងតិចដប់ប្រាំនាទី។ លើសពីនេះ ចូរស្រាវជ្រាវពី company background, product, និងទំនួលខុសត្រូវនៃ role ដែលអ្នកបាន apply។ ការឆ្លើយសំណួរដោយមាន confident និងភាព honest នឹងជួយបង្កើនឱកាសឱ្យអ្នកទទួលបានការងារនោះ។"),
    ("Education_4", "Education", "khmer_english", "ការរៀនភាសា English និង soft skills បន្ថែមក្រៅម៉ោងសិក្សា ជួយបើក opportunity ការងារកាន់តែទូលំទូលាយសម្រាប់យុវជននាសម័យនេះ។ យើងមិនចាំបាច់រង់ចាំដល់ពេល graduate ពីសាកលវិទ្យាល័យទើបចាប់ផ្តើមស្វែងរក experience ការងារឡើយ។ ការចូលរួមធ្វើ volunteer ឬចុះ internship នឹងជួយពង្រឹងជំនាញ communication និង teamwork បានយ៉ាងល្អ។"),
    ("Education_5", "Education", "khmer_english", "សូមនិស្សិតទាំងអស់យកចិត្តទុកដាក់ថា deadline ឈប់ទទួល assignment នឹងបញ្ចប់នៅថ្ងៃសុក្រនេះ ម៉ោងប្រាំល្ងាចជាកំហិត។ សូមរៀបចំ file ជា PDF format, check spelling ឱ្យបានច្បាស់លាស់ និង upload ទៅលើ portal របស់សាលា។ ការ submit យឺតជាងពេលកំណត់ នឹងត្រូវ penalty កាត់ពិន្ទុដប់ percent ក្នុងមួយថ្ងៃដោយគ្មានការលើកលែងឡើយ។"),
    ("Education_6", "Education", "khmer_english", "ខ្ញុំពិតជាកោតសរសើរចំពោះ teaching style របស់ lecturer ដែលតែងតែពន្យល់ complex topic ដោយប្រើ example ងាយយល់។ នៅពេលមានសិស្សណាម្នាក់មិនទាន់ clear គាត់មិនដែលធុញទ្រាន់នឹងការពន្យល់ឡើងវិញច្រើនដងនោះទេ។ លើសពីនេះ គាត់តែងតែលើកទឹកចិត្តឱ្យសិស្សហ៊ានសួរសំណួរក្នុង Q&A និង open discussion នៅក្នុងថ្នាក់រៀន។"),
    ("Education_7", "Education", "khmer_english", "Time management ឱ្យបានត្រឹមត្រូវ គឺជា key ដ៏សំខាន់បំផុតដើម្បីកាត់បន្ថយ stress នៅក្នុងការងារ និងការសិក្សា។ អ្នកអាចសាកល្បងកត់ត្រា task ដែលត្រូវធ្វើតាម priority ដោយ focus លើការងារ important និង urgent ជាមុនសិន។ បើសិនជាយើង balance ពេលវេលាសម្រាប់ការងារ និងការសម្រាកបានសមស្រប នោះ productivity របស់យើងនឹងកើនឡើង។"),
    ("Education_8", "Education", "khmer_english", "កាលពីឆ្នាំមុន ខ្ញុំបានចុះ internship រយៈពេលបីខែនៅ private company មួយ ដើម្បីរៀនពីរបៀបវិភាគ financial report និងធ្វើ dashboard។ ដំបូងខ្ញុំមានអារម្មណ៍ nervous បន្តិច ព្រោះមិនទាន់ស៊ាំនឹងបរិយាកាសការងារពិត និងការប្រើប្រាស់ software ថ្មីៗ។ ប៉ុន្តែដោយសារមាន senior ជួយ guide ខ្ញុំក៏អាចរៀនសូត្រ និងបំពេញ task បានយ៉ាងជោគជ័យ។"),
    ("Education_9", "Education", "khmer_english", "នៅក្នុង library សាកលវិទ្យាល័យ មាន reference book ជាច្រើនប្រភេទទាក់ទងនឹង science, engineering, economics, និងអក្សរសាស្ត្រខ្មែរ។ បរិយាកាសខាងក្នុងមានភាព quiet ល្អ មាន air conditioner និងមាន high-speed Wi-Fi សម្រាប់និស្សិតប្រើប្រាស់។ ខ្ញុំតែងតែមកអង្គុយអានសៀវភៅ និង study នៅទីនោះរៀងរាល់ថ្ងៃព្រហស្បតិ៍ពេលរសៀល។"),
    ("Education_10", "Education", "khmer_english", "សូមគោរពជម្រាបសួរ director និង colleagues ទាំងអស់ ខ្ញុំសូម present report អំពីលទ្ធផល customer survey ប្រចាំខែ។ ក្នុងចំណោមអ្នកឆ្លើយសំណួរចំនួនប្រាំរយនាក់ មានជាងប៉ែតសិប percent បានបង្ហាញ satisfaction ចំពោះ service quality។ ចំណុចដែលពួកគេ request ឱ្យ improve បន្ថែម គឺការកាត់បន្ថយ waiting time នៅ counter ទទួលភ្ញៀវ។"),
    # 51-60: Technology
    ("Technology_1", "Technology", "khmer_english", "សព្វថ្ងៃនេះ បច្ចេកវិទ្យា AI កំពុងដើរតួនាទីយ៉ាងសំខាន់ក្នុងការជួយសម្រួលការងារប្រចាំថ្ងៃរបស់មនុស្សយើង។ កម្មវិធី speech-to-text អាចជួយឱ្យ user ធ្វើ voice dictation និងបញ្ជាឧបករណ៍ផ្សេងៗបានយ៉ាងឆាប់រហ័ស។ ទោះជាយ៉ាងណា ការ fine-tune model សម្រាប់ភាសាខ្មែរ នៅតែត្រូវការ dataset ដែលមាន audio quality ខ្ពស់ជាច្រើនទៀត។"),
    ("Technology_2", "Technology", "khmer_english", "មុននឹងអ្នកចុច link ណាមួយដែលផ្ញើមកតាម SMS ឬ email សូម check ប្រភព sender ឱ្យបានច្បាស់លាស់ជាមុនសិន។ Scammer តែងតែបង្កើត phishing website ក្លែងក្លាយ ដើម្បីលួចយក password និងព័ត៌មាន bank account របស់ជនរងគ្រោះ។ លើសពីនេះ អ្នកគួរតែបើក two-factor authentication នៅលើគ្រប់ account សំខាន់ៗទាំងអស់។"),
    ("Technology_3", "Technology", "khmer_english", "ការធ្វើ backup data ជាប្រចាំនៅលើ local drive ឬ cloud storage ជួយការពារ important file កុំឱ្យបាត់បង់។ ប្រសិនបើថ្ងៃណាមួយទូរស័ព្ទ ឬ laptop របស់អ្នកមានបញ្ហា crash ខូចខាត អ្នកនៅតែអាច recover file ទាំងនោះមកប្រើប្រាស់វិញបាន។ យើងគួរតែបង្កើតទម្លាប់ sync រូបភាព និងកិច្ចការសំខាន់ៗយ៉ាងហោចណាស់ weekly ម្តង។"),
    ("Technology_4", "Technology", "khmer_english", "Software developer តែងតែប្រើប្រាស់បច្ចេកទេស break down បញ្ហាធំៗ ឱ្យទៅជា task តូចៗដែលងាយស្រួលដោះស្រាយ។ នៅពេលសរសេរ code និង API រួចរាល់ ពួកគេត្រូវ run unit test ជាច្រើន case ដើម្បីរក bug និង fix ឱ្យទាន់ពេល។ ការសរសេរ documentation ឱ្យបានច្បាស់ ក៏ជួយឱ្យ team member ផ្សេងទៀតអាច maintain system បានងាយស្រួលដែរ។"),
    ("Technology_5", "Technology", "khmer_english", "អត្ថបទភាសាខ្មែរមានលក្ខណៈពិសេសប្លែកពីភាសាអង់គ្លេស ព្រោះពាក្យនីមួយៗមិនសូវមាន spacing ផ្តាច់ពីគ្នាទេ។ ដូច្នេះ ការធ្វើ data cleaning និងត្រួតពិនិត្យអក្ខរាវិរុទ្ធឱ្យមាន standard តែមួយ គឺជារឿងសំខាន់បំផុតក្នុង data science។ ប្រសិនបើ training data មានភាព noisy រញ៉េរញ៉ៃ នោះ model accuracy ក៏នឹងធ្លាក់ចុះដែរ។"),
    ("Technology_6", "Technology", "khmer_english", "សូមជួយ check Wi-Fi router នៅបន្ទប់ទទួលភ្ញៀវបន្តិច ព្រោះពីព្រឹកមក internet ដើរ slow ខុសពីធម្មតា។ ខ្ញុំបានសាកល្បង restart វាឡើងវិញម្តងដែរ ប៉ុន្តែ download speed នៅតែមិនទាន់ឡើងលឿននៅឡើយ។ ប្រសិនបើ issue នេះនៅតែបន្ត យើងប្រហែលជាត្រូវ call ទៅ ISP ដើម្បីឱ្យ technician មកពិនិត្យ។"),
    ("Technology_7", "Technology", "khmer_english", "ការប្រើប្រាស់ smartphone និង screen time យូរពេកនៅមុនពេលចូលគេង អាចបណ្តាលឱ្យ eye strain និងរំខានដល់ sleep quality។ អ្នកជំនាញ recommend ឱ្យយើងបន្ថយ screen brightness និងឈប់មើលទូរស័ព្ទយ៉ាងតិចសាមសិបនាទីមុនពេលឡើងលើគ្រែ។ ជំនួសឱ្យការ scrolling social media យើងអាចស្តាប់ podcast ស្រាលៗ ឬអានសៀវភៅក្រដាសមួយចំនួនទំព័របាន។"),
    ("Technology_8", "Technology", "khmer_english", "នៅពេលយើង recording voice សម្រាប់បង្កើត AI dataset បន្ទប់ថតគួរតែ quiet និងមិនសូវមាន background noise ពីខាងក្រៅ។ Speaker គួរតែដាក់ microphone ក្នុងចម្ងាយសមរម្យពីមាត់ ហើយអាន script ដោយសំឡេងច្បាស់ៗ និង natural speed។ ក្រោយពេល record រួច យើងត្រូវ review ឡើងវិញ ដើម្បីប្រាកដថាមិនមានការអានខុសពាក្យ ឬសំឡេង glitch ឡើយ។"),
    ("Technology_9", "Technology", "khmer_english", "ការធ្វើ digital payment តាមរយៈ QR code នៅក្នុងប្រទេសកម្ពុជា កាន់តែមានភាពរីកចម្រើន និងពេញនិយមយ៉ាងខ្លាំងនៅតាមទីផ្សារនានា។ មិនថាជា supermarket ឬតូបលក់អាហារតាមផ្លូវទេ អតិថិជនអាច cashless pay ទាំងប្រាក់រៀល និងប្រាក់ដុល្លារបានយ៉ាងរហ័ស។ បច្ចេកវិទ្យានេះជួយ merchant ងាយស្រួលកត់ត្រា database និង expense tracking ប្រចាំថ្ងៃ។"),
    ("Technology_10", "Technology", "khmer_english", "Security camera ដែល connect ជាមួយ mobile app ជួយឱ្យម្ចាស់ផ្ទះអាចមើល live view ជុំវិញផ្ទះបានគ្រប់ពេលវេលា។ ទោះបីជាយើងត្រូវចេញទៅធ្វើការ ឬ remote travel នៅតាមខេត្តឆ្ងាយក៏ដោយ ក៏អាច check សកម្មភាពបានយ៉ាងងាយស្រួល។ ប៉ុន្តែយើងគួរតែ change default password របស់ឧបករណ៍ចោល ដើម្បីធានា safety និង privacy របស់គ្រួសារ។"),
    # 61-70: Health
    ("Health_1", "Health", "khmer_english", "ការ workout ទៀងទាត់យ៉ាងតិចសាមសិបនាទីក្នុងមួយថ្ងៃ ជួយពង្រឹង immune system និងកាត់បន្ថយ stress បានយ៉ាងល្អ។ អ្នកមិនចាំបាច់ទៅ gym ដែលមាន equipment ទំនើបៗនោះទេ ព្រោះការដើរលឿន jogging ឬ jump rope នៅផ្ទះក៏មានប្រយោជន៍ដែរ។ សំខាន់បំផុតគឺ consistency និងការផឹកទឹកដើម្បី hydration មុននិងក្រោយពេលហាត់ប្រាណ។"),
    ("Health_2", "Health", "khmer_english", "Doctor អើយ ពីរថ្ងៃចុងក្រោយនេះខ្ញុំមានអារម្មណ៍ថា sore throat, runny nose និង mild fever នៅពេលយប់។ ខ្ញុំបានសាកល្បងលេប painkiller ធម្មតាមួយគ្រាប់ដែរ ប៉ុន្តែ symptom ហាក់ដូចជាមិនទាន់ធូរស្រាលច្បាស់នៅឡើយទេ។ សូមលោកគ្រូពេទ្យជួយ check និងណែនាំ prescription ឱ្យបានត្រឹមត្រូវផង ដើម្បីឱ្យខ្ញុំឆាប់ recover។"),
    ("Health_3", "Health", "khmer_english", "នៅ dry season ក្នុងប្រទេសកម្ពុជា កម្តៅ UV ព្រះអាទិត្យតែងតែឡើងខ្ពស់ខ្លាំងនៅចន្លោះម៉ោងដប់មួយព្រឹកដល់ម៉ោងបីរសៀល។ ប្រសិនបើអ្នកត្រូវធ្វើការ outdoor គួរតែពាក់ long sleeve, មួកការពារកម្តៅថ្ងៃ និងផឹកទឹកឱ្យបានញឹកញាប់ជាប្រចាំ។ ការធ្វេសប្រហែសអាចបណ្តាលឱ្យងាយវិលមុខ dehydrated ឬកើត heat stroke ដោយសារអាកាសធាតុក្តៅពេក។"),
    ("Health_4", "Health", "khmer_english", "ការញ៉ាំ balanced diet ដោយបញ្ចូល green vegetables, fresh fruit និង protein គ្រប់គ្រាន់ ជាមូលដ្ឋានគ្រឹះនៃសុខភាពល្អ។ យើងគួរតែកាត់បន្ថយ sugary drinks, fried food ច្រើនប្រេង និង processed food កំប៉ុងដែលមានជាតិប្រៃលើសកម្រិត។ បើសិនជាយើងចេះជ្រើសរើសរបបអាហារត្រឹមត្រូវតាំងពីវ័យក្មេង នោះនឹងជួយការពារ chronic disease ជាច្រើននៅពេលចាស់ទៅ។"),
    ("Health_5", "Health", "khmer_english", "តាម weather forecast របស់ក្រសួងធនធានទឹក នៅចុងសប្តាហ៍នេះនឹងមាន heavy rain លាយឡំដោយ thunderstorm និង strong wind។ ប្រជាពលរដ្ឋដែលរស់នៅតាមតំបន់ low area និងក្បែរដងទន្លេ គួរតែប្រុងប្រយ័ត្នខ្ពស់ចំពោះ flood alert។ ចំណែកអ្នកដំណើរតាមទូក boat សូមផ្អាកការធ្វើដំណើរជាបណ្តោះអាសន្ននៅពេលមានរលកធំៗ។"),
    ("Health_6", "Health", "khmer_english", "បញ្ហា plastic waste កំពុងក្លាយជាកង្វល់ដ៏ធំមួយសម្រាប់ environment ទាំងនៅតំបន់ urban និងឆ្នេរសមុទ្រទូទាំងពិភពលោក។ យើងគ្រប់គ្នាអាចចូលរួមចំណែកដោះស្រាយបាន ដោយចាប់ផ្តើមពីការយក tote bag និង water bottle ផ្ទាល់ខ្លួននៅពេលទៅផ្សារ។ ក្រៅពីនេះ យើងត្រូវបោះសំរាមឱ្យចំ trash bin និងជួយញែកសំរាមដែលអាច recycle បានចេញពីសំរាមសើម។"),
    ("Health_7", "Health", "khmer_english", "ដើមឈើមានតួនាទីយ៉ាងសំខាន់ក្នុងការស្រូបយក carbon dioxide, បង្កើត shade ត្រជាក់ និងទប់ស្កាត់ soil erosion នៅរដូវវស្សា។ ការដាំដើមឈើបន្ថែមនៅតាមដងផ្លូវ សាលារៀន និងទីធ្លាផ្ទះ ជួយកែលម្អ air quality និងបង្កើត green space គួរឱ្យចង់រស់នៅ។ ដូច្នេះ យើងគួរតែរួមគ្នាថែរក្សាព្រៃឈើធម្មជាតិ និងបញ្ឈប់ illegal logging ទាំងអស់គ្នា។"),
    ("Health_8", "Health", "khmer_english", "ការថែរក្សា mental health ក៏មានសារៈសំខាន់មិនចាញ់ physical health ឡើយ ជាពិសេសនៅពេលជួបបញ្ហាស្មុគស្មាញក្នុងជីវិត។ នៅពេលអ្នកមានអារម្មណ៍ stress ឬ burnout អស់កម្លាំងចិត្ត ចូររកពេលសម្រាក ដក deep breath ឬនិយាយចែករំលែកជាមួយ trusted person។ ការទទួលស្គាល់អារម្មណ៍ខ្លួនឯង និងការសុំ support នៅពេលចាំបាច់ មិនមែនជា weakness នោះទេ។"),
    ("Health_9", "Health", "khmer_english", "នៅពេល flood season មកដល់ មនុស្សជាច្រើននៅតាម rural area ត្រូវប្រឈមមុខនឹងការលំបាកក្នុងការធ្វើដំណើរ និងការស្វែងរក clean water។ ដើម្បីការពារជំងឺរាគរូស និងជំងឺឆ្លងផ្សេងៗ ប្រជាជនគួរតែ boil ទឹកឱ្យពុះមុននឹងផឹក និងលាងដៃនឹង soap ឱ្យបានញឹកញាប់។ លើសពីនេះ ត្រូវរក្សា hygiene ជុំវិញផ្ទះ និងដេកក្នុង mosquito net ជាប្រចាំ ដើម្បីការពារ dengue fever។"),
    ("Health_10", "Health", "khmer_english", "ការជ្រើសរើស seasonal fruit មិនត្រឹមតែមានរសជាតិឆ្ងាញ់ និងត្រូវ budget ប៉ុណ្ណោះទេ ថែមទាំងមាន nutrition ខ្ពស់ទៀតផង។ នៅរដូវក្តៅ watermelon, mango និង longan អាចជួយបំពេញ hydration និងផ្តល់ភាពស្រស់ស្រាយដល់រាងកាយ។ ចំណែកការលាងសម្អាតផ្លែឈើឱ្យបានស្អាតមុននឹងញ៉ាំ ជួយកាត់បន្ថយ chemical residue ដែលអាចប៉ះពាល់ដល់សុខភាព។"),
    # 71-80: News
    ("News_1", "News", "khmer_english", "សូមគោរពជម្រាបសួរលោក លោកស្រី និងបងប្អូនទាំងអស់ welcome មកកាន់កម្មវិធី evening news។ Headline សំខាន់ៗនៅថ្ងៃនេះ រួមមានការអភិវឌ្ឍ rural infrastructure និងការបង្កើន export ផលិតផលកសិកម្មទៅកាន់ global market។ សូមបងប្អូនបន្តតាមដានព័ត៌មានលម្អិតជាមួយ reporter របស់យើងនៅទូទាំងរាជធានី និងខេត្ត។"),
    ("News_2", "News", "khmer_english", "ពិធីបុណ្យ Khmer New Year គឺជាឱកាសដ៏ពិសិដ្ឋមួយដែលប្រជាជនខ្មែរនៅគ្រប់ទិសទីនាំគ្នាធ្វើ family reunion ជួបជុំគ្រួសារ។ ក្នុងរយៈពេលបីថ្ងៃនៃពិធីបុណ្យនេះ ប្រជាពលរដ្ឋតែងតែរៀបចំចង្ហាន់យកទៅប្រគេន monk នៅតាម temple ដើម្បីឧទ្ទិសកុសលជូនដល់បុព្វការីជន។ លើសពីនេះ ក៏មាន atmosphere លេង traditional game យ៉ាងសប្បាយរីករាយ ដូចជាបោះអង្គញ់ ចោលឈូង និងទាញព្រ័ត្រជាដើម។"),
    ("News_3", "News", "khmer_english", "ប្រាសាទ Angkor Wat គឺជាសំណង់ architecture ដ៏ល្បីល្បាញ និងជា national pride ដ៏ធំធេងរបស់ប្រជាជនកម្ពុជាគ្រប់រូប។ ប្រាសាទនេះត្រូវបានកសាងឡើងនៅសតវត្សរ៍ទីដប់ពីរ ក្នុងរជ្ជកាលព្រះបាទសូរ្យវរ្ម័នទីពីរ ដោយមាន stone carving ដ៏វិចិត្ររាប់ពាន់ផ្ទាំង។ នៅឆ្នាំមួយពាន់ប្រាំបួនរយកៅសិបពីរ អង្គរវត្តត្រូវបានចុះបញ្ជីជា UNESCO World Heritage Site ជាផ្លូវការ។"),
    ("News_4", "News", "khmer_english", "ព្រះរាជពិធីបុណ្យ Water Festival បណ្តែតប្រទីប និងសំពះព្រះខែ អកអំបុក ត្រូវបានរៀបចំជា annual event រៀងរាល់ឆ្នាំនៅខែកត្តិក។ Ceremony នេះធ្វើឡើងដើម្បីរំឭកដល់គុណូបការៈនៃកងទ័ពជើងទឹកខ្មែរនាសម័យបុរាណ និងដើម្បីបង្ហាញ gratitude ដល់ព្រះគង្គា និងព្រះធរណី។ រយៈពេលបីថ្ងៃនេះ មាន big crowd រាប់លាននាក់មកជួបជុំគ្នានៅមុខ Royal Palace ដើម្បីមើល boat race យ៉ាងអធិកអធម។"),
    ("News_5", "News", "khmer_english", "សូមធ្វើ announcement ជូនអតិថិជនទាំងអស់ឱ្យបានជ្រាបថា office យើងខ្ញុំនឹង temporary closed រយៈពេលពីរថ្ងៃ។ ការផ្អាកនេះគឺដើម្បីអនុញ្ញាតឱ្យ staff ទាំងអស់បានឈប់សម្រាកក្នុងឱកាស Pchum Ben holiday ប្រពៃណីជាតិខ្មែរ។ Service ទាំងអស់នឹង resume ដំណើរការតាម normal schedule នៅថ្ងៃព្រហស្បតិ៍ វេលាម៉ោងប្រាំបីព្រឹក ហើយយើងខ្ញុំសូមអភ័យទោសចំពោះ inconvenience នេះ។"),
    ("News_6", "News", "khmer_english", "Apsara Dance និង Lakhon Khol គឺជា classic art ទស្សនីយភាពបុរាណដ៏មានតម្លៃមិនអាចកាត់ថ្លៃបានរបស់ប្រទេសកម្ពុជា។ កាយវិការទន់ភ្លន់ ការតុបតែង traditional costume ប្រណីត និងសំឡេងភ្លេងពិណពាទ្យ បានបង្ហាញពី cultural identity ខ្មែរយ៉ាងស៊ីជម្រៅ។ ការចូលរួមទស្សនា និង promote សិល្បៈទាំងនេះ គឺជាការរួមចំណែកថែរក្សា heritage ដូនតាឱ្យគង់វង្សយូរអង្វែង។"),
    ("News_7", "News", "khmer_english", "Organizing committee នៃការប្រកួត សូមថ្លែងអំណរគុណយ៉ាងជ្រាលជ្រៅចំពោះ sponsor, volunteer និង audience ទាំងអស់។ Support ដ៏សស្រាក់សស្រាំរបស់លោកអ្នក បានធ្វើឱ្យ annual sports event នេះប្រព្រឹត្តទៅដោយ smooth និងជោគជ័យយ៉ាងត្រចះត្រចង់។ យើងខ្ញុំសង្ឃឹមថានឹងបានស្វាគមន៍វត្តមានរបស់លោកអ្នកម្តងទៀតនៅក្នុង event ឆ្នាំក្រោយ។"),
    ("News_8", "News", "khmer_english", "កសិករខ្មែរភាគច្រើននៅតាមតំបន់ជនបទ កំពុងចាប់ផ្តើម harvest ស្រូវវស្សាបន្ទាប់ពីភ្លៀងធ្លាក់បានគ្រប់គ្រាន់ពេញមួយរដូវ។ បច្ចុប្បន្ន អ្នកភូមិជាច្រើនបានងាកមកប្រើប្រាស់ modern farming machinery និងបច្ចេកទេសថ្មីៗ ដើម្បីកាត់បន្ថយ labor cost និងចំណាយពេលវេលា។ ផលិតផល fragrant rice របស់កម្ពុជា ក៏ត្រូវបានគេទទួលស្គាល់គុណភាព និងមាន export market ទូលំទូលាយផងដែរ។"),
    ("News_9", "News", "khmer_english", "សូមធ្វើ announcement ជូនអ្នកដំណើរទាំងអស់ជ្រាបថា boarding gate សម្រាប់ flight ឆ្ពោះទៅកាន់ Singapore នឹងត្រូវបិទក្នុងរយៈពេលដប់ប្រាំនាទីទៀត។ សូមអ្នកដំណើរដែលមិនទាន់បានឆ្លងកាត់ security check រួសរាន់អញ្ជើញទៅកាន់ gate លេខប្រាំជាបន្ទាន់។ សូមត្រៀម passport និង boarding pass នៅក្នុងដៃ ដើម្បីឱ្យដំណើរការត្រួតពិនិត្យប្រព្រឹត្តទៅបាន fast track លឿនរហ័ស។"),
    ("News_10", "News", "khmer_english", "Sustainable development របស់ប្រទេសជាតិឱ្យមានភាពរីកចម្រើន ទាមទារឱ្យមានការចូលរួមយ៉ាងសកម្មពីប្រជាពលរដ្ឋគ្រប់មជ្ឈដ្ឋាន។ ការគោរព rule of law, ការប្រឹងប្រែងលើ education, ភាព honest ក្នុងការងារ និង teamwork ល្អ គឺជាគ្រឹះដ៏រឹងមាំសម្រាប់ future។ សង្ឃឹមថា next generation របស់កូនខ្មែរនឹងបន្តរួមសាមគ្គីគ្នាកសាងមាតុភូមិយើងឱ្យកាន់តែរុងរឿងតទៅមុខទៀត។"),
]


def write_default_catalog(catalog_path: Path, force: bool = False) -> None:
    """Generate scripts_catalog.tsv with all 80 scripts (extensible to 160+)."""
    if catalog_path.exists() and not force:
        print(f"[SKIP] {catalog_path} already exists. Pass --force to overwrite.")
        return

    rows = [
        {
            "script_id": str(idx),
            "filename_stem": stem,
            "category": category,
            "condition": condition,
            "transcript": clean_transcript(text),
        }
        for idx, (stem, category, condition, text) in enumerate(DEFAULT_80_SCRIPTS, start=1)
    ]
    write_tsv(rows, catalog_path, fieldnames=CATALOG_COLUMNS)
    print(f"Created catalog with {len(DEFAULT_80_SCRIPTS)} scripts: {catalog_path}")


def load_catalog(catalog_path: Path) -> list[dict[str, str]]:
    """Load scripts catalog from TSV (supports 30, 80, 160, or any number of rows)."""
    fieldnames, rows = read_tsv(catalog_path)
    missing_cols = [c for c in CATALOG_COLUMNS if c not in fieldnames]
    if missing_cols:
        raise ValueError(f"Catalog {catalog_path} is missing columns: {missing_cols}")
    return rows


def assign_splits(
    matched_items: list[dict[str, str]],
    split_mode: str,
    dev_ratio: float,
) -> dict[str, str]:
    """
    Assign split dynamically for any dataset size (30, 80, 160, etc.).
    - split_mode == 'stratified': first `dev_ratio` of each category -> team_dev, rest -> team_test
    - otherwise: assign the literal split name (e.g., 'team_train') to every row
    """
    if split_mode != "stratified":
        return {item["clip_id"]: split_mode for item in matched_items}

    by_category: dict[str, list[str]] = defaultdict(list)
    for item in matched_items:
        by_category[item["category"]].append(item["clip_id"])

    splits: dict[str, str] = {}
    for _, clip_ids in by_category.items():
        n_dev = int(round(len(clip_ids) * dev_ratio))
        if dev_ratio > 0 and len(clip_ids) >= 2:
            n_dev = max(1, min(len(clip_ids) - 1, n_dev))
        for i, cid in enumerate(clip_ids):
            splits[cid] = "team_dev" if i < n_dev else "team_test"
    return splits


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Dynamic catalog-driven processor for Vath's Khmer/English recordings.")
    parser.add_argument("--init-catalog", action="store_true", help="Create scripts_catalog.tsv with all 80 scripts.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing catalog when using --init-catalog.")
    parser.add_argument("--catalog", type=Path, default=Path("data/metadata/scripts_catalog.tsv"), help="Path to scripts catalog TSV.")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/panhavath"), help="Folder containing your recorded audio files.")
    parser.add_argument("--out-dir", type=Path, default=Path("data/processed/vath"), help="Output folder for audio + TSV.")
    parser.add_argument("--audio-prefix", type=str, default="audio", help="Relative folder prefix in audio_path column.")
    parser.add_argument("--to-wav", action="store_true", help="Convert audio to 16 kHz mono 16-bit PCM WAV via ffmpeg.")

    # Metadata & dynamic ID/split options
    parser.add_argument("--collector", type=str, default="vath", help="Collector name (also used as clip_id prefix).")
    parser.add_argument("--speaker-id", type=str, default="vath", help="Speaker ID value.")
    parser.add_argument("--source", type=str, default="team_recording", help="Source column value.")
    parser.add_argument("--consent-project", type=str, default="yes", help="consent_project column value.")
    parser.add_argument("--consent-cloud", type=str, default="yes", help="consent_cloud column value.")
    parser.add_argument("--reviewed-by", type=str, default="", help="reviewed_by column value.")
    parser.add_argument(
        "--id-mode",
        choices=["fixed", "sequential"],
        default="fixed",
        help="'fixed' uses script_id (Everyday_1 -> vath_001, Numbers_1 -> vath_031); 'sequential' packs found clips 1..N.",
    )
    parser.add_argument("--start-id", type=int, default=1, help="Starting number when --id-mode=sequential.")
    parser.add_argument(
        "--split-mode",
        type=str,
        default="stratified",
        help="'stratified' (team_dev/team_test per category) or a fixed split name like 'team_train'.",
    )
    parser.add_argument("--dev-ratio", type=float, default=0.20, help="Dev ratio for stratified split (default: 0.20).")
    parser.add_argument(
        "--clean-old-tsv",
        action="store_true",
        help="Remove older <collector>_*_recordings.tsv files in --out-dir.",
    )
    args = parser.parse_args()

    if args.init_catalog:
        write_default_catalog(args.catalog, force=args.force)
        return

    if args.to_wav:
        ensure_ffmpeg()

    if not args.catalog.exists():
        print(f"Catalog {args.catalog} not found -> auto-creating default 80-script catalog...")
        write_default_catalog(args.catalog)

    catalog_rows = load_catalog(args.catalog)
    raw_audio_map = index_audio_by_stem(args.raw_dir)

    out_audio_dir = args.out_dir / args.audio_prefix
    out_audio_dir.mkdir(parents=True, exist_ok=True)

    # 1) Match available audio files against catalog (dynamic: handles 30, 50, 80, 160+ automatically)
    matched: list[dict[str, str]] = []
    unmatched_catalog: list[str] = []
    matched_stems: set[str] = set()
    seq_counter = args.start_id

    for entry in catalog_rows:
        stem = entry["filename_stem"].strip()
        src = raw_audio_map.get(stem.lower())
        if src is None:
            unmatched_catalog.append(stem)
            continue

        matched_stems.add(stem.lower())
        if args.id_mode == "fixed":
            num_id = int(entry["script_id"])
        else:
            num_id = seq_counter
            seq_counter += 1

        clip_id = f"{args.collector}_{num_id:03d}"
        matched.append(
            {
                "clip_id": clip_id,
                "src": str(src),
                "category": entry["category"].strip() or "default",
                "condition": entry["condition"].strip() or "khmer_english",
                "transcript": clean_transcript(entry["transcript"]),
            }
        )

    # 2) Compute dynamic splits across all matched clips
    split_map = assign_splits(matched, args.split_mode, args.dev_ratio)

    # 3) Copy / convert audio and assemble 12-column TSV rows
    tsv_rows: list[dict[str, str]] = []
    out_of_range: list[tuple[str, float]] = []

    for item in matched:
        src = Path(item["src"])
        clip_id = item["clip_id"]
        ext = ".wav" if args.to_wav else src.suffix.lower()
        dst_filename = f"{clip_id}{ext}"
        dst_path = out_audio_dir / dst_filename

        if args.to_wav:
            convert_to_wav_16k(src, dst_path)
        else:
            shutil.copy2(src, dst_path)

        duration = get_duration_sec(dst_path)
        if duration is not None and (duration < 15.0 or duration > 30.0):
            out_of_range.append((clip_id, duration))

        tsv_rows.append(
            {
                "clip_id": clip_id,
                "audio_path": to_posix_relpath(args.audio_prefix, dst_filename),
                "transcript": item["transcript"],
                "speaker_id": args.speaker_id,
                "collector": args.collector,
                "condition": item["condition"],
                "split": split_map[clip_id],
                "duration_sec": "" if duration is None else f"{duration:.2f}",
                "source": args.source,
                "consent_project": args.consent_project,
                "consent_cloud": args.consent_cloud,
                "reviewed_by": args.reviewed_by,
            }
        )

    # Dynamic output TSV filename based on collector + actual clip count
    out_tsv = args.out_dir / f"{args.collector}_{len(tsv_rows)}_recordings.tsv"
    write_tsv(tsv_rows, out_tsv, fieldnames=TSV_COLUMNS)
    handle_existing_tsvs(
        args.out_dir,
        f"{args.collector}_*_recordings.tsv",
        out_tsv,
        clean_old=args.clean_old_tsv,
    )

    # Summary report
    extra_audio = sorted(p.name for k, p in raw_audio_map.items() if k not in matched_stems)
    split_counts = dict(Counter(r["split"] for r in tsv_rows))
    cond_counts = dict(Counter(r["condition"] for r in tsv_rows))

    print(f"Processed {len(tsv_rows)} / {len(catalog_rows)} catalog scripts.")
    print(f"Splits:     {split_counts}")
    print(f"Conditions: {cond_counts}")
    print(f"TSV saved:   {out_tsv}")
    print(f"Audio saved: {out_audio_dir}")

    if unmatched_catalog:
        print(f"\n[INFO] {len(unmatched_catalog)} catalog scripts not yet recorded (skipped safely).")
        print(
            f"       Next expected: {', '.join(unmatched_catalog[:5])}"
            + (" ..." if len(unmatched_catalog) > 5 else "")
        )

    if extra_audio:
        print(
            f"\n[WARNING] {len(extra_audio)} audio file(s) in {args.raw_dir} "
            f"did not match any filename_stem in {args.catalog}:"
        )
        for name in extra_audio:
            print(f"  - {name}")

    if out_of_range:
        print("\n[WARNING] Clips outside 15s-30s range:")
        for cid, dur in out_of_range:
            print(f"  - {cid}: {dur:.2f}s")


if __name__ == "__main__":
    main()