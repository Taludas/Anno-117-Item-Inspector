import tkinter as tk
from tkinter import ttk, filedialog, font as tkfont
from PIL import Image, ImageTk
import csv
import contextlib
import xml.etree.ElementTree as ET
import os
import re
import webbrowser
import json
import sys
import platform
import threading
import unicodedata
import urllib.request
import urllib.error
import _version

# Visual Styles
BG_MAIN = "#0b192c"
BG_SECTION = "#162a45"
FG_MAIN = "#ffffff"
FG_DIM = "#aaaaaa"

# Fonts
FONT_TITLE = ("Playfair Display SC", 16, "bold")
FONT_DESC = ("Marcellus", 11, "italic")
FONT_HEADER = ("Playfair Display SC", 13, "bold")
FONT_BODY = ("Marcellus", 13)
FONT_UI_BOLD = ("Marcellus", 14, "bold")
FONT_SMALL = ("Marcellus", 12)
FONT_HALF_SPACE = ("Marcellus", 5)

# Icon Rarity Colors and Loca
RARITY_COLORS = {
    "Common": "#32a852",
    "Rare": "#326ba8",
    "Epic": "#8032a8",
    "Legendary": "#d4af37",
    "Unique": "#eba117",
    "Mythic": "#cb643c",
    "None": "#333333"
}

RARITY_LOCA_MAPPING = {
    "Common": "-6912278317458973655",
    "Uncommon": "-6906076503927319029",
    "Rare": "-6905062142041500517",
    "Epic": "-6907577562514031859",
    "Legendary": "-6909465036342822366",
    "Unique": "-6914484556772811597",
    "Mythic": "-6907082968620178096"
}

# Fixed display order for the rarity filter dropdown, regardless of language.
# Any rarity not listed here (e.g. "None", "Uncommon") sorts alphabetically at the end.
RARITY_ORDER = ["Common", "Rare", "Epic", "Legendary", "Unique", "Mythic"]

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def get_config_path():
    """Returns a path to config.json in the user's AppData folder"""
    app_name = "Anno 117 Item Inspector"

    system = platform.system()
    if system == "Windows":
        # Points to C:\Users\<User>\AppData\Roaming\Anno 117 Item Inspector
        base_dir = os.path.join(os.environ.get('APPDATA') or os.path.expanduser("~"), app_name)
    elif system == "Darwin":
        base_dir = os.path.join(os.path.expanduser("~"), "Library", "Application Support", app_name)
    else:
        # Linux / BSD: XDG config dir (~/.config by default)
        xdg = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
        base_dir = os.path.join(xdg, app_name)

    # Create the directory if it doesn't exist yet
    os.makedirs(base_dir, exist_ok=True)

    return os.path.join(base_dir, "config.json")

CONFIG_FILE = get_config_path()

# Configuration
BASE_ICON_PATH = '.'
# Compact per-game-version data packages (built by build_version_data.py) - the full in-game assets.xml / texts_*.xml are not shipped.
VERSIONS_DIR = resource_path('data/versions')

GITHUB_REPO = "Taludas/Anno-117-Item-Inspector"

LANGUAGES = [
    'english', 'german', 'french', 'italian', 'spanish', 'russian', 'polish', 'japanese', 'korean', 'brazilian', 'simplified_chinese', 'traditional_chinese'
]

# Constants & IDs
ADDITIONAL_EFFECTS_ID = ["data/ui/fhd/base/icon_content/items_general/icon_2d_item_scope_radius.png", "-6916464905928465879"]
PRICE_LABEL_ID = ["data/ui/fhd/base/icon_content/generic/icon_2d_category_economy.png", "-6906740458081347201"]
BOOST_HEADER_ID = ["data/ui/fhd/base/icon_content/generic/icon_2d_enlarge.png", "-6902725718800634074"]

# Buff Effects
BUFF_EFFECT_MAPPING = {
    "AccuracyArcherModuleUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_accuracy.png", "-6911855274850644762"],
    "AccuracyBallistaModuleUpgrage": ["data/ui/fhd/base/icon_content/military/icon_2d_accuracy.png", "-6907865508483901738"],
    "AccuracyCatapultModuleUpgrage": ["data/ui/fhd/base/icon_content/military/icon_2d_accuracy.png", "-6903547229044160126"],
    "AccuracyUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_accuracy.png", "-6914510932562426253"],
    "ActiveTradePriceInPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_percentage.png", "-6904910338903030922"],
    "AddedFertility": ["data/ui/fhd/base/icon_content/generic/icon_2d_fertility.png", "-6911374437279007671"],
    "AdditionalLoadingSpeedInPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_ship_civilian.png", "-6913245221430448853"],
    "AdditionalMoneyIncome": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6907832455942731395"],
    "AdditionalOutput": ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_goods.png", "-6899820196143793484"],
    "AdditionalPercentage": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_reward_buff.png", "-6907497495990126878"],
    "AdditionalWorkforces": ["data/ui/fhd/base/icon_content/generic/icon_2d_meta_profile.png", "-6902792103058113405"],
    "AqueductConsumedWaterUpgrade": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_irrigation_water_capacity_1.png", "-6900173698993465429"],
    "AqueductWaterSupplyUpgrade": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_irrigation_water_capacity_1.png", "-6901410119100201615"],
    "DistributorConsumedWaterUpgrade": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_irrigation_water_capacity_1.png", "-6900173698993465429"],
    "GoodConsumptionUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_consumption.png", "-6916926126237868583"],
    # Only used for the effect dropdown/filter label -- the actual line rendering builds a full custom sentence in res_emb and doesn't consult this mapping.
    "GenerateLimitedLode": ["data/ui/fhd/base/icon_content/generic/icon_2d_fertility.png", "-6910834639284735326"],
    "ArmorUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_defense_armor.png", "-6916173326961563427"],
    "AttackCone_BallistaModule": ["data/ui/fhd/base/icon_content/generic/icon_2d_arrow_stylized_down.png", "-6908156295089722167", "-6906254771419500991"],
    "AttackCone_CatapultModule": ["data/ui/fhd/base/icon_content/generic/icon_2d_arrow_stylized_down.png", "-6908156295089722167", "-6904022497762596337"],
    "AttackSpeedArcherModulePercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_speed.png", "-6907471390180921660"],
    "AttackSpeedBallistaModulePercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_speed.png", "-6900615996648907081"],
    "AttackSpeedCatapultModulePercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_speed.png", "-6914364061449956903"],
    "AttackSpeedRangedPercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_speed.png", "-6916798165698611871"],
    "AttackSpeedTorchPercentualUpgrade": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_incident_minor_fire.png", "-6904582095030413595"],
    "AttributeModifierInPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_arrow_up.png", "-6905501351022478370"],
    "BaseHealthUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_plus.png", "-6908494598081338492"],
    "Belief": ["data/ui/fhd/base/icon_content/religion/icon_2d_religion.png", "-6917117282888968611"],
    "BuffBaseSpeedUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_rushing_to.png", "-6899782450596141269"],
    "BuffFavorableWindAngle": ["data/ui/fhd/base/icon_content/generic/icon_2d_wind_direction.png", "-6917509324150509842"],
    "BuffReduceCargoImpactUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_rushing_to.png", "-6917314961146315631"],
    "BuffReduceDamageImpactUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_rushing_to.png", "-6915299435512831228"],
    "BuffReduceNegativeWindImpactUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_wind_direction.png", "-6904284175891437012"],
    "BuffReduceNegativeRiverCurrentImpactUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_speed_fast.png", "-6903205918667571422"],
    "BuffTransferSpeedUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_province_map.png", "-6914547372679383539"],
    "CanUseForest": ["data/ui/fhd/base/icon_content/infrastructure/icon_3d_resource_forest.png", "-6906268553696161885"],
    "CanUseMarsh": ["data/ui/fhd/base/icon_content/infrastructure/icon_3d_resource_marsh.png", "-6914826481896353728"],
    "CanUseMeadow": ["data/ui/fhd/base/icon_content/infrastructure/icon_3d_resource_meadow.png", "-6908731335818162955"],
    "ChangeNeedAttributesOf": ["data/ui/fhd/base/icon_content/generic/icon_2d_additional_need_attributes.png", "-6916727109582534166"],
    "ConstructionCostInPercent": ["data/ui/fhd/base/icon_content/construction_tools/icon_2d_construction_materials.png", "-6905220259948887554"],
    "ConstructionSpeedInPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_remaining_time.png", "-6916588842784089099"],
    "ConsumptionModifierInPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_repeatable.png", "-6902845924876156586"],
    "DefenseUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_defense_base.png", "-6916234667073216072"],
    "DiscoveryRadiusUpgrade": ["data/ui/fhd/base/icon_content/items_general/icon_2d_item_scope_radius.png", "-6912851074397281398"],
    "DistanceAttackRangeArcherModulePercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_range.png", "-6913771487903800801"],
    "DistanceAttackRangeBallistaModulePercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_range.png", "-6900440828800548713"],
    "DistanceAttackRangeCatapultModulePercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_range.png", "-6908752606907018381"],
    "DistanceAttackRangePercentualUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_attack_range.png", "-6900632430001524951"],
    "EncampedUnitScalingFactorUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6916806603637230261"],
    "EncampedUnitSelfHealMultiplierUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_building_tier_max.png", "-6905174277262380495"],
    "FactoryRangePercentageUpgrade": ["data/ui/fhd/base/icon_content/transporter_cart/icon_2d_cart_empty.png", "-6905430209589419363"],
    "FireSafety": ["data/ui/fhd/base/icon_content/attributes/icon_2d_fire_safety.png", "-6913876283495722297"],
    "FuelDurationPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_frequency.png", "-6901428646395682482"],
    "Happiness": ["data/ui/fhd/base/icon_content/attributes/icon_2d_happiness.png", "-6915056271707822368"],
    "HealBuildingsPerMinuteUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_building_tier_max.png", "-6904744989082029193"],
    "HealPerMinuteUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_building_tier_max.png", "-6909031806713637632"],
    "HealRadiusUpgrade": ["data/ui/fhd/base/icon_content/items_general/icon_2d_item_scope_radius.png", "-6902642577827438950"],
    "Health": ["data/ui/fhd/base/icon_content/attributes/icon_2d_health.png", "-6912510107473053226"],
    "IncidentImmunity": ["data/ui/fhd/base/icon_content/generic/icon_2d_warning.png", "-6905739525374090419"],
    "InputAmountUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_goods.png", "-6900576451581047741"],
    "Knowledge": ["data/ui/fhd/base/icon_content/attributes/icon_2d_techtree_knowledge.png", "-6908049578864304337"],
    "LandTax": ["data/ui/fhd/base/icon_content/attributes/icon_2d_income.png", "-6905885150396558664"],
    "LoadingSpeedUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_ship_civilian.png", "-6911162818502702769"],
    "MaintenanceFactorUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6903385320568856769"],
    "MaximumMoraleUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_morale.png", "-6917319967366727198"],
    "MaximumRepairTargetsUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_repeatable.png", "-6904878606025953416"],
    "MeshGraphUpkeep": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6903385320568856769"],
    "MinDistanceBetweenTowersBuff": ["data/ui/fhd/base/icon_content/items_general/icon_2d_item_scope_radius.png", "-6917486192068866197"],
    "ModuleLimitPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_paste.png", "-6913343185575431361"],
    "Money": ["data/ui/fhd/base/icon_content/attributes/icon_2d_income.png", "-6910799479763478465"],
    "NeededAreaUpgrade": ["data/ui/fhd/base/icon_content/items_general/icon_2d_item_scope_radius.png", "-6915963651705874185"],
    "OffenseArcherModuleRangedUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_offense.png", "-6902617017467231785"],
    "OffenseBallistaModuleRangedUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_offense.png", "-6909984235779738348"],
    "OffenseCatapultModuleRangedUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_offense.png", "-6906754297935564907"],
    "OffenseChargeUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_offense.png", "-6907642198169893607"],
    "OffenseMeleeUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_offense.png", "-6914624354330523363"],
    "OffenseRangedUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_offense.png", "-6901124448895689147"],
    "OverflowStorageRiskMultiplierUpgrade": ["data/ui/fhd/dlc03/icon_content/granary/icon_2d_storage_overflow.png", "-6913992260309554754"],
    "PassiveRuinRepairSpeedUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_rebuild.png", "-6902214522674861072"],
    "PassiveTradeProfitModifier": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6909300745746637117"],
    "PassiveTradeReward": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6909300745746637117"],
    "PipeCapacityUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_category_marsh_drainage.png", "-6908505536770437697"],
    "Population": ["data/ui/fhd/base/icon_content/attributes/icon_2d_population.png", "-6916310552575698080"],
    "Prestige": ["data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png", "-6911554866663245776"],
    "ProductivityUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_productivity.png", "-6901457306120429160"],
    "ProvidedNeedUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_consumption.png", "-6906821818431502107"],
    "RadiusEffectRangeUpgrade": ["data/ui/fhd/base/icon_content/items_general/icon_2d_item_scope_radius.png", "-6906345630532600075"],
    "RadiusEffectRangeTarget": ["data/ui/fhd/base/icon_content/items_general/icon_2d_item_scope_radius.png", "-6906345630532600075"],
    "FestivalEffectDurationPercentageUpgrade": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6917495746025386252"],
    "AdditionalNeedsDemand": ["data/ui/fhd/base/icon_content/generic/icon_2d_additional_need_attributes.png", "-6913499004383754082"],
    "RecruitmentCostInPercent": ["data/ui/fhd/base/icon_content/construction_tools/icon_2d_construction_materials.png", "-6900175465122901010"],
    "RecruitmentSpeedInPercent": ["data/ui/fhd/base/icon_content/generic/icon_2d_remaining_time.png", "-6912203919785395737"],
    "ReplaceInputs": ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_rotation.png", "-6909767605057018144"],
    # Only used for the effect dropdown/filter label -- the line rendering builds a full custom sentence in res_emb ("Self-supply {}") and doesn't consult this mapping.
    "SelfSupplyInput": ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_rotation.png", "-6902431379744152273"],
    "ReplaceWorkforce": ["data/ui/fhd/base/icon_content/construction_tools/icon_2d_tools.png", "-6900271494650358300"],
    "ResolverRangeUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_patrol_range.png", "-6899682999703418604"],
    "ResolverRepairDurationUpgrade": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_rebuild_time.png", "-6908683155652934058"],
    "ResolverResolveDurationUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_remaining_time.png", "-6901804608838418377"],
    "ResolverUnitCountUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_break_camp.png", "-6911863755390981443"],
    "RewardMoneyPerDestroyedBuildingUpgrade": ["data/ui/fhd/base/icon_content/attributes/icon_2d_income.png", "-6914993701769861740"],
    "RewardMoneyPerDestroyedShipUpgrade": ["data/ui/fhd/base/icon_content/attributes/icon_2d_income.png", "-6905414924283098115"],
    "SelfHealUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_building_tier_max.png", "-6906905232291239015"],
    "SellPriceFactorUpgrade": ["data/ui/fhd/base/icon_content/attributes/icon_2d_income.png", "-6912306538068974009"],
    "ShieldUpgrade": ["data/ui/fhd/base/icon_content/military/icon_2d_defense_shield.png", "-6915348409801369648"],
    "SlotCountUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_goods.png", "-6901072862113090986"],
    "SocketCountUpgrade": ["data/ui/fhd/base/icon_content/generic/icon_2d_category_civic.png", "-6908073095614905585"],
    "StorageCapacityModifier": ["data/ui/fhd/base/icon_content/generic/icon_2d_storage_capacity.png", "-6910269557488986844"],
    "WorkforceMaintenanceFactorUpgrade": ["data/ui/fhd/base/icon_content/attributes/icon_2d_population.png", ["-6912050764580404020", "-6910974881837699422"]],
    "WorkforceModifierInPercent": ["data/ui/fhd/base/icon_content/construction_tools/icon_2d_tools.png", "-6902123928322850502"]
}

# Niche
NICHE_LOCA_MAPPING = {
    "Finance": ["data/ui/fhd/base/icon_content/attributes/icon_2d_income.png", "-6914140938188892301"],
    "Religion": ["data/ui/fhd/base/icon_content/religion/icon_2d_religion.png", "-6914559624031392856"],
    "Research": ["data/ui/fhd/base/icon_content/attributes/icon_2d_techtree_knowledge.png", "-6915178130906922013"],
    "Culture": ["data/ui/fhd/base/icon_content/attributes/icon_2d_happiness.png", "-6900022411251645295"],
    "Economy": ["data/ui/fhd/base/icon_content/generic/icon_2d_productivity.png", "-6901647246967713753"],
    "Agriculture": ["data/ui/fhd/base/icon_content/attributes/icon_2d_health.png", "-6917159103013214000"],
    "Diplomacy": ["data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png", "-6910372341984870934"],
    "Military": ["data/ui/fhd/base/icon_content/attributes/icon_2d_fire_safety.png", "-6899994156946737926"],
    "Nautics": ["data/ui/fhd/base/icon_content/generic/icon_2d_nautical.png", "-6909918878210610862"]
}

# Incidents
INCIDENT_MAPPING = {
    "Disease": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_incident_minor_illness.png", "-6900581410579948849"],
    "Plague": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_incident_major_illness.png", "-6905547679383140251"],
    "Fire": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_incident_minor_fire.png", "-6909498465775769599"],
    "Inferno": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_incident_major_fire.png", "-6902978744771256478"],
    "Unrest": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_incident_minor_riot.png", "-6913158135862449542"],
    "Rebellion": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_incident_major_riot.png", "-6908386764451142720"],
    "Tremors": ["data/ui/fhd/dlc01/icon_content/incident/icon_2d_incident_tremor.png", "-6902990154555949770"],
}

# Allocation
SLOT_LOCA_MAPPING = {
    "Villa": ["data/ui/fhd/base/icon_content/generic/icon_2d_villa.png", "-6906804867337495474"],
    "Ship": ["data/ui/fhd/base/icon_content/generic/icon_2d_ship.png", "-6910306070209971020"]
}

# Compare Ops Boost Hints
COMPARE_OPS = {
    "AtLeast": "≥", "AtMost": "≤", "Equals": "=", "LessThan": "<", "MoreThan": ">"
}

# Conditions Boost Hints
CONDITION_TYPES = {
    "ConditionNeedAttributeCounter": ["-6907409456541782824", "-6914796270700478523"],
    "ConditionObjectCount": "-6909050664680798634",
    "ConditionItemUsed": "-6914628682709519748",
    "ConditionActiveEmperor": ["-6909286393160361264", "-6910778800790301118"],
    "ConditionReligion": "-6914126446077893143",
    "ConditionMonumentEventActive": "-6912188219464097135",
    "ConditionEmperorRelation": ["-6900988673237471031", "-6909286393160361264"],
    "ConditionDiplomacyState": "-6901372654787949026",
    "ConditionWarState": "-6916305455916138439",
    "ConditionDominantPatron": "-6917281781830473807",
    "ConditionInStorage": ["-6904656400857447148", "-6916792298682888435"],
    "ConditionTradeRouteCount": "-6915569607474692589",
    "ConditionFestivalActive": ["-6911236995181305030", "-6908773579491322283"],
    "ConditionRaceOutcome": "-6899894517186160753",
    "ConditionRomanization": "-6913593039832459545"
}

# "All" - shown for ConditionFestivalActive when no specific festival GUID is set (any festival qualifies)
FESTIVAL_ANY_ID = "-6915762395677959303"

# No Religion Condition
RELIGION_ZERO_ID = "-6899884938127726030"

# Have Goods in island storage Condition
STORAGE_LOCA_ID = ["-6904656400857447148", "-6916792298682888435"]

# Condition Attributes
CONDITION_ATTRIBUTES = {
    "Belief": "-6917117282888968611",
    "FireSafety": "-6913876283495722297",
    "Happiness": "-6915056271707822368",
    "Health": "-6912510107473053226",
    "Knowledge": "-6908049578864304337",
    "Money": "-6910799479763478465",
    "Prestige": "-6911554866663245776",
    "Population": "-6916310552575698080",
    "NavalStrength": "-6903178156203890847",
    "ArmyStrength": "-6916030253858215742",
    "MoneyBalance": "-6910768626546451500",
    "ActiveEmperorReputation": ["-6900988673237471031", "-6909286393160361264"],
    "ContractsCompleted": "-6915965511056834686",
    "ShipsSoldToParticipant": "-6915345810045190210",
    "IslandsDiscovered": "-6917195644310704229",
    "ItemsInStock": ["-6914097598100160370", "-6916792298682888435"],
}

# Condition Scope
CONDITION_LOCATIONS = {
    "Area": "-6902656537549924720",
    "Session": ["-6914487889124229090", "-6907135442311038421"]
}

# Condition Emperor Relation
EMPEROR_RELATION_VALUES = {
    "HostileZone": "-6917403091401205128",
    "UnrulyZone": "-6915583492848202370",
    "CasualZone": "-6914671557303069450",
    "EffortZone": "-6917351903766265206",
    "ChallengeZone": "-6901978489714054004",
    "Rebellion": "-6912555987231726209",
    "ProConsul": "-6904131997685258147",
    "Consul": "-6916032052665441306"
}

# Condition Diplomacy Status
DIPLOMACY_STATE_VALUES = {
    "Undiscovered": "-6910984867916216313",
    "Alliance": "-6909792988828917153",
    "DefensivePact": "-6913251946263130178",
    "Peace": "-6913646454384213306",
    "War": "-6903421091051165993"
}

# Condition Ship Modules
MODULE_MAPPING = {
    "RequiredModuleCount": "-6903948808470486709",
    "RequiredMilitaryModuleCount": ["-6903948808470486709", "-6905451000995360298"],
    "ShipConfiguration": "-6910601933138024387"
}

# Manual GUID Mappings
MANUAL_GUID_MAP = {
    "52097": ["-6914984016984180941", "-6912105848696448949"],
    "113059": "-6907933155664049947"
}

# RewardPool GUID Mappings
REWARD_POOL_MAPPING = {
    "43017": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_caeso.png", "-6911896607082319713"],
    "43018": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_trader_diana.png", "-6916713046177402308"],
    "43019": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523"],
    "43020": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_trader_manx.png", "-6910353931395472437"],
    "43021": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_trader_corvinus.png", "-6913545710924920342"],
    "43022": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_voada.png", "-6917151211833228038"],
    "145045": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_trader_caecilia.png", "-6910597003872763071"],
    "64766": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_dorian.png", "-6907653836002759647", "-6914762194635081755"],
    "64767": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_dorian.png", "-6907653836002759647", "-6915564870584412590"],
    "64768": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_dorian.png", "-6907653836002759647", "-6916763202365380332"],
    "64769": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_tarragon.png", "-6907715955237745360", "-6914762194635081755"],
    "64770": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_tarragon.png", "-6907715955237745360", "-6915564870584412590"],
    "64771": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_tarragon.png", "-6907715955237745360", "-6916763202365380332"],
    "64772": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_licia.png", "-6913848851309955011", "-6914762194635081755"],
    "64773": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_licia.png", "-6913848851309955011", "-6915564870584412590"],
    "64774": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_licia.png", "-6913848851309955011", "-6916763202365380332"],
    "64775": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_athr.png", "-6910833454643017908", "-6914762194635081755"],
    "64776": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_athr.png", "-6910833454643017908", "-6915564870584412590"],
    "64777": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_athr.png", "-6910833454643017908", "-6916763202365380332"],
    "64778": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_zarai.png", "-6917026237016363604", "-6914762194635081755"],
    "64779": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_zarai.png", "-6917026237016363604", "-6915564870584412590"],
    "64780": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_zarai.png", "-6917026237016363604", "-6916763202365380332"],
    "64781": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_concordia.png", "-6907727125079325428", "-6914762194635081755"],
    "64782": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_concordia.png", "-6907727125079325428", "-6915564870584412590"],
    "64783": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_concordia.png", "-6907727125079325428", "-6916763202365380332"],
    "64784": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_neferneru.png", "-6915743260076865937", "-6914762194635081755"],
    "64785": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_neferneru.png", "-6915743260076865937", "-6915564870584412590"],
    "64786": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_rival_neferneru.png", "-6915743260076865937", "-6916763202365380332"],
    "64787": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_diana.png", "-6916713046177402308", "-6914762194635081755"],
    "64788": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_diana.png", "-6916713046177402308", "-6915564870584412590"],
    "64789": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_diana.png", "-6916713046177402308", "-6916763202365380332"],
    "64790": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523", "-6914762194635081755"],
    "64791": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523", "-6915564870584412590"],
    "64792": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523", "-6916763202365380332"],
    "64793": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_caeso.png", "-6911896607082319713", "-6914762194635081755"],
    "64794": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_caeso.png", "-6911896607082319713", "-6915564870584412590"],
    "64795": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_caeso.png", "-6911896607082319713", "-6916763202365380332"],
    "64796": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_corvinus.png", "-6913545710924920342", "-6914762194635081755"],
    "64797": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_corvinus.png", "-6913545710924920342", "-6915564870584412590"],
    "64798": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_corvinus.png", "-6913545710924920342", "-6916763202365380332"],
    "64799": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_manx.png", "-6910353931395472437", "-6914762194635081755"],
    "64800": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_manx.png", "-6910353931395472437", "-6915564870584412590"],
    "64801": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_manx.png", "-6910353931395472437", "-6916763202365380332"],
    "64802": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_voada.png", "-6917151211833228038", "-6914762194635081755"],
    "64803": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_voada.png", "-6917151211833228038", "-6915564870584412590"],
    "64804": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_voada.png", "-6917151211833228038", "-6916763202365380332"],
    "145046": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_caecilia.png", "-6910597003872763071", "-6914762194635081755"],
    "145047": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_caecilia.png", "-6910597003872763071", "-6915564870584412590"],
    "145048": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_caecilia.png", "-6910597003872763071", "-6916763202365380332"],
    "79669": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_economic.png", "-6906931485680097276", "-6906931485680097276"],
    "79670": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_civic.png", "-6915741635554061343", "-6915741635554061343"],
    "79671": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_military.png", "-6909604399726531068", "-6909604399726531068"],
    "95375": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_caeso.png", "-6911896607082319713"],
    "95439": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_rival_dorian.png", "-6907653836002759647"],
    "95440": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_rival_tarragon.png", "-6907715955237745360"],
    "95441": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_rival_licia.png", "-6913848851309955011"],
    "95442": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_rival_athr.png", "-6910833454643017908"],
    "95443": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_rival_zarai.png", "-6917026237016363604"],
    "95444": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_rival_concordia.png", "-6907727125079325428"],
    "95445": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_rival_neferneru.png", "-6915743260076865937"],
    "95446": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_trader_diana.png", "-6916713046177402308"],
    "95447": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523"],
    "95448": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_trader_corvinus.png", "-6913545710924920342"],
    "95449": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_trader_manx.png", "-6910353931395472437"],
    "95450": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_pirate_voada.png", "-6917151211833228038"],
    "95452": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_empress_julia.png", "-6917064935972779595"],
    "95453": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_emperor_calidus.png", "-6903528267829072805"],
    "145049": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_trader_caecilia.png", "-6910597003872763071"],
    "122533": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/attributes/icon_2d_happiness.png", "-6908176692369518815"],
    "122534": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/attributes/icon_2d_health.png", "-6909503110265739293"],
    "122535": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/attributes/icon_2d_fire_safety.png", "-6915877880140582624"],
    "122536": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_religion.png", "-6913083066444049357"],
    "122537": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/attributes/icon_2d_techtree_knowledge.png", "-6910662342821446253"],
    "122538": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png", "-6899731952442968805"],
    "122539": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/diplomacy/icon_2d_war_total.png", "-6901395514162112757"],
    "122540": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/colosseum/icon_2d_colosseum_phase_base.png", "-6908928132728089827"],
    "122541": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_deity_mars.png", "-6914923149854169904"],
    "122542": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_deity_ceres.png", "-6909867291834833909"],
    "122543": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_deity_neptune.png", "-6903703426580683222"],
    "122544": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_deity_mercury.png", "-6906276675127952394"],
    "122545": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_deity_epona.png", "-6907991623289664677"],
    "122546": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_deity_cernunnos.png", "-6900196985132589583"],
    "122547": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/base/icon_content/religion/icon_2d_deity_minerva.png", "-6914573601432067141"],
    "145050": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/dlc01/icon_content/religion/icon_2d_deity_vulcanus.png", "-6913008330424928700"],
    # Visitors feature (Prestige-gated "Honoured Guests" ship): one RewardPool per rarity tier.
    "173298": ["data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png", "-6904119188857235835", "-6904119188857235835", RARITY_LOCA_MAPPING["Rare"]],
    "173299": ["data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png", "-6904119188857235835", "-6904119188857235835", RARITY_LOCA_MAPPING["Epic"]],
    "173300": ["data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png", "-6904119188857235835", "-6904119188857235835", RARITY_LOCA_MAPPING["Legendary"]],
    "173301": ["data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png", "-6904119188857235835", "-6904119188857235835", RARITY_LOCA_MAPPING["Mythic"]],
    # Repeatable "Racer Specialist" research reward (DLC02 Circus Maximus tech tree)
    "158539": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_dlc02.png", ["-6913855173603915663", "-6915178130906922013"], "-6906646074400544567", "-6915178130906922013"],
    # DLC03
    "174416": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_dlc03_trader_heron.png", "-6903770377998821598"],
    "174417": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_dlc03_trader_heron.png", "-6903770377998821598", "-6914762194635081755"],
    "174418": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_dlc03_trader_heron.png", "-6903770377998821598", "-6915564870584412590"],
    "174419": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_dlc03_trader_heron.png", "-6903770377998821598", "-6916763202365380332"],
    "174420": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_dlc03_trader_heron.png", "-6903770377998821598"],
    # DLC03 - Valeria gets her own separate DLC03-specific reward pool set (Aegyptus)
    "174402": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523", "-6914762194635081755"],
    "174403": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523", "-6915564870584412590"],
    "174404": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523", "-6916763202365380332"],
    "174405": ["data/ui/fhd/base/icon_content/generic/icon_2d_loading_ramp_ship.png", "-6904030652562679494", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523"],
    "174397": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_trader_valeria.png", "-6914091878445862523"],
    # DLC03 - Festivals of the new gods (Thoth / Sobek / Isis)
    "175124": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/dlc03/icon_content/religion/icon_2d_deity_thoth.png", "-6903487047077379146"],
    "175130": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/dlc03/icon_content/religion/icon_2d_deity_sobek.png", "-6905514693269600922"],
    "175143": ["data/ui/fhd/base/icon_content/city_incident/icon_2d_festival.png", "-6908773579491322283", "data/ui/fhd/dlc03/icon_content/religion/icon_2d_deity_isis.png", "-6900617726685123960"],
    # DLC03 - Kandis (new pirate NPC)
    "174410": ["data/ui/fhd/base/icon_content/generic/icon_2d_buy_sell.png", "-6915651869812775825", "data/ui/fhd/base/icon_content/portraits/portrait_dlc03_pirate_kandis.png", "-6901667662608810818"],
    "174411": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_questlog_writting.png", "-6914021190765224130", "data/ui/fhd/base/icon_content/portraits/portrait_dlc03_pirate_kandis.png", "-6901667662608810818", "-6914762194635081755"]
}

REWARD_POOL_CATEGORY_ORDER = {
    "icon_2d_festival":              0,  # Festivals
    "icon_2d_buy_sell":              1,  # Traders
    "icon_2d_questlog_writting":     2,  # Quests
    "icon_2d_loading_ramp_ship":     3,  # Ship / Rivals
    "icon_2d_research_economic":     4,  # Research
    "icon_2d_research_civic":        4,
    "icon_2d_research_military":     4,
    "icon_2d_prestige":              5,  # Visitors
}

CONTRACT_DIFFICULTY_ORDER = ["-6914762194635081755", "-6915564870584412590", "-6916763202365380332"]


# Search comparison form: lower-case with accents stripped, so "e" also finds "é".
def fold(text):
    return "".join(c for c in unicodedata.normalize("NFKD", str(text)) if not unicodedata.combining(c)).casefold()


SOURCE_RESEARCH_ICONS = {
    "data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_military.png",
    "data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_civic.png",
    "data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_economic.png",
    "data/ui/fhd/base/icon_content/tech_tree/icon_2d_research_dlc02.png"
}

# Source section category buttons
SOURCE_BTN_SELECTED_BG = "#24446e"
SOURCE_BTN_HOVER_BG = "#1d3858"
SOURCE_OTHER_ICON = "data/ui/fhd/base/icon_content/generic/icon_2d_generic_reward.png"

# Reward pools that belong to another region than the default Latium (e.g. the same NPC's
# Aegyptus pools), so their source entries can be told apart.
SOURCE_POOL_REGION = {
    "174397": "Egyptian",  # Valeria trades
    "174402": "Egyptian",  # Valeria contracts
    "174403": "Egyptian",
    "174404": "Egyptian",
    "174405": "Egyptian",  # Valeria ship drops
}

# Region -> (icon, name OasisID)
REGION_TAGS = {
    "Roman": ("data/ui/fhd/base/icon_content/generic/icon_2d_region_heartlands.png", "-6909366691960942471"),
    "Celtic": ("data/ui/fhd/base/icon_content/generic/icon_2d_region_wetlands.png", "-6914592963788818653"),
    "Egyptian": ("data/ui/fhd/dlc03/icon_content/generic/icon_2d_region_egypt.png", "-6914133370330207251"),
}
REGION_ORDER = ["Roman", "Celtic", "Egyptian"]

# Region name suffixes on building names
CELTIC_ID = "-6903427160198155951"
AEGYPTUS_ID = "-6914133370330207251"
FLOODPLAIN_ID = "-6915827260841809763"

# Land / riverbank (Floodplain) variant markers in condensed target pool lists
TERRAIN_LAND_ICON = "data/ui/fhd/dlc03/icon_content/generic/icon_2d_harvest.png"
TERRAIN_FLOODPLAIN_ICON = "data/ui/fhd/dlc03/icon_content/generic/icon_2d_flooded.png"

# Source Labels
SOURCE_LABELS = {
    "ItemGainedWhenDefeated": ["data/ui/fhd/base/icon_content/diplomacy/icon_2d_subjugation_consul.png", "-6914401298572542861"],
    "HallofFame": ["data/ui/fhd/base/icon_content/tech_tree/icon_2d_anno_account.png", "-6906945524005841361"],
    "Quest": ["data/ui/fhd/base/icon_content/quest_tracker/icon_2d_quest_tracker.png", "-6905698394117185352"]
}

# Effect tags that intentionally share a BUFF_EFFECT_MAPPING display label with another tag
# (same underlying concept, different upgrade-parent path). The effect filter dropdown only
# keeps one raw key per display name, so selecting that name would otherwise silently miss
# items using the aliased tag -- this lets the filter match treat them as equivalent.
EFFECT_TAG_ALIASES = {
    "DistributorConsumedWaterUpgrade": "AqueductConsumedWaterUpgrade",
    "PassiveTradeProfitModifier": "PassiveTradeReward",
    "PassiveTradeReward": "PassiveTradeProfitModifier"
}

# DLC Icons
DLC_ICONS = {
    "base": ["data/ui/fhd/base/icon_content/generic/icon_3d_game_logo.png", "-6917415429012198504"],
    "dlc01": ["data/ui/fhd/base/icon_content/dlc/icon_3d_dlc_category_volcano.png", "-6917386513941705145"],
    "dlc02": ["data/ui/fhd/base/icon_content/dlc/icon_3d_dlc_category_circus_maximus.png", "-6915867658126559590"],
    "dlc03": ["data/ui/fhd/base/icon_content/dlc/icon_3d_dlc_category_egypt.png", "-6901020047715601345"]
}

# Values/Item/Origin -> DLC_ICONS key. This is the authoritative source for which version an item belongs to (icon paths are packaging artifacts, not reliable e.g. Mythic items all reuse generically-pathed icons regardless of their DLC).
ORIGIN_TO_DLC_KEY = {
    "": "base",
    "DLC01": "dlc01",
    "DLC02": "dlc02",
    "DLC03": "dlc03"
}

# --- Version compare window: (items.csv column, UI label, kind) in the order the item details panel shows them ---
COMPARE_FIELDS = [
    ("Name", "Name", "loca"),
    ("InfoDescription", "Description", "loca"),
    ("Rarity", "Rarity", "rarity"),
    ("Allocation", "Slot", "slot"),
    ("Niche", "Niche", "niche"),
    ("Origin", "Content", "origin"),
    ("Icon", "Icon", "icon"),
    ("MythicEffect Targets", "Heroic Effect Targets", "targets"),
    ("MythicEffect Effects", "Heroic Effect", "effects"),
    ("Targets", "Targets", "targets"),
    ("Buff Effects", "Effects", "effects"),
    ("Boost Condition", "Boost Condition", "condition"),
    ("Boost Hint", "Boost Hint", "loca"),
    ("BoostBuff Effects", "Boost Effects", "effects"),
    ("Price", "Price", "plain"),
    ("ObsidianPrice", "Obsidian Price", "plain"),
    ("NeededPrestige", "Needed Prestige", "plain"),
    ("IsMetaItem", "Meta Item", "flag"),
    ("Source", "Sources", "sources"),
]
# Fields that are lists of entries (diffed entry by entry instead of as a whole)
COMPARE_LIST_KINDS = {"targets", "effects", "sources"}
CMP_ADD_FG, CMP_ADD_BG = "#a6e3a1", "#14301f"
CMP_DEL_FG, CMP_DEL_BG = "#ff9e9e", "#3b1a22"
CMP_CHANGED_FG = "#ffd700"
CMP_STATUS_ORDER = {"new": 0, "removed": 1, "changed": 2, "same": 3}

class ItemBrowserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Anno 117 Item Inspector" + f' v{_version.__VERSION__}')
        icon_file = resource_path("data/ui/anno117_item_inspector.ico")
        try:
            if platform.system() == "Windows":
                self.root.iconbitmap(icon_file)
            else:
                # iconbitmap() only understands .ico on Windows; X11/macOS need a photo image.
                with Image.open(icon_file) as ico:
                    ico.load()
                    self._window_icon = ImageTk.PhotoImage(ico.convert("RGBA"))
                self.root.iconphoto(True, self._window_icon)
        except Exception as e:
            print(f"Window icon not set: {e}")
        self.root.geometry("1440x900")
        self.root.configure(bg=BG_MAIN)

        # Initialize all your dictionaries and lists
        self.available_versions = []
        self.current_game_version = None
        self._export_assets_cache = {}
        self.items_data = []
        self.localization_map = {}
        self.asset_guid_to_loca_id = {}
        self.asset_guid_to_icon = {}
        self.asset_pool_first_item = {}
        self.asset_pool_members = {}
        self.asset_associated_region = {}
        self.asset_farm_terrain = {}
        self.inheritance_lookup = {}
        self.target_display_to_guid = {}
        self.effect_display_to_raw = {}
        self.niche_display_to_raw = {}
        self.rarity_display_to_raw = {}
        self.alloc_display_to_raw = {}
        self.source_display_to_raw = {}
        self._search_after_id = None
        self.icon_cache = {}
        self.name_resolution_cache = {}
        self.photo_image_cache = {}

        self.filter_rarities = set()
        self.filter_allocations = set()
        self.filter_effects_raw = set()
        self.filter_niches_raw = set()
        self.filter_sources_raw = set()
        self.current_dlc_filter = "all"

        FONT_FILES = [
            "data/fonts/PlayfairDisplaySC-Regular.ttf",
            "data/fonts/Marcellus-Regular.ttf"
        ]
        def load_custom_font(font_path):
            """Registers a font file with the Windows system for the current process."""
            if not os.path.exists(font_path):
                print(f"Font not found: {font_path}")
                return False

            try:
                import ctypes
                system = platform.system()
                if system == "Windows":
                    # GDI AddFontResourceExW constant
                    FR_PRIVATE = 0x10
                    res = ctypes.windll.gdi32.AddFontResourceExW(font_path, FR_PRIVATE, 0)
                    return res > 0
                if system == "Darwin":
                    ct = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/CoreText.framework/CoreText")
                    cf = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
                    raw = os.path.abspath(font_path).encode("utf-8")
                    cf.CFURLCreateFromFileSystemRepresentation.restype = ctypes.c_void_p
                    cf.CFURLCreateFromFileSystemRepresentation.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long, ctypes.c_bool]
                    ct.CTFontManagerRegisterFontsForURL.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
                    url = cf.CFURLCreateFromFileSystemRepresentation(None, raw, len(raw), False)
                    return bool(ct.CTFontManagerRegisterFontsForURL(url, 1, None))  # 1 = process scope
                # Linux: add the file to fontconfig's application font set (Tk/Xft reads it from there)
                for lib in ("libfontconfig.so.1", "libfontconfig.so"):
                    try:
                        fc = ctypes.cdll.LoadLibrary(lib)
                        break
                    except OSError:
                        fc = None
                if fc is None:
                    return False
                fc.FcConfigAppFontAddFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
                fc.FcConfigAppFontAddFile.restype = ctypes.c_int
                return bool(fc.FcConfigAppFontAddFile(None, os.path.abspath(font_path).encode("utf-8")))
            except Exception as e:
                # Not fatal: Tk falls back to a default font.
                print(f"Could not register font {font_path}: {e}")
                return False

        for f in FONT_FILES:
            load_custom_font(resource_path(f))

        # --- STARTUP OVERLAY ---
        # Create a frame that covers the whole screen
        self.startup_overlay = tk.Frame(self.root, bg=BG_MAIN)
        self.startup_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.loading_label = tk.Label(
            self.startup_overlay,
            text="Initializing Item Database...\nParsing Game Assets & Localization",
            font=FONT_HEADER, fg=FG_MAIN, bg=BG_MAIN
        )
        self.loading_label.place(relx=0.5, rely=0.5, anchor="center")

        # Set cursor to busy and force the window to draw the overlay
        self.root.config(cursor="watch")
        self.root.update()

        # Delay the heavy loading by 100ms so the UI has time to "breathe" and show the loading screen before the CPU hangs.
        self.root.after(100, self.perform_initial_load)

    def perform_initial_load(self):
        try:
            # 1. Handle Language (will open popup if no config exists)
            self.current_language = self.get_or_set_language()

            # 2. Heavy Data Parsing
            self.loading_label.config(text="Loading Localization...")
            self.root.update()
            self.load_version_manifest()
            self.load_localization(self.current_language)

            self.loading_label.config(text="Loading Asset Index...")
            self.root.update()
            self.load_assets_index()

            self.loading_label.config(text="Processing CSV Data...")
            self.root.update()
            self.load_csv_data()

            # 3. Build the UI
            self.loading_label.config(text="Building Interface...")
            self.root.update()
            self.setup_top_bar()
            self.current_sort_col = "GUID"
            self.current_sort_reverse = False
            self.setup_main_layout()
            self.refresh_table()

        finally:
            # 4. Remove the overlay and restore cursor
            if hasattr(self, 'startup_overlay'):
                self.startup_overlay.destroy()
            self.root.config(cursor="")

        # 5. Check GitHub for a newer release (network I/O runs off the UI thread, result marshalled back via root.after)
        self.check_for_updates()

    # Fetches the latest GitHub release in a background thread and prompts the user if it's newer than this build.
    # Fails silently (no internet, no releases yet, rate limiting, etc.) - this is a courtesy check, not a requirement.
    def check_for_updates(self):
        def worker():
            try:
                url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
                req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "Anno117ItemInspector"})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                latest_tag = str(data.get("tag_name", "")).strip()
                release_url = data.get("html_url") or f"https://github.com/{GITHUB_REPO}/releases/latest"
                if latest_tag:
                    self.root.after(0, lambda: self._handle_update_check_result(latest_tag, release_url))
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def _handle_update_check_result(self, latest_tag, release_url):
        def parse_version(v):
            parts = re.findall(r'\d+', v)
            return tuple(int(p) for p in parts) if parts else (0,)

        current_v = parse_version(_version.__VERSION__)
        latest_v = parse_version(latest_tag)
        pad = max(len(current_v), len(latest_v))
        current_v += (0,) * (pad - len(current_v))
        latest_v += (0,) * (pad - len(latest_v))

        if latest_v > current_v:
            self._show_update_prompt(latest_tag, release_url)

    # Custom centered prompt matching the app's existing dialog style (messagebox doesn't center/theme well)
    def _show_update_prompt(self, latest_tag, release_url):
        prompt = tk.Toplevel(self.root)
        prompt.overrideredirect(True)
        prompt.configure(bg=BG_MAIN, highlightbackground="#ffd700", highlightthickness=2)

        self.root.update_idletasks()
        p_w, p_h = 420, 170
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (p_w // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (p_h // 2)
        prompt.geometry(f"{p_w}x{p_h}+{x}+{y}")
        prompt.attributes("-topmost", True)
        prompt.grab_set()

        tk.Label(prompt, text="Update Available", font=FONT_HEADER, bg=BG_MAIN, fg="#ffd700").pack(pady=(20, 10))
        tk.Label(prompt, text=f"A newer version ({latest_tag}) is available.\nYou are currently running v{_version.__VERSION__}.",
                 font=FONT_BODY, bg=BG_MAIN, fg=FG_MAIN, justify="center").pack()

        btn_frame = tk.Frame(prompt, bg=BG_MAIN)
        btn_frame.pack(pady=20)

        def download():
            webbrowser.open(release_url)
            prompt.destroy()

        tk.Button(btn_frame, text=" Download ", command=download, bg=BG_SECTION, fg=FG_MAIN, width=12).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text=" Later ", command=prompt.destroy, bg=BG_SECTION, fg=FG_MAIN, width=12).pack(side=tk.LEFT, padx=10)

    # User defines default language on first start of the app
    def get_or_set_language(self):
        # 1. Check if config exists
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    lang = config.get("language")
                    if lang:
                        return lang
            except Exception:
                pass

        # 2. Setup the Popup Dimensions
        pop_w, pop_h = 300, 600
        selected_lang = [None]

        # 3. FORCE MAIN WINDOW TO RENDER
        self.root.update()

        lang_window = tk.Toplevel(self.root)
        lang_window.title("Select Language")
        lang_window.configure(bg=BG_MAIN)

        # 4. Centering Math
        root_w = self.root.winfo_width()
        root_h = self.root.winfo_height()
        root_x = self.root.winfo_x()
        root_y = self.root.winfo_y()

        x = root_x + (root_w // 2) - (pop_w // 2)
        y = root_y + (root_h // 2) - (pop_h // 2)

        lang_window.geometry(f"{pop_w}x{pop_h}+{x}+{y}")

        # 5. Layering
        lang_window.transient(self.root)
        lang_window.attributes("-topmost", True)
        lang_window.grab_set()

        tk.Label(lang_window, text="Select Default Language", font=FONT_HEADER, bg=BG_MAIN, fg=FG_MAIN).pack(pady=20)

        def set_lang(lang):
            selected_lang[0] = lang
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump({"language": lang}, f)
            lang_window.grab_release()
            lang_window.destroy()

        for lang in LANGUAGES:
            btn = tk.Button(lang_window, text=lang.replace('_', ' ').title(), command=lambda l=lang: set_lang(l), bg=BG_SECTION, fg=FG_MAIN, font=FONT_BODY, activebackground=FG_MAIN, activeforeground=BG_MAIN)
            btn.pack(fill="x", padx=20, pady=2)

        # Pause until user clicks a button
        self.root.wait_window(lang_window)
        return selected_lang[0] or "english"

    # Custom centered prompt that triggers the existing language swap engine when the user wants to swap the default language
    def change_language_request(self):
        # 1. Create a Custom Centered Prompt (since messagebox doesn't center well)
        prompt = tk.Toplevel(self.root)
        prompt.overrideredirect(True)
        prompt.configure(bg=BG_MAIN, highlightbackground="#ffd700", highlightthickness=2)

        # Centering
        self.root.update_idletasks()
        p_w, p_h = 400, 160
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (p_w // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (p_h // 2)
        prompt.geometry(f"{p_w}x{p_h}+{x}+{y}")
        prompt.grab_set()

        tk.Label(prompt, text="Reset Default Language?", font=FONT_HEADER, bg=BG_MAIN, fg="#ffd700").pack(pady=(20, 10))
        tk.Label(prompt, text="This will clear settings and restart the selection.", font=FONT_BODY, bg=BG_MAIN, fg=FG_MAIN).pack()

        btn_frame = tk.Frame(prompt, bg=BG_MAIN)
        btn_frame.pack(pady=20)

        def proceed():
            prompt.destroy()
            # 2. DELETE CONFIG
            if os.path.exists(CONFIG_FILE):
                os.remove(CONFIG_FILE)

            # 3. Trigger your existing overlay/swap engine
            self.on_language_change()

        tk.Button(btn_frame, text=" Yes, Reset ", command=proceed, bg=BG_SECTION, fg=FG_MAIN, width=12).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text=" Cancel ", command=prompt.destroy, bg=BG_SECTION, fg=FG_MAIN, width=12).pack(side=tk.LEFT, padx=10)

    # Game version data packages (built by build_version_data.py)
    def load_version_manifest(self):
        manifest_path = os.path.join(VERSIONS_DIR, "versions.json")
        try:
            with open(manifest_path, encoding="utf-8") as f:
                manifest = json.load(f)
            self.available_versions = manifest.get("versions", [])
            self.latest_game_version = manifest.get("latest") or (self.available_versions[-1] if self.available_versions else None)
        except Exception as e:
            print(f"Version manifest error: {e}")
            self.available_versions = []
            self.latest_game_version = None
        self.current_game_version = self.latest_game_version

    def version_file(self, *parts):
        return os.path.join(VERSIONS_DIR, str(self.current_game_version), *parts)

    # Load the compact asset lookups (names, icons, inheritance, pools, regions) of the selected game version
    def load_assets_index(self):
        self.asset_guid_to_loca_id = {}
        self.asset_guid_to_icon = {}
        self.inheritance_lookup = {}
        self.asset_associated_region = {}
        self.asset_farm_terrain = {}
        self.asset_pool_first_item = {}
        self.asset_pool_members = {}
        self.name_resolution_cache = {}
        path = self.version_file("assets_index.json")
        if not os.path.exists(path): return
        try:
            with open(path, encoding="utf-8") as f:
                idx = json.load(f)
            self.asset_guid_to_loca_id = idx.get("loca", {})
            self.asset_guid_to_icon = idx.get("icon", {})
            self.inheritance_lookup = idx.get("base", {})
            self.asset_associated_region = idx.get("region", {})
            self.asset_farm_terrain = idx.get("farm", {})
            self.asset_pool_first_item = idx.get("first", {})
            self.asset_pool_members = idx.get("members", {})
        except Exception as e:
            print(f"Error loading asset index: {e}")

    # Parse CSV Item data
    def load_csv_data(self):
        csv_path = self.version_file("items.csv")
        if not os.path.exists(csv_path): return
        self.items_data = []
        self.filter_rarities = set()
        self.filter_allocations = set()
        self.filter_effects_raw = set()
        self.filter_niches_raw = set()
        self.filter_sources_raw = set()
        try:
            target_add_eff_id = ADDITIONAL_EFFECTS_ID[1] if isinstance(ADDITIONAL_EFFECTS_ID, list) else ADDITIONAL_EFFECTS_ID

            with open(csv_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    source_raw = row.get('Source', '').strip()
                    if not source_raw or source_raw.lower() == "none" or source_raw == "":
                        continue

                    self.items_data.append(row)

                    parts = [p.strip() for p in source_raw.split('|') if p.strip()]
                    for part in parts:
                        if ":" in part:
                            self.filter_sources_raw.add(part.split(':', 1)[0].strip())
                        elif "[" in part and "]" in part:
                            guid = part.split('[')[0].strip()
                            pool_oids = REWARD_POOL_MAPPING.get(guid, [])
                            if pool_oids:
                                self.filter_sources_raw.add(f"POOL_{guid}")

                    if row['Rarity']: self.filter_rarities.add(row['Rarity'])
                    if row['Allocation']: self.filter_allocations.add(row['Allocation'])
                    if row['Niche'] and row['Niche'] != "None": self.filter_niches_raw.add(row['Niche'])

                    for col in ['Buff Effects', 'BoostBuff Effects', 'MythicEffect Effects']:
                        val = row.get(col, '')
                        if val and val != "None":
                            found = re.findall(r'(\w+|-?\d{15,20})', val)
                            for m in found:
                                if m in ["Disease", "Plague", "Fire", "Inferno", "Unrest", "Rebellion", "FertilityPercent"]:
                                    continue
                                if not m.replace('-','').isdigit() or m == target_add_eff_id:
                                    self.filter_effects_raw.add(m)
        except Exception as e: print(f"CSV Error: {e}")

    # Parse Language files
    def load_localization(self, language):
        path = self.version_file("loca", f"{language}.json")
        self.localization_map = {}
        if not os.path.exists(path): return
        try:
            with open(path, encoding="utf-8") as f:
                self.localization_map = json.load(f)
        except Exception as e: print(f"Loca Error: {e}")

    # Resolve GUID to OasisID
    def get_resolved_name(self, guid):
        if not guid: return ""
        guid = str(guid).strip()

        # 1. Check Resolution Cache First (Instant Speedup)
        if guid in self.name_resolution_cache:
            return self.name_resolution_cache[guid]

        # 2. Check for Manual/Static GUIDs
        if guid in MANUAL_GUID_MAP:
            loca_id = MANUAL_GUID_MAP[guid]
            res = " ".join([self.localization_map.get(str(i), str(i)) for i in (loca_id if isinstance(loca_id, list) else [loca_id])])
            self.name_resolution_cache[guid] = res
            return res

        # 3. Resolve via Inheritance
        current_guid = guid
        visited = set()
        region_suffix = self.region_suffix(guid)

        while current_guid:
            if current_guid in visited: break
            visited.add(current_guid)

            loca_id = self.asset_guid_to_loca_id.get(current_guid)
            if loca_id:
                name = self.localization_map.get(loca_id, current_guid)
                res = f"{name}{region_suffix}"
                self.name_resolution_cache[guid] = res
                return res

            # Move up the inheritance tree
            current_guid = self.inheritance_lookup.get(current_guid)

        res = f"Unknown ({guid})"
        self.name_resolution_cache[guid] = res
        return res

    # Region an asset belongs to ("Roman" is the default) and whether it is the Floodplain variant.
    def asset_region(self, guid):
        if self.asset_associated_region.get(guid) == "Celtic":
            region = "Celtic"
        elif guid in self.asset_farm_terrain or self.asset_associated_region.get(guid) == "Egyptian":
            region = "Egyptian"
        else:
            region = "Roman"
        return region, self.asset_farm_terrain.get(guid) == "Floodplain"

    # Roman is the implicit default and stays unlabeled; Celtic/Aegyptus buildings get a suffix,
    # driven by the requested asset's own Values/Building/AssociatedRegions tag - not by
    # whether its name happened to be inherited from a base asset (many Celtic wall/gate
    # variants have no OasisId of their own and always resolve via inheritance).
    def region_suffix(self, guid):
        region, floodplain = self.asset_region(guid)
        # Embankment-paired buildings (Values/Building/EmbankmentReplacement) share one OasisId between
        # both terrain variants. Only the exceptional (Floodplain) side gets a prefix - same as Roman
        # never getting a region tag - since the game has no standalone term for the plain/default side.
        if floodplain:
            floodplain_text = self.localization_map.get(FLOODPLAIN_ID, 'Floodplain').strip()
            return f" {floodplain_text}{self.region_suffix_text(region)}"
        return self.region_suffix_text(region)

    def region_suffix_text(self, region):
        if region == "Celtic":
            return f" ({self.localization_map.get(CELTIC_ID, 'Celtic').strip()})"
        if region == "Egyptian":
            return f" ({self.localization_map.get(AEGYPTUS_ID, 'Aegyptus').strip()})"
        return ""

    # Setup for multiple OasisIds for one GUID/mapping entry
    def resolve_oasis_list(self, oid_list):
        if isinstance(oid_list, list):
            return " ".join([self.localization_map.get(o, o).replace("{}", "").strip() for o in oid_list])
        return self.localization_map.get(oid_list, oid_list).replace("{}", "").strip()

    # Parse item icon
    def get_icon_image(self, rel_path, size=(128, 128)):
        # 1. Basic check
        if not rel_path:
            rel_path = ""

        # Define paths
        full_path = resource_path(os.path.join(BASE_ICON_PATH, rel_path.replace('\\', '/')))
        placeholder_rel = resource_path("data/ui/fhd/base/icon_content/items_specialist/unique/icon_3d_specialist_hooded_01.png")
        placeholder_full = os.path.join(BASE_ICON_PATH, placeholder_rel)

        # 2. Try to load the requested icon
        if os.path.exists(full_path) and os.path.isfile(full_path):
            try:
                img = Image.open(full_path).convert("RGBA")
                return img.resize(size, Image.Resampling.LANCZOS)
            except:
                pass # Fall through to placeholder if file is corrupted

        # 3. Fallback: Try to load the placeholder hooded specialist
        if os.path.exists(placeholder_full):
            try:
                img = Image.open(placeholder_full).convert("RGBA")
                return img.resize(size, Image.Resampling.LANCZOS)
            except:
                return None

        # 4. Ultimate Fallback: Return None if nothing exists
        return None

    # Create a unique key for the specific path and size
    def get_icon_photo(self, icon_path, size=(25, 25)):
        # An empty path (e.g. an AssetPool target with no icon of its own) would otherwise
        # resolve to BASE_ICON_PATH itself -- os.path.exists() is true for that directory,
        # so Image.open() would blow up trying to read it as a file.
        if not icon_path:
            return None

        cache_key = (icon_path, size)
        if cache_key in self.photo_image_cache:
            return self.photo_image_cache[cache_key]

        # Standardize path
        full_path = resource_path(os.path.join(BASE_ICON_PATH, icon_path.replace("\\", "/").lstrip("/")))
        if not os.path.exists(full_path) or not os.path.isfile(full_path):
            return None

        try:
            img = Image.open(full_path).convert("RGBA")
            img = img.resize(size, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.photo_image_cache[cache_key] = photo
            return photo
        except Exception as e:
            print(f"Icon Error: {e}")
            return None

    # Map item's game version from mentioning dlcs in icon path
    def get_dlc_key_from_path(self, icon_path, origin=""):
        # Values/Item/Origin is the authoritative source -- always trust it when present.
        if origin.strip() in ORIGIN_TO_DLC_KEY:
            return ORIGIN_TO_DLC_KEY[origin.strip()]

        # Fallback for the rare case Origin is missing/unrecognized: infer from icon path.
        if not icon_path: return "base"
        path_lower = icon_path.lower().replace('\\', '/')
        if "data/ui/fhd/dlc01"  in path_lower: return "dlc01"
        if "data/ui/fhd/dlc02"  in path_lower: return "dlc02"
        if "data/ui/fhd/dlc03"  in path_lower: return "dlc03"

        return "base"

    # Resolve icon path to actual icon and OasisId to actual text
    def resolve_loca_and_icon(self, mapping_val, default_text):
        """
        Handles mapping_val as:
        1. A simple string (GUID)
        2. A list: [icon_path, GUID]
        3. A list of GUIDs: [GUID1, GUID2]
        """
        icon_path = None

        # 1. Handle None
        if not mapping_val:
            return None, self.localization_map.get(default_text, default_text)

        # 2. If it's a list, check if the first element is a file path (contains '/')
        if isinstance(mapping_val, list):
            if len(mapping_val) > 0 and isinstance(mapping_val[0], str) and ('/' in mapping_val[0] or '\\' in mapping_val[0]):
                icon_path = mapping_val[0]
                # The rest are GUIDs
                oids = mapping_val[1:]
            else:
                # It's just a list of GUIDs
                oids = mapping_val
        else:
            # It's a single GUID string
            oids = [mapping_val]

        # 3. Resolve the localized text from the remaining GUIDs
        # Ensure we don't try to hash a list if 'o' is somehow still a list
        loc_parts = []
        for o in oids:
            if isinstance(o, list): # Safety check for nested lists
                part = " ".join([self.localization_map.get(i, i) for i in o])
            else:
                part = self.localization_map.get(o, str(o))
            # Some loca strings are "{}-Text" (e.g. ProvidedNeedUpgrade's "{}-Bedürfnis erfüllt")
            # -- once the placeholder is gone, strip the now-dangling leading "-" too.
            loc_parts.append(part.replace("{}", "").strip().lstrip("-").strip())

        loc_text = " ".join(loc_parts) if loc_parts else default_text

        return icon_path, loc_text

    def insert_text_with_icons(self, text_widget, text, tags):
        if isinstance(tags, str):
            tags = (tags,)

        # The regex captures [IMG...], [SIMG...], and now explicitly handles \t if needed but usually, we just need to make sure the loop handles the 'else' parts correctly.
        parts = re.split(r'(\[(?:IMG|SIMG)[:\s].*?\])', text)

        for part in parts:
            if part.startswith('[') and part.endswith(']'):
                is_small = part.startswith('[SIMG')
                prefix_len = 5 if is_small else 4
                icon_path = part[prefix_len:-1].strip(': ').strip()

                # Determine size
                target_size = (25, 25) if is_small else (35, 35)

                # Use the cached photo getter we implemented
                photo = self.get_icon_photo(icon_path, size=target_size)

                if photo:
                    # Insert the image at the current end
                    # We use "end-1c" to ensure it's placed before the trailing newline if present
                    insert_idx = text_widget.index(tk.END + "-1c")
                    text_widget.image_create(insert_idx, image=photo, padx=2, align="center")

                    # CRITICAL: Apply the tags to the specific index of the image
                    for t in tags:
                        text_widget.tag_add(t, insert_idx)
            else:
                if part:
                    # Insert text (including \t) with the tags
                    # This ensures the tab uses the 'source_line_split' tab settings
                    text_widget.insert(tk.END, part, tags)

    # Pixel width an insert_text_with_icons() rendering of this string would take up --
    # icon tokens use their rendered size + the image_create padx, plain text is measured
    # with the actual font so varying-length localized titles are accounted for exactly.
    def measure_icon_text_width(self, text, font_obj):
        total = 0
        for part in re.split(r'(\[(?:IMG|SIMG)[:\s].*?\])', text):
            if part.startswith('[') and part.endswith(']'):
                total += 25 + 4 if part.startswith('[SIMG') else 35 + 4
            elif part:
                total += font_obj.measure(part)
        return total

    # Resolve Item Source from csv
    def resolve_source(self, raw_source):
        if not raw_source or raw_source == "None": return []

        parts = [p.strip() for p in raw_source.split('|') if p.strip()]

        def source_sort_key(part):
            # Pool entries carry their GUID before the bracket
            if "[" in part and "]" in part:
                match = re.match(r'(\d+)\s*\[', part)
                if match:
                    guid = match.group(1)
                    mapping = REWARD_POOL_MAPPING.get(guid, [])
                    if mapping:
                        icon_path = mapping[0] if mapping[0].endswith('.png') else ""
                        for key, priority in REWARD_POOL_CATEGORY_ORDER.items():
                            if key in icon_path:
                                return priority
            # Keyed sources (Quest:, ItemGainedWhenDefeated:, HallofFame:) go last
            return 99

        parts.sort(key=source_sort_key)

        resolved_lines = []

        for part in parts:
            line_segments = []
            line = ""

            def process_mapping(mapping):
                pending_icon = None
                real_content_count = 0  # excludes the synthetic leading "-" placeholder
                # Festival pools' secondary icon is a small attribute/deity glyph, not a
                # portrait -- keep it at the small size instead of the portrait enlargement.
                is_festival_pool = bool(mapping) and isinstance(mapping[0], str) and "icon_2d_festival" in mapping[0]
                for i, item in enumerate(mapping):
                    # A list item (e.g. combined legend-only OasisIDs) isn't a lookup key for the inline text - it just falls through to the dash-placeholder branch.
                    if isinstance(item, str) and item.endswith('.png'):
                        pending_icon = item
                    else:
                        # Determine sizing: First icon/ID pair is small (SIMG)
                        is_first = (len(line_segments) == 0)
                        tag = "SIMG" if (is_first or is_festival_pool) else "IMG"

                        if is_first and pending_icon:
                            line_segments.append(f"[{tag}:{pending_icon}] -")
                            pending_icon = None
                            continue

                        loc_txt = self.localization_map.get(item, item).replace("{}", "").strip()
                        if pending_icon:
                            # Icon-attached segments are already visually separated by their icon.
                            segment = f"[{tag}:{pending_icon}] {loc_txt}"
                        else:
                            # Plain segments get a separating dash, except the first one right after the synthetic leading "-" (which already reads fine alone).
                            segment = f"- {loc_txt}" if real_content_count >= 1 else loc_txt
                        line_segments.append(segment)
                        real_content_count += 1
                        pending_icon = None

            # CASE 1: Reward Pools & Percentage entries
            if "[" in part and "]" in part:
                match = re.match(r'(\d+)\s*\[(.*?)\]', part)
                if match:
                    guid, percent = match.groups()
                    mapping = REWARD_POOL_MAPPING.get(guid)
                    if mapping:
                        process_mapping(mapping)
                    else:
                        # INSTANT LOOKUP FROM CACHE
                        xml_icon = self.asset_guid_to_icon.get(guid)
                        res_name = self.get_resolved_name(guid)
                        line_segments.append(f"[SIMG:{xml_icon}] {res_name}" if xml_icon else res_name)

                    line = f"{' '.join(line_segments)} [{percent}]"

            # CASE 2: Keyed Sources (e.g., Quest:123)
            elif ":" in part:
                key, val = part.split(':', 1)
                mapping = SOURCE_LABELS.get(key.strip())
                if mapping:
                    process_mapping(mapping)
                    val_text = self.localization_map.get(val.strip(), val.strip()) if val.strip().startswith('-') else self.get_resolved_name(val.strip())
                    line = f"{' '.join(line_segments)} {val_text}".strip()
                else:
                    line = f"{key}: {self.get_resolved_name(val.strip())}"

            # CASE 3: Simple Strings (fixes HallOfFame when no colon is present)
            if not line:
                mapping = SOURCE_LABELS.get(part)
                if mapping:
                    process_mapping(mapping)
                    line = " ".join(line_segments).strip()
                else:
                    # Final Fallback to Cached Icons
                    xml_icon = self.asset_guid_to_icon.get(part)
                    res_name = self.get_resolved_name(part)
                    line = f"[SIMG:{xml_icon}] {res_name}" if xml_icon else res_name

            if line:
                resolved_lines.append(f"{line}")

        return resolved_lines

    # Groups an item's sources by category (a pool's front icon, or the keyed-source label) for
    # the Source section's filter row. Entries leave out the category icon + title -- the
    # selected button and the list's sub-header already show those.
    def resolve_source_groups(self, raw_source):
        if not raw_source or raw_source == "None":
            return []
        groups = {}

        def label_of(text_id):
            if isinstance(text_id, list):
                raw = " ".join(self.localization_map.get(t, t) for t in text_id)
            else:
                raw = self.localization_map.get(text_id, text_id)
            return re.sub(r'<[^>]+>', '', raw).replace("{}", "").strip()

        def group_for(icon, title_id, order):
            if icon not in groups:
                groups[icon] = {"key": icon, "icon": icon, "label": label_of(title_id) if title_id else "",
                                "order": order, "entries": [], "count": 0, "by_text": {}}
            groups[icon]["count"] += 1
            return groups[icon]

        # parts: (label or None, percent text, percent value, sort order, region) -- entries with the
        # same text (a contract NPC's difficulties, the same trader in Latium and Aegyptus) share one line.
        def add_entry(group, text, parts):
            group["entries"].append({"text": text, "parts": parts, "pct": max((p[2] for p in parts), default=0.0)})

        def add_part(group, text, part):
            entry = group["by_text"].get(text)
            if entry is None:
                add_entry(group, text, [part])
                group["by_text"][text] = group["entries"][-1]
            else:
                entry["parts"].append(part)
                entry["pct"] = max(entry["pct"], part[2])

        def pool_entry_text(mapping):
            title_ids = mapping[1] if isinstance(mapping[1], list) else [mapping[1]]
            # Festival secondary icons are small attribute/deity glyphs; the others are portraits.
            icon_tag = "SIMG" if "icon_2d_festival" in mapping[0] else "IMG"
            segments, pending_icon = [], None
            for part in mapping[2:]:
                if isinstance(part, str) and part.endswith('.png'):
                    pending_icon = part
                    continue
                if part in title_ids and not pending_icon:
                    continue
                text = label_of(part)
                if pending_icon:
                    segments.append(f"[{icon_tag}:{pending_icon}] {text}")
                else:
                    segments.append(f"- {text}" if segments else text)
                pending_icon = None
            return " ".join(segments) if segments else label_of(mapping[1])

        label_keys = list(SOURCE_LABELS)
        for part in [p.strip() for p in raw_source.split('|') if p.strip()]:
            pool = re.match(r'(\d+)\s*\[(.*?)\]', part)
            if pool:
                guid, percent = pool.groups()
                try:
                    pct = float(percent.rstrip('%'))
                except ValueError:
                    pct = 0.0
                mapping = REWARD_POOL_MAPPING.get(guid)
                region = SOURCE_POOL_REGION.get(guid, "Roman")
                if mapping:
                    order = next((p for k, p in REWARD_POOL_CATEGORY_ORDER.items() if k in mapping[0]), 50)
                    group = group_for(mapping[0], mapping[1], order)
                    if len(mapping) >= 5:
                        # Contract: index 4 is the difficulty
                        diff_id = mapping[4]
                        diff_order = CONTRACT_DIFFICULTY_ORDER.index(diff_id) if diff_id in CONTRACT_DIFFICULTY_ORDER else 99
                        add_part(group, pool_entry_text(mapping[:4]), (label_of(diff_id), percent, pct, diff_order, region))
                        continue
                    text = pool_entry_text(mapping)
                else:
                    group = group_for(SOURCE_OTHER_ICON, None, 99)
                    xml_icon = self.asset_guid_to_icon.get(guid)
                    name = self.get_resolved_name(guid)
                    text = f"[SIMG:{xml_icon}] {name}" if xml_icon else name
                add_part(group, text, (None, percent, pct, 0, region))
                continue

            key, _, val = part.partition(':')
            key, val = key.strip(), val.strip()
            mapping = SOURCE_LABELS.get(key)
            if mapping:
                group = group_for(mapping[0], mapping[1], 90 + label_keys.index(key))
                if val and val != mapping[1]:
                    if val.startswith('-'):
                        text = label_of(val)
                    else:
                        text = self.get_resolved_name(val)
                        portrait = self.asset_guid_to_icon.get(val) if key == "ItemGainedWhenDefeated" else None
                        if portrait:
                            text = f"[IMG:{portrait}] {text}"
                    add_entry(group, text, [])
            else:
                target = val or key
                xml_icon = self.asset_guid_to_icon.get(target)
                name = self.get_resolved_name(target)
                add_entry(group_for(SOURCE_OTHER_ICON, None, 99), f"[SIMG:{xml_icon}] {name}" if xml_icon else name, [])

        return sorted(groups.values(), key=lambda g: g["order"])

    # Shows a legend tooltip for Source icons.
    def show_source_legend(self, event):
        # 1. CLEANUP & INITIALIZE
        if hasattr(self, "target_tooltip") and self.target_tooltip:
            try: self.target_tooltip.destroy()
            except: pass

        self.target_tooltip = tk.Toplevel(self.root)
        self.target_tooltip.wm_overrideredirect(True)

        # Border logic from your target tooltip
        border_color = "#ffd700"
        self.target_tooltip.configure(bg="#1a2e47", highlightbackground=border_color, highlightthickness=2)

        # 2. PREPARE DATA (Deduplicated logic)
        unique_entries = []
        seen_icons = set()
        for mapping_dict in [REWARD_POOL_MAPPING, SOURCE_LABELS]:
            for key, mapping in mapping_dict.items():
                if not mapping or len(mapping) < 2: continue
                icon_path, text_id = mapping[0], mapping[1]
                if icon_path not in seen_icons:
                    if isinstance(text_id, list):
                        raw_loc = " ".join(self.localization_map.get(t, t) for t in text_id)
                    else:
                        raw_loc = self.localization_map.get(text_id, text_id)
                    clean_loc = re.sub(r'<[^>]+>', '', raw_loc).replace("{}", "").strip()
                    if clean_loc and clean_loc != text_id:
                        unique_entries.append(f"• [SIMG:{resource_path(icon_path)}] {clean_loc}")
                        seen_icons.add(icon_path)

        unique_entries.sort()
        header_text = "SOURCE LEGEND:"
        all_lines = [header_text] + unique_entries
        num_total = len(all_lines)

        # 3. CALCULATE WIDTHS
        def get_char_width(text_list):
            if not text_list: return 0
            # Account for the [SIMG] tag being replaced by spaces for measurement
            return max(len(re.sub(r"\[SIMG:.*?\]", "   ", l)) for l in text_list)

        max_w = get_char_width(all_lines)
        total_width = (max_w * 9) + 60

        # 4. CALCULATE HEIGHT
        line_height = 27
        margin_v = 15
        total_height = (num_total * line_height) + margin_v

        # 5. CREATE UI STRUCTURE
        container = tk.Frame(self.target_tooltip, bg="#1a2e47")
        container.pack(fill="both", expand=True)

        tip_content = tk.Text(container, wrap=tk.NONE, bg="#1a2e47", fg="#ffffff", font=FONT_BODY, padx=10, pady=5, borderwidth=0, highlightthickness=0, cursor="arrow")
        tip_content.pack(side=tk.LEFT, fill="both", expand=True)

        # 6. INSERT CONTENT
        # Applying the same spacing logic
        tip_content.tag_configure("legend_style", spacing1=1, spacing3=1)
        tip_content.tag_configure("header_style", font=(FONT_BODY[0], 10, "bold"), foreground="#ffd700")

        # Insert Header separately to give it the gold color
        self.insert_text_with_icons(tip_content, header_text + "\n", ("header_style", "legend_style"))
        # Insert the rest
        remaining_text = "\n".join(unique_entries)
        self.insert_text_with_icons(tip_content, remaining_text, ("legend_style"))

        tip_content.config(state=tk.DISABLED)

        # 7. POSITIONING
        # Ensure it doesn't fall off the screen
        screen_h = self.root.winfo_screenheight()
        x_pos = event.x_root + 10
        y_pos = event.y_root + 10

        if y_pos + total_height > screen_h - 50:
            y_pos = screen_h - total_height - 50

        self.target_tooltip.geometry(f"{int(total_width)}x{int(total_height)}")
        self.target_tooltip.wm_geometry(f"+{x_pos}+{y_pos}")

        # Bind the leave event to close it
        self.target_tooltip.bind("<Leave>", self.hide_target_tooltip)

    # Top Bar Setup
    def setup_top_bar(self):
        top_frame = tk.Frame(self.root, pady=10, padx=10, bg=BG_MAIN)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        # Three rows: primary filters | source+NPC | search+buttons
        row1 = tk.Frame(top_frame, bg=BG_MAIN)
        row1.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))

        row2 = tk.Frame(top_frame, bg=BG_MAIN)
        row2.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))

        tk.Frame(top_frame, bg="#444444", height=1).pack(side=tk.TOP, fill=tk.X, pady=(0, 5))

        row3 = tk.Frame(top_frame, bg=BG_MAIN)
        row3.pack(side=tk.TOP, fill=tk.X)

        self._install_dropdown_typeahead()

        # --- ROW 1 --- Primary filters; widths scaled up proportionally to fill space freed by moving Source
        tk.Label(row1, text="Language:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.lang_var = tk.StringVar(value=self.current_language)
        ttk.Combobox(row1, textvariable=self.lang_var, values=LANGUAGES, state="readonly", width=23).pack(side=tk.LEFT, padx=(0, 8))
        self.lang_var.trace("w", lambda *args: self.on_language_change())

        tk.Label(row1, text="Slot:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.alloc_var = tk.StringVar(value="All")
        self.alloc_combo = ttk.Combobox(row1, textvariable=self.alloc_var, state="readonly", width=7)
        self.alloc_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.update_slot_dropdown()
        self.alloc_var.trace("w", lambda *args: self.refresh_table())

        tk.Label(row1, text="Rarity:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.rarity_var = tk.StringVar(value="All")
        self.rarity_combo = ttk.Combobox(row1, textvariable=self.rarity_var, state="readonly", width=14)
        self.rarity_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.update_rarity_dropdown()
        self.rarity_var.trace("w", lambda *args: self.refresh_table())

        tk.Label(row1, text="Niche:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.niche_var = tk.StringVar(value="All")
        self.niche_combo = ttk.Combobox(row1, textvariable=self.niche_var, state="readonly", width=14)
        self.niche_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.update_niche_dropdown()
        self.niche_var.trace("w", lambda *args: self.refresh_table())

        tk.Label(row1, text="Target:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.target_var = tk.StringVar(value="All")
        self.target_combo = ttk.Combobox(row1, textvariable=self.target_var, state="readonly", width=41)
        self.target_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.update_target_list()
        self.target_var.trace("w", lambda *args: self.refresh_table())

        tk.Label(row1, text="Effect:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.effect_var = tk.StringVar(value="All")
        self.effect_combo = ttk.Combobox(row1, textvariable=self.effect_var, state="readonly", width=51)
        self.effect_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.update_effect_dropdown()
        self.effect_var.trace("w", lambda *args: self.refresh_table())

        # --- ROW 2 --- Source category + NPC/Type sub-filter
        tk.Label(row2, text="Source:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.source_var = tk.StringVar(value="All")
        self.source_combo = ttk.Combobox(row2, textvariable=self.source_var, state="readonly", width=40)
        self.source_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.update_source_dropdown()
        self.source_var.trace("w", lambda *args: self.on_source_change())

        tk.Label(row2, text="NPC / Type:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.source_npc_var = tk.StringVar(value="All")
        self.source_npc_combo = ttk.Combobox(row2, textvariable=self.source_npc_var, state="disabled", width=40)
        self.source_npc_combo['values'] = ["All"]
        self.source_npc_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.source_npc_var.trace("w", lambda *args: self.on_source_npc_change())

        # --- ROW 3 --- Search and action buttons
        tk.Label(row3, text="Search:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 2))
        self.search_var = tk.StringVar()

        self.search_entry = tk.Entry(row3, textvariable=self.search_var, width=50)
        self.search_entry.pack(side=tk.LEFT)
        self.search_entry.bind("<Return>", lambda e: self.refresh_table())

        # Dynamic search: fires after 300ms idle, only when ≥3 chars or empty
        self._search_after_id = None
        def on_search_change(*args):
            if self._search_after_id:
                self.root.after_cancel(self._search_after_id)
            query = self.search_var.get()
            if len(query) >= 3 or len(query) == 0:
                self._search_after_id = self.root.after(300, self.refresh_table)

        self.search_var.trace("w", on_search_change)

        search_btn = tk.Button(row3, text="🔍", command=self.refresh_table, bg=BG_SECTION, fg=FG_MAIN, cursor="hand2")
        search_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = tk.Button(row3, text="Clear All", command=self.clear_filters, bg=BG_SECTION, fg=FG_MAIN, cursor="hand2")
        clear_btn.pack(side=tk.LEFT, padx=5)

        lang_btn = tk.Button(row3, text="Default Language", command=self.change_language_request, bg=BG_SECTION, fg="#ffd700", cursor="hand2")
        lang_btn.pack(side=tk.LEFT, padx=5)

        tk.Label(row3, text="Game Version:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(10, 2))
        self.version_var = tk.StringVar()
        self.version_combo = ttk.Combobox(row3, textvariable=self.version_var, state="readonly", width=12)
        self.version_combo.pack(side=tk.LEFT, padx=(0, 5))
        self.update_version_dropdown()
        self.version_var.trace("w", lambda *args: self.on_game_version_change())

        compare_btn = tk.Button(row3, text="Compare Versions", command=self.open_compare_window, bg=BG_SECTION, fg=FG_MAIN, cursor="hand2")
        compare_btn.pack(side=tk.LEFT, padx=5)
        if len(self.available_versions) < 2:
            compare_btn.config(state=tk.DISABLED, cursor="")

        self.setup_dlc_filter_button(row3)

        def open_kofi():
            webbrowser.open("https://ko-fi.com/W7W8L558T")

        kofi_btn = tk.Button(
            row3,
            text="☕ Support me on Ko-fi!",
            command=open_kofi,
            bg="#5F032E",
            fg="white",
            font=("Marcellus", 10),
            relief="flat",
            padx=15,
            bd=0,
            highlightthickness=0,
            cursor="hand2"
        )
        kofi_btn.pack(side=tk.RIGHT, padx=(10, 7), ipady=0)

    # All the dropdown filters
    def update_niche_dropdown(self):
        display_names = []
        self.niche_display_to_raw = {}
        for raw in self.filter_niches_raw:
            loca_val = NICHE_LOCA_MAPPING.get(raw)
            _, name = self.resolve_loca_and_icon(loca_val, raw)
            display_names.append(name)
            self.niche_display_to_raw[name] = raw
        self.niche_combo['values'] = ["All"] + sorted(display_names)

    def update_effect_dropdown(self):
        display_names = []
        self.effect_display_to_raw = {}

        # Extract the target ID: "-6916464905928465879"
        target_add_eff_id = str(ADDITIONAL_EFFECTS_ID[1]).strip() if isinstance(ADDITIONAL_EFFECTS_ID, list) else str(ADDITIONAL_EFFECTS_ID).strip()

        for raw in self.filter_effects_raw:
            raw_str = str(raw).strip()
            if not raw_str: continue

            # 1. SPECIAL CASE: ChangeNeedAttributesOf
            if "ChangeNeedAttributesOf" in raw_str:
                base_key = "ChangeNeedAttributesOf"
                mapping_entry = BUFF_EFFECT_MAPPING.get(base_key)
                if mapping_entry:
                    oid_to_use = str(mapping_entry[1]).strip() if isinstance(mapping_entry, list) else str(mapping_entry).strip()
                    _, name = self.resolve_loca_and_icon(oid_to_use, base_key)
                    clean_name = re.sub(r'\s+', ' ', name.replace("{}", "").replace(":", "")).strip().rstrip("!").strip()
                    if clean_name not in display_names:
                        display_names.append(clean_name)
                        self.effect_display_to_raw[clean_name] = base_key
                continue # Move to next raw effect

            # Case 2: Additional Effects (OasisID)
            if raw_str == target_add_eff_id:
                _, name = self.resolve_loca_and_icon(ADDITIONAL_EFFECTS_ID, "Additional Effects")
                clean_name = re.sub(r'\s+', ' ', name.replace("{}", "").replace(":", "")).strip().rstrip("!").strip()
                if clean_name not in display_names:
                    display_names.append(clean_name)
                    self.effect_display_to_raw[clean_name] = target_add_eff_id
                continue

            # 3. Standard Effects
            oid = BUFF_EFFECT_MAPPING.get(raw_str)
            if oid:
                _, name = self.resolve_loca_and_icon(oid, raw_str)
            else:
                name = self.localization_map.get(raw_str, raw_str)

            clean_name = re.sub(r'\s+', ' ', name.replace("{}", "").replace(":", "")).strip().rstrip("!").strip()
            if clean_name not in display_names:
                display_names.append(clean_name)
                self.effect_display_to_raw[clean_name] = raw_str

        self.effect_combo['values'] = ["All"] + sorted(display_names)

    def update_target_list(self):
        unique_names = set()
        self.target_display_to_guid = {}
        EX_POOLS = ["38995", "26600", "140478", "29318"]
        for item in self.items_data:
            for raw_t in (item['Targets'], item.get('MythicEffect Targets', '')):
                if not raw_t or raw_t == "None": continue
                active_ex = [p for p in EX_POOLS if f"{p}:" in raw_t or raw_t == p]
                raw_f = raw_t.replace('|', ';').replace(':', ';')
                guids = [g.strip() for g in raw_f.split(';') if g.strip()]
                for g in guids:
                    if any(g != p for p in active_ex) and g not in EX_POOLS: continue
                    if self.get_resolved_name(g).startswith("Unknown"): continue
                    name = self.target_display_name(g)
                    unique_names.add(name)
                    self.target_display_to_guid[name] = g
        self.target_combo['values'] = ["All"] + sorted(list(unique_names))

    def update_rarity_dropdown(self):
        self.rarity_display_to_raw = {}
        for raw in self.filter_rarities:
            loca_id = RARITY_LOCA_MAPPING.get(raw)
            _, name = self.resolve_loca_and_icon(loca_id, raw) if loca_id else (None, raw)
            self.rarity_display_to_raw[name] = raw
        def _rarity_sort_key(display_name):
            raw = self.rarity_display_to_raw[display_name]
            try:
                return (0, RARITY_ORDER.index(raw))
            except ValueError:
                return (1, display_name)
        sorted_names = sorted(self.rarity_display_to_raw.keys(), key=_rarity_sort_key)
        self.rarity_combo['values'] = ["All"] + sorted_names

    def update_slot_dropdown(self):
        display_names = []
        self.alloc_display_to_raw = {}
        for raw in self.filter_allocations:
            loca_id = SLOT_LOCA_MAPPING.get(raw)
            _, name = self.resolve_loca_and_icon(loca_id, raw) if loca_id else raw
            display_names.append(name)
            self.alloc_display_to_raw[name] = raw
        self.alloc_combo['values'] = ["All"] + sorted(display_names)

    def update_source_dropdown(self):
        display_names = []
        self.source_display_to_raw = {}
        # {category_display_name: {sub_display_name: [raw_ids]}}
        self.source_npc_options = {}
        clean_pattern = re.compile(r'<[^>]*>|\[S?IMG:[^\]]*\]')

        def _clean(s):
            s = clean_pattern.sub('', str(s))
            return s.replace(" • ", "").replace(" - ", " ").strip(" -").strip()

        for raw in self.filter_sources_raw:
            raw_str = str(raw).strip()
            name = ""
            sub_name = None

            if raw_str.startswith("POOL_"):
                guid = raw_str.replace("POOL_", "")
                mapping = REWARD_POOL_MAPPING.get(guid)
                if mapping and len(mapping) > 1:
                    if isinstance(mapping[1], list):
                        name = self.resolve_oasis_list(mapping[1])
                    else:
                        name = self.localization_map.get(str(mapping[1]), guid)
                    # Resolve NPC/type sub-name from the mapping structure:
                    # len==3, mapping[1]!=mapping[2]  → Festival type (3rd element is the type)
                    # len==4                          → Trade/Shipping (NPC name at index 3)
                    # len==5                          → Quest (NPC at index 3, difficulty at index 4)
                    # Guard: skip if index 3 just repeats a value already shown in the category
                    # name itself (e.g. the Hippodrome research pool's legend list at index 1
                    # contains the same "Research" id again at index 3) - that isn't a real sub-type.
                    label_ids = mapping[1] if isinstance(mapping[1], list) else [mapping[1]]
                    if len(mapping) == 3 and mapping[1] != mapping[2]:
                        sub_name = self.localization_map.get(str(mapping[2]), "")
                    elif len(mapping) >= 4 and mapping[3] not in label_ids:
                        npc = self.localization_map.get(str(mapping[3]), "")
                        if len(mapping) >= 5:
                            difficulty = self.localization_map.get(str(mapping[4]), "")
                            sub_name = f"{npc} – {difficulty}" if npc and difficulty else npc
                        else:
                            sub_name = npc
            else:
                mapping = SOURCE_LABELS.get(raw_str)
                if mapping and isinstance(mapping, list) and len(mapping) > 1:
                    name = self.localization_map.get(str(mapping[1]), raw_str)
                else:
                    _, name = self.resolve_loca_and_icon(raw_str, raw_str)

            name = _clean(name)
            if sub_name:
                sub_name = _clean(sub_name)

            if name:
                if name not in display_names:
                    display_names.append(name)

                if name not in self.source_display_to_raw:
                    self.source_display_to_raw[name] = []
                if raw not in self.source_display_to_raw[name]:
                    self.source_display_to_raw[name].append(raw)

                if sub_name:
                    if name not in self.source_npc_options:
                        self.source_npc_options[name] = {}
                    if sub_name not in self.source_npc_options[name]:
                        self.source_npc_options[name][sub_name] = []
                    if raw not in self.source_npc_options[name][sub_name]:
                        self.source_npc_options[name][sub_name].append(raw)

        self.source_combo['values'] = ["All"] + sorted(display_names)

    def update_source_npc_dropdown(self):
        category = self.source_var.get()
        sub_options = self.source_npc_options.get(category, {}) if category != "All" else {}
        if sub_options:
            self.source_npc_combo['values'] = ["All"] + sorted(sub_options.keys())
            self.source_npc_combo.config(state="readonly")
        else:
            self.source_npc_combo['values'] = ["All"]
            self.source_npc_combo.config(state="disabled")
        self.source_npc_display_to_raw = sub_options

    def on_source_change(self):
        # Reset NPC sub-filter without triggering an extra table refresh
        self._suppress_npc_refresh = True
        self.source_npc_var.set("All")
        self._suppress_npc_refresh = False
        self.update_source_npc_dropdown()
        self.refresh_table()

    def on_source_npc_change(self):
        if not getattr(self, '_suppress_npc_refresh', False):
            self.refresh_table()

    # Sort treeview content when a column header is clicked.
    def sort_column(self, col, reverse):
        # Update state
        self.current_sort_col = col
        self.current_sort_reverse = reverse

        # Get all items currently in the tree
        l = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]

        # Attempt to sort numerically if it looks like a number (GUID), otherwise string
        try:
            l.sort(key=lambda t: int(t[0]), reverse=reverse)
        except ValueError:
            l.sort(key=lambda t: t[0].lower(), reverse=reverse)

        # Rearrange items in sorted order
        for index, (val, k) in enumerate(l):
            self.tree.move(k, '', index)

        # Update headings to show which one is active
        # Reset other headings first
        self.tree.heading("Name", text="Item Name")
        self.tree.heading("GUID", text="GUID")

        # Add arrow to active heading
        arrow = " 🔽" if reverse else " 🔼"
        new_text = ("Item Name" if col == "Name" else "GUID") + arrow
        self.tree.heading(col, text=new_text, command=lambda: self.sort_column(col, not reverse))

    # Filter treeview content by game version
    def setup_dlc_filter_button(self, parent):
        self.dlc_menu = tk.Menu(self.root, tearoff=0, font=FONT_SMALL)

        # We need a cache for menu icons so they don't get garbage collected
        self.menu_icons = {}

        # 1. Add "All Game Versions" (Optional: add a generic icon or keep text only)
        self.dlc_menu.add_command(
            label=" All Content",
            command=lambda: self.set_dlc_filter("all")
        )
        self.dlc_menu.add_separator()

        # 2. Add DLCs with icons
        for key, data in DLC_ICONS.items():
            icon_path = data[0]
            loca_id = data[1]
            display_name = self.localization_map.get(loca_id, key)

            # Load the icon (small size for menu)
            pil_img = self.get_icon_image(icon_path, size=(20, 20))
            if pil_img:
                tk_img = ImageTk.PhotoImage(pil_img)
                self.menu_icons[key] = tk_img # Store reference

                self.dlc_menu.add_command(
                    label=f" {display_name}",
                    image=tk_img,
                    compound=tk.LEFT, # Places image to the left of text
                    command=lambda k=key: self.set_dlc_filter(k)
                )
            else:
                # Fallback if icon fails to load
                self.dlc_menu.add_command(
                    label=f" {display_name}",
                    command=lambda k=key: self.set_dlc_filter(k)
                )

        # The Button that triggers the menu
        self.dlc_btn = tk.Button(parent, text="DLC: All ▽", command=self.show_dlc_menu, bg=BG_SECTION, fg=FG_DIM, relief=tk.FLAT, padx=10, cursor="hand2")
        self.dlc_btn.pack(side=tk.LEFT, padx=5)

    def setup_dlc_filter(self, parent_frame):
        # Create the Popup Menu
        self.dlc_menu = tk.Menu(self.root, tearoff=0, font=FONT_SMALL, bg=BG_MAIN, fg=FG_DIM)

        # Add "Show All" option
        self.dlc_menu.add_command(label="Show All Versions", command=lambda: self.set_dlc_filter("all"))
        self.dlc_menu.add_separator()

        # Dynamically add DLCs from your mapping
        for key, data in DLC_ICONS.items():
            loca_id = data[1]
            # Resolve the name using your existing localization map
            display_name = self.localization_map.get(loca_id, key)

            # Use a closure to capture the key correctly in the loop
            self.dlc_menu.add_command(
                label=display_name,
                command=lambda k=key: self.set_dlc_filter(k)
            )

        # Create the Button
        self.dlc_btn = tk.Button(
            parent_frame, text="Game Version ▽",
            command=self.show_dlc_menu,
            bg=BG_MAIN, fg=FG_DIM, relief=tk.FLAT
        )
        self.dlc_btn.pack(side=tk.LEFT, padx=5)

    def show_dlc_menu(self):
        x = self.dlc_btn.winfo_rootx()
        y = self.dlc_btn.winfo_rooty() + self.dlc_btn.winfo_height()
        self.dlc_menu.post(x, y)

    def set_dlc_filter(self, key):
        self.current_dlc_filter = key

        self.refresh_table()

    def get_dlc_counts(self, current_filtered_items):
        # Initialize counts for all keys in your mapping + "all"
        counts = {k: 0 for k in DLC_ICONS.keys()}
        counts["all"] = len(current_filtered_items)

        for item in current_filtered_items:
            dlc_key = ORIGIN_TO_DLC_KEY.get(str(item.get('Origin', '')).strip(), "base")
            counts[dlc_key] = counts.get(dlc_key, 0) + 1

        return counts

    def update_dlc_menu_labels(self, counts):
        try:
            # Update "All Game Versions"
            self.dlc_menu.entryconfigure(0, label=f"All Content ({counts['all']})")

            idx = 2
            for key in DLC_ICONS.keys():
                loca_id = DLC_ICONS[key][1]
                display_name = self.localization_map.get(loca_id, key)
                val = counts.get(key, 0)

                # Update text with count
                self.dlc_menu.entryconfigure(idx, label=f" {display_name} ({val})")

                # Disable the menu item if count is 0
                if val == 0:
                    self.dlc_menu.entryconfigure(idx, state="disabled")
                else:
                    self.dlc_menu.entryconfigure(idx, state="normal")

                idx += 1
        except Exception as e:
            pass # Keep UI stable if index drifts

    # Reset dropdowns to "All"
    def clear_filters(self):
        # Each var.set() below fires its own trace-bound refresh_table() call - suppress those
        # and do a single refresh at the end instead, same fix as the language-swap flicker.
        self._suppress_refresh = True
        self.rarity_var.set("All")
        self.alloc_var.set("All")
        self.target_var.set("All")
        self.niche_var.set("All")
        self.effect_var.set("All")
        # source_var trace calls on_source_change which resets source_npc_var automatically
        self.source_var.set("All")

        # Clear search bar
        self.search_var.set("")
        # on_search_change just scheduled its own delayed refresh - cancel it, we refresh once below
        if getattr(self, '_search_after_id', None):
            self.root.after_cancel(self._search_after_id)
            self._search_after_id = None

        # Reset Version/DLC Filter
        self.current_dlc_filter = "all"

        self._suppress_refresh = False
        # Refresh the table once with the reset values
        self.refresh_table()

    #Draws the offset gradient background with 128x128 icon considerations, and the new text fields.
    def draw_header_gradient(self, hex_color, rarity_raw, name, desc):
        self.header_canvas.delete("all")
        self.header_canvas.update_idletasks()
        width = self.header_canvas.winfo_width()
        height = 160
        if width <= 1: width = 800

        offset = 150 # Start gradient right after the 128x128 icon padding

        try:
            r1, g1, b1 = self.root.winfo_rgb(hex_color)
            r2, g2, b2 = self.root.winfo_rgb(BG_MAIN)

            # Solid dark blue under the icon
            self.header_canvas.create_rectangle(0, 0, offset, height, fill=BG_MAIN, outline="")

            # Blend from rarity color to dark blue
            if width > offset:
                r_ratio = (r2 - r1) / (width - offset)
                g_ratio = (g2 - g1) / (width - offset)
                b_ratio = (b2 - b1) / (width - offset)

                for i in range(offset, width):
                    nr = int(r1 + (r_ratio * (i - offset)))
                    ng = int(g1 + (g_ratio * (i - offset)))
                    nb = int(b1 + (b_ratio * (i - offset)))
                    color = f"#{nr//256:02x}{ng//256:02x}{nb//256:02x}"
                    self.header_canvas.create_line(i, 0, i, height, fill=color)
        except Exception:
            self.header_canvas.create_rectangle(0, 0, width, height, fill=hex_color)

        # Header Details: Rarity, Name, Description
        self.header_canvas.create_text(160, 20, anchor="nw", text=name, font=FONT_TITLE, fill=FG_MAIN, width=width-180)
        self.header_canvas.create_text(160, 75, anchor="nw", text=desc, font=FONT_DESC, fill=FG_MAIN, width=width-200)
        self.header_canvas.create_text(160, 130, anchor="nw", text=rarity_raw.upper(), font=FONT_UI_BOLD, fill=FG_MAIN)

    # Setup main layout
    def _disable_separator_drag(self, event):
        """Prevents users from dragging Treeview column separators."""
        if self.tree.identify_region(event.x, event.y) == "separator":
            return "break"

    def _disable_sash_drag(self, event):
        # Identify what part of the PanedWindow was clicked
        # "sash" refers to the divider between panes
        if "sash" in self.main_paned.identify(event.x, event.y):
            return "break"

    def setup_main_layout(self):
        self.main_paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg=BG_MAIN, sashwidth=0, sashpad=0, borderwidth=0, handlepad=0, handlesize=0)
        self.main_paned.pack(fill=tk.BOTH, expand=True)
        self.main_paned.bind("<Button-1>", self._disable_sash_drag)
        self.main_paned.bind("<B1-Motion>", self._disable_sash_drag)

        # LEFT SIDE: Treeview and Filters
        left_side = tk.Frame(self.main_paned, bg=BG_MAIN)
        # Reducing default width slightly to ensure right side has space on smaller screens
        self.main_paned.add(left_side, width=600, minsize=600, stretch="always")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=BG_MAIN, foreground=FG_MAIN, fieldbackground=BG_MAIN, font=FONT_SMALL, rowheight=40, borderwidth=0)
        style.configure("Treeview.Heading", background=BG_SECTION, foreground=FG_MAIN, font=FONT_UI_BOLD, borderwidth=1)
        style.map("Treeview", background=[('selected', BG_SECTION)])

        scroll = tk.Scrollbar(left_side, bg=BG_MAIN, activebackground=BG_SECTION, troughcolor=BG_MAIN)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(left_side, columns=("Name", "GUID"), yscrollcommand=scroll.set, style="Treeview")
        self.tree.heading("#0", text="")
        self.tree.column("#0", width=55, anchor='center', stretch=tk.NO)

        # Define headings with initial icons
        guid_text = "GUID" + (" 🔽" if self.current_sort_reverse else " 🔼")
        name_text = "Item Name" # No arrow yet
        self.tree.heading("Name", text=name_text, command=lambda: self.sort_column("Name", False), anchor='w')
        self.tree.column("Name", width=365, anchor='w', stretch=tk.YES)
        self.tree.heading("GUID", text=guid_text, command=lambda: self.sort_column("GUID", False))
        self.tree.column("GUID", width=90, anchor='center', stretch=tk.NO)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.config(command=self.tree.yview)
        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)

        # --- DISABLE COLUMN RESIZING ---
        self.tree.bind('<Button-1>', self._disable_separator_drag, add='+')
        self.tree.bind('<Motion>', self._disable_separator_drag, add='+')

        # Create a context menu for the Treeview
        self.tree_menu = tk.Menu(self.tree, tearoff=0, bg=BG_SECTION, fg=FG_MAIN)
        self.tree_menu.add_command(label="Copy Name", command=self.copy_tree_name)
        self.tree_menu.add_command(label="Copy GUID", command=self.copy_tree_guid)
        self.tree_menu.add_separator()
        self.tree_menu.add_command(label="Export to XML", command=self.export_selected_item_xml)
        self.tree_menu.add_command(label="Compare Versions...", command=self.open_compare_window)

        # Bind right-click
        self.tree.bind("<Button-3>", lambda e: self.tree_menu.post(e.x_root, e.y_root))

        # RIGHT SIDE: Detail Panel
        self.detail_container = tk.Frame(self.main_paned, bg=BG_MAIN)
        self.main_paned.add(self.detail_container, width=850 , stretch="never")

        # Header Canvas stays at top
        self.header_canvas = tk.Canvas(self.detail_container, bg=BG_MAIN, height=160, highlightthickness=0)
        self.header_canvas.pack(fill=tk.X, padx=0, pady=0)

        # PACK SCROLLBAR BEFORE TEXT
        v_scroll = tk.Scrollbar(self.detail_container, orient=tk.VERTICAL, bg=BG_MAIN, activebackground=BG_SECTION, troughcolor=BG_MAIN, bd=0, highlightthickness=0)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.details_text = tk.Text(
            self.detail_container, bg=BG_MAIN, fg=FG_MAIN,
            font=FONT_BODY, wrap=tk.NONE, padx=15, pady=10, borderwidth=0,
            insertbackground=FG_MAIN,
            yscrollcommand=v_scroll.set,
            insertofftime=0,
            state=tk.DISABLED
        )
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        v_scroll.config(command=self.details_text.yview)

        # Tags Configuration
        # Using 780 as the right-anchor to match your target width
        self.details_text.tag_configure("effect_line", font=FONT_BODY, foreground="#e0eaff", tabs=("780", "right"))
        self.details_text.tag_configure("effect_line_indented", font=FONT_BODY, foreground="#e0eaff", tabs=("40", "left", "780", "right"))

        # Source tag updated for the split column logic
        self.details_text.tag_configure("source_line_split", font=FONT_BODY, foreground="#ffffff", tabs=("435", "left"))
        self.details_text.tag_configure("source_header", font=FONT_HEADER, foreground="#ffffff")

        self.details_text.tag_configure("single_targets", font=FONT_UI_BOLD)
        self.details_text.tag_configure("section_bg", background=BG_SECTION)
        self.details_text.tag_configure("half_space", font=FONT_HALF_SPACE)
        self.details_text.tag_configure("multiple_targets", font=FONT_UI_BOLD, foreground="#6ab1ff", underline=True)
        # The widget itself uses wrap=NONE (needed for the tab-aligned effect columns), but long resolved text (e.g. an expanded AssetPool member list) needs to wrap instead of running off the right edge - this tag opts specific runs back into word wrap.
        self.details_text.tag_configure("wrap_word", wrap=tk.WORD)

    # Right click copy GUID/Name in the right panel
    def copy_tree_name(self):
        selected = self.tree.selection()
        if selected:
            name = self.tree.item(selected[0])['values'][0]
            self.root.clipboard_clear()
            self.root.clipboard_append(name)

    def copy_tree_guid(self):
        selected = self.tree.selection()
        if selected:
            guid = self.tree.item(selected[0])['values'][1]
            self.root.clipboard_clear()
            self.root.clipboard_append(guid)

    def load_export_assets(self):
        version = self.current_game_version
        if version not in self._export_assets_cache:
            try:
                with open(self.version_file("export_assets.json"), encoding="utf-8") as f:
                    self._export_assets_cache[version] = json.load(f)
            except Exception as e:
                print(f"Export data error: {e}")
                self._export_assets_cache[version] = None
        return self._export_assets_cache[version]

    def export_selected_item_xml(self):
        selected = self.tree.selection()
        if not selected:
            return

        guid = selected[0]
        export_data = self.load_export_assets()
        if not export_data or guid not in export_data["assets"]:
            return

        # The main item asset plus all referenced buff assets (pre-extracted per version by build_version_data.py)
        export_list = [ET.fromstring(export_data["assets"][guid])]
        for related_guid in export_data["related"].get(guid, []):
            if related_guid in export_data["assets"]:
                export_list.append(ET.fromstring(export_data["assets"][related_guid]))

        root_export = ET.Element("Assets")
        for asset in export_list:
            root_export.append(asset)

        tree_to_save = ET.ElementTree(root_export)
        if hasattr(ET, 'indent'):
            ET.indent(tree_to_save, space="  ", level=0)

        xml_str = "<?xml version='1.0' encoding='utf-8'?>\n" + ET.tostring(root_export, encoding="unicode")
        self.root.clipboard_clear()
        self.root.clipboard_append(xml_str)

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xml",
            filetypes=[("XML files", "*.xml")],
            initialfile=f"Export_Item_{guid}.xml",
            title="Export Item Data"
        )
        if file_path:
            tree_to_save.write(file_path, encoding="utf-8", xml_declaration=True)

    # Game version dropdown (data packages built by build_version_data.py)
    def version_display(self, version):
        return f"{version} (latest)" if version == getattr(self, 'latest_game_version', None) else str(version)

    def update_version_dropdown(self):
        self.version_display_to_id = {self.version_display(v): v for v in reversed(self.available_versions)}
        self.version_combo['values'] = list(self.version_display_to_id.keys())
        self.version_var.set(self.version_display(self.current_game_version))

    def on_game_version_change(self):
        selected = self.version_display_to_id.get(self.version_var.get())
        if not selected or selected == self.current_game_version:
            return
        if getattr(self, '_language_swap_in_progress', False):
            return
        self._language_swap_in_progress = True
        self.current_game_version = selected

        self.root.config(cursor="watch")
        self.overlay = tk.Frame(self.root, bg=BG_MAIN)
        self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        tk.Label(self.overlay, text=f"Loading Game Version {selected}...\nPlease wait!", font=FONT_HEADER, fg=FG_MAIN, bg=BG_MAIN).place(relx=0.5, rely=0.5, anchor="center")
        self.root.update()
        self.root.after(100, lambda: self._execute_language_swap(reload_version=True))

    def clear_details_panel(self):
        self.header_canvas.delete("all")
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete("1.0", tk.END)
        self.details_text.config(state=tk.DISABLED)

    # LOGIC for Language change
    def on_language_change(self, event=None):
        # Prevent overlapping calls
        if getattr(self, '_language_swap_in_progress', False):
            return
        self._language_swap_in_progress = True

        # 1.1 Determine if we are doing a Hard Reset BEFORE we start changing things
        is_hard_reset = not os.path.exists(CONFIG_FILE)
        if is_hard_reset:
            new_lang = self.get_or_set_language()
            # If the user closed the window without picking, get_or_set_language
            self.current_language = new_lang.lower()
            if hasattr(self, 'lang_var'):
                # We update the internal variable without triggering logic
                self.lang_var.set(new_lang.title())

        # 2. CREATE LOADING OVERLAY
        # This frame covers everything, including the area where the dropdown was
        self.root.config(cursor="watch")
        self.overlay = tk.Frame(self.root, bg=BG_MAIN)
        self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        msg = "Setting Language..." if is_hard_reset else "Changing Language..."
        tk.Label(self.overlay, text=f"{msg}\nPlease wait!", font=FONT_HEADER, fg=FG_MAIN, bg=BG_MAIN).place(relx=0.5, rely=0.5, anchor="center")

        # 3. Schedule the heavy work for 100ms from now
        # This gives the OS/Tkinter time to hide the dropdown and draw the overlay
        self.root.update()
        self.root.after(100, self._execute_language_swap)

    def _execute_language_swap(self, reload_version=False):
        """Internal method to handle the heavy processing (also used for game version switches, which additionally reload the version's item data)"""
        # Restoring 6+ filter dropdowns below each fire a var.set() trace that would otherwise call refresh_table() (and re-select, re-flashing the header) on its own; suppress those and do exactly one refresh once everything is restored.
        self._suppress_refresh = True
        try:
            # 1. Capture current filter state before reloading
            current_rarity_raw = self.rarity_display_to_raw.get(self.rarity_var.get())
            current_alloc_raw = self.alloc_display_to_raw.get(self.alloc_var.get())
            current_target_guid = self.target_display_to_guid.get(self.target_var.get())
            current_niche_raw = self.niche_display_to_raw.get(self.niche_var.get())
            current_eff_raw = self.effect_display_to_raw.get(self.effect_var.get())
            current_source_raw = self.source_display_to_raw.get(self.source_var.get())
            # Save NPC sub-filter as its raw pool IDs so it survives localization changes
            current_npc_pool_ids = getattr(self, 'source_npc_display_to_raw', {}).get(self.source_npc_var.get(), [])

            # 2. Sync the language variable (in case it wasn't set in on_language_change)
            self.current_language = self.lang_var.get().lower()

            # Clear Cache
            self.name_resolution_cache = {}

            # 3. Perform the actual data reload
            if reload_version:
                self.load_assets_index()
                self.load_csv_data()
                # A DLC that doesn't exist in the selected game version would leave an empty, unexplained list
                if self.current_dlc_filter != "all" and not any(
                        ORIGIN_TO_DLC_KEY.get(str(i.get('Origin', '')).strip(), "base") == self.current_dlc_filter for i in self.items_data):
                    self.current_dlc_filter = "all"
            self.load_localization(self.current_language)

            # Rebuild dropdown lists
            self.update_target_list()
            self.update_effect_dropdown()
            self.update_source_dropdown()
            self.update_niche_dropdown()
            if hasattr(self, 'update_rarity_dropdown'): self.update_rarity_dropdown()
            if hasattr(self, 'update_slot_dropdown'): self.update_slot_dropdown()

            # 4. RESTORE STATE
            def restore_selection(var, mapping, raw_val):
                if raw_val:
                    # Find the localized name that matches the original raw ID
                    new_name = next((name for name, raw in mapping.items() if raw == raw_val), "All")
                    var.set(new_name)
                else:
                    var.set("All")

            restore_selection(self.rarity_var, self.rarity_display_to_raw, current_rarity_raw)
            restore_selection(self.alloc_var, self.alloc_display_to_raw, current_alloc_raw)
            restore_selection(self.target_var, self.target_display_to_guid, current_target_guid)
            restore_selection(self.niche_var, self.niche_display_to_raw, current_niche_raw)
            restore_selection(self.effect_var, self.effect_display_to_raw, current_eff_raw)
            restore_selection(self.source_var, self.source_display_to_raw, current_source_raw)

            # Rebuild NPC dropdown for the restored category, then restore NPC selection
            self.update_source_npc_dropdown()
            if current_npc_pool_ids:
                npc_options = getattr(self, 'source_npc_display_to_raw', {})
                restored_npc = next(
                    (n for n, ids in npc_options.items() if any(i in ids for i in current_npc_pool_ids)),
                    "All"
                )
                self._suppress_npc_refresh = True
                self.source_npc_var.set(restored_npc)
                self._suppress_npc_refresh = False

            # Refresh - its own internal selection restore (captured from the tree's still untouched selection at its start) already re-selects, scrolls into view, and fires on_item_select via <<TreeviewSelect>>.
            self._suppress_refresh = False
            self.refresh_table()
            if reload_version and not self.tree.selection():
                self.clear_details_panel()
            if getattr(self, 'compare_win', None) is not None:
                self._cmp_reload()

        except Exception as e:
            import traceback
            traceback.print_exc()
        finally:
            # A more robust cleanup
            if hasattr(self, 'overlay') and self.overlay:
                for child in self.overlay.winfo_children():
                    child.destroy()
                self.overlay.destroy()

            self.overlay = None
            self.root.config(cursor="")
            self.root.update()

            # Release the lock so future swaps can happen
            self._language_swap_in_progress = False

    # LOGIC for what happens on a table refresh - when filtering, changing language, selecting another item
    def refresh_table(self):
        # While restoring filter state after a language swap, each var.set() call would otherwise trigger its own full refresh (and re-select, re-flashing the header).
        if getattr(self, '_suppress_refresh', False):
            return

        # 1. CAPTURE CURRENT SELECTION
        selected = self.tree.selection()
        prev_selected_guid = selected[0] if selected else None

        # Clear current view
        for item in self.tree.get_children(): self.tree.delete(item)

        pre_dlc_list = []      # Items that pass search/rarity/etc. (Used for counts)
        filtered_items = []    # Final items to show in the table

        # 2. Get all current filter values
        rarity_disp = self.rarity_var.get()
        rarity_raw_filter = self.rarity_display_to_raw.get(rarity_disp)
        alloc_disp = self.alloc_var.get()
        alloc_raw_filter = self.alloc_display_to_raw.get(alloc_disp)
        target_name = self.target_var.get()
        target_guid_filter = self.target_display_to_guid.get(target_name)
        niche_disp = self.niche_var.get()
        niche_raw_filter = self.niche_display_to_raw.get(niche_disp)
        eff_disp = self.effect_var.get()
        eff_raw_filter = self.effect_display_to_raw.get(eff_disp)
        source_name = self.source_var.get()
        s_query = fold(self.search_var.get().strip())

        # 3. Filter Logic
        for item in self.items_data:

            is_dlc_match = True

            # Dropdown filters
            if rarity_disp != "All" and item['Rarity'] != rarity_raw_filter: continue
            if alloc_disp != "All" and item['Allocation'] != alloc_raw_filter: continue
            if niche_disp != "All" and item['Niche'] != niche_raw_filter: continue

            if target_name != "All":
                combined_targets = item['Targets'] + ";" + item.get('MythicEffect Targets', '')
                t_guids = combined_targets.replace('|', ';').replace(':', ';').split(';')
                if target_guid_filter not in [t.strip() for t in t_guids]: continue

            if eff_disp != "All" and eff_raw_filter is not None:
                # 1. Gather all raw strings from the effect columns
                raw_eff_str = (item.get('Buff Effects', '') + "|" +
                            item.get('BoostBuff Effects', '') + "|" +
                            item.get('MythicEffect Effects', '') + "|" +
                            item.get('Effects', '')).strip()

                target_add_eff_id = ADDITIONAL_EFFECTS_ID[1] if isinstance(ADDITIONAL_EFFECTS_ID, list) else ADDITIONAL_EFFECTS_ID
                parts = [p.strip() for p in raw_eff_str.split('|') if p.strip()]

                item_search_terms = []
                for p in parts:
                    # Extract the base key (ID or main string)
                    # Handles "Key: Value" or "ID Value"
                    base_key = re.split(r'[:\s]', p)[0].strip()
                    item_search_terms.append(base_key.lower())
                    alias = EFFECT_TAG_ALIASES.get(base_key)
                    if alias:
                        item_search_terms.append(alias.lower())

                    # --- Case A: ChangeNeedAttributesOf (Already working) ---
                    if "ChangeNeedAttributesOf" in p:
                        try:
                            attr_id = p.split(":")[-1].strip().split()[0]
                            item_search_terms.append(attr_id.lower())
                        except: pass

                    # --- Case B: Additional Effects (The "Merge" Logic) ---
                    # Matches: "-6916464905928465879 FireSafety: +1"
                    elif base_key == target_add_eff_id:
                        try:
                            sub_parts = p.split()
                            if len(sub_parts) > 1:
                                # 1. Get the attribute name (e.g., "FireSafety")
                                # rstrip(':') removes the colon if it exists
                                attr_key = sub_parts[1].rstrip(':').strip()

                                # 2. Look it up in BUFF_EFFECT_MAPPING to get its GUID
                                # This is what allows it to merge with the "Standard" filter
                                mapping_val = BUFF_EFFECT_MAPPING.get(attr_key)

                                if mapping_val:
                                    # Resolve GUID from [icon, GUID] or raw GUID
                                    resolved_guid = str(mapping_val[1] if isinstance(mapping_val, list) else mapping_val).strip()
                                    item_search_terms.append(resolved_guid.lower())
                                    # Also add the raw name as a fallback
                                    item_search_terms.append(attr_key.lower())
                                else:
                                    # If not in mapping, just add the word "FireSafety"
                                    item_search_terms.append(attr_key.lower())
                        except: pass

                # 3. Final Comparison
                # eff_raw_filter is the GUID/Key from the dropdown
                filter_val = str(eff_raw_filter).lower()
                if filter_val not in item_search_terms:
                    continue

            if source_name != "All":
                allowed_ids = self.source_display_to_raw.get(source_name, [])
                if not isinstance(allowed_ids, list):
                    allowed_ids = [allowed_ids]

                # Narrow to NPC/Type sub-filter when active
                npc_name = self.source_npc_var.get()
                if npc_name != "All":
                    npc_ids = getattr(self, 'source_npc_display_to_raw', {}).get(npc_name, [])
                    allowed_ids = [id_ for id_ in allowed_ids if id_ in npc_ids]

                item_source_raw = item.get('Source', '')
                source_parts = [p.strip() for p in item_source_raw.split('|') if p.strip()]

                found_source = False
                for p in source_parts:
                    if "[" in p and "]" in p:
                        item_raw_id = f"POOL_{p.split('[')[0].strip()}"
                    else:
                        item_raw_id = p.split(':', 1)[0].strip()

                    # Check if this item's source ID is in our list of allowed IDs
                    if item_raw_id in allowed_ids:
                        found_source = True
                        break

                if not found_source:
                    continue

            # Resolve name for search and display
            raw_name = self.get_resolved_name(item['GUID'])
            if raw_name.startswith("Unknown"): continue

            # Search query logic
            if s_query:
                found_match = False

                # 1. NUMBER SEARCH: Strictly filter by GUID prefix
                if s_query.isdigit():
                    if item['GUID'].startswith(s_query):
                        found_match = True
                else:
                    # 2. NAME MATCH
                    if s_query in fold(raw_name):
                        found_match = True

                    # 3. CATEGORY MATCH (Compare against Localized UI text)
                    if not found_match:
                        raw_niche = item.get('Niche', '')
                        niche_val = NICHE_LOCA_MAPPING.get(raw_niche)
                        _, loc_niche = self.resolve_loca_and_icon(niche_val, raw_niche)

                        raw_rarity = item.get('Rarity', '')
                        rar_id = RARITY_LOCA_MAPPING.get(raw_rarity)
                        loc_rarity = self.localization_map.get(rar_id, raw_rarity) if rar_id else raw_rarity

                        raw_alloc = item.get('Allocation', '')
                        alloc_val = SLOT_LOCA_MAPPING.get(raw_alloc)
                        _, loc_alloc = self.resolve_loca_and_icon(alloc_val, raw_alloc)

                        # Using 'in' allows partial matching (e.g., "civic" finds "Civic Buildings")
                        if (s_query in fold(loc_niche) or
                            s_query in fold(loc_rarity) or
                            s_query in fold(loc_alloc)):
                            found_match = True

                    # 4. CONTENT MATCH (Targets, Sources, Effects)
                    if not found_match:
                        # 4a. Targets (Translate GUIDs to readable names)
                        target_raw = item.get('Targets', '')
                        if target_raw and target_raw != "None":
                            t_guids = target_raw.replace('|', ';').replace(':', ';').split(';')
                            resolved_targets = fold(" ".join([self.get_resolved_name(g.strip()) for g in t_guids if g.strip()]))
                            if s_query in resolved_targets:
                                found_match = True

                    if not found_match:
                        # 4b. Sources (Translate source formatting to readable text)
                        source_raw = item.get('Source', '')
                        if source_raw and source_raw != "None":
                            res_sources = fold(" ".join(self.resolve_source(source_raw)))
                            if s_query in res_sources:
                                found_match = True

                    if not found_match:
                        # 4c. Effects (Check raw text AND localized dropdown names)
                        eff_raw = (item.get('Buff Effects', '') + "|" + item.get('BoostBuff Effects', '') + "|" + item.get('MythicEffect Effects', '')).strip()
                        if eff_raw and eff_raw != "None":
                            if s_query in fold(eff_raw):
                                found_match = True
                            else:
                                # Check if the search term matches the localized name of the effect.
                                # raw_id is always the dropdown's first-seen ("canonical") key, so
                                # also check any tag that aliases to it (e.g. Distributor->Aqueduct).
                                for disp_name, raw_id in getattr(self, 'effect_display_to_raw', {}).items():
                                    if s_query not in fold(disp_name):
                                        continue
                                    if raw_id in eff_raw or any(v == raw_id and k in eff_raw for k, v in EFFECT_TAG_ALIASES.items()):
                                        found_match = True
                                        break

                # If after all checks we found nothing, skip this item
                if not found_match:
                    continue

            # If it reached here, it passed all text/dropdown filters!
            pre_dlc_list.append(item)

            # DLC / VERSION FILTER (authoritative on Values/Item/Origin, not the icon path)
            if self.current_dlc_filter != "all":
                item_dlc_key = ORIGIN_TO_DLC_KEY.get(str(item.get('Origin', '')).strip(), "base")
                if item_dlc_key != self.current_dlc_filter:
                    is_dlc_match = False

            # Now this is safe because is_dlc_match is guaranteed to exist
            if is_dlc_match:
                filtered_items.append(item)

        # UPDATE MENU LABELS (Do this ONCE after the loop finishes)
        counts = self.get_dlc_counts(pre_dlc_list)
        # Update the main button text with the current selection and its count
        current_count = counts.get(self.current_dlc_filter, 0)
        display_name = "All" if self.current_dlc_filter == "all" else self.current_dlc_filter.upper()
        # Update the button text dynamically
        if self.current_dlc_filter != "all" and self.current_dlc_filter in self.menu_icons:
             self.dlc_btn.config(text=f" {display_name} ({current_count}) ▽", image=self.menu_icons[self.current_dlc_filter], compound=tk.LEFT)
        else:
             self.dlc_btn.config(text=f"DLC: {display_name} ({current_count}) ▽", image="")
        self.update_dlc_menu_labels(counts)

        # 4. PERSISTENT SORTING LOGIC
        if self.current_sort_col == "GUID":
            filtered_items.sort(
                key=lambda x: int(x['GUID']) if x['GUID'].isdigit() else 0,
                reverse=self.current_sort_reverse
            )
        else: # Sort by Name
            filtered_items.sort(
                key=lambda x: self.get_resolved_name(x['GUID']).lower(),
                reverse=self.current_sort_reverse
            )

        # 5. RENDER LOGIC
        for item in filtered_items:
            current_guid = item['GUID']
            photo = self.icon_cache.get(current_guid + "_small")
            if not photo:
                icon_pil = self.get_icon_image(item['Icon'], size=(36, 36))
                if icon_pil:
                    photo = ImageTk.PhotoImage(icon_pil)
                    self.icon_cache[current_guid + "_small"] = photo

            res_name = self.get_resolved_name(current_guid)

            # Insert the item
            self.tree.insert("", tk.END, iid=current_guid, text="", image=photo, values=(res_name, current_guid))

        # 6. RESTORE SELECTION
        if prev_selected_guid and self.tree.exists(prev_selected_guid):
            self.tree.selection_set(prev_selected_guid)
            self.tree.see(prev_selected_guid)

    # Resolve Boost Condition to OasisIds
    def resolve_boost_condition(self, raw_condition):
        if not raw_condition or raw_condition == "None": return ""

        def resolve_all_guids(text):
            def r_g(m):
                g = m.group(0)
                if len(g.replace('-', '')) < 4: return g
                if g in MANUAL_GUID_MAP:
                    oid = MANUAL_GUID_MAP[g]
                    if isinstance(oid, list):
                        return " ".join([self.localization_map.get(o, o).replace("{}", "").strip() for o in oid])
                    return self.localization_map.get(oid, oid).replace("{}", "").strip()
                res = self.get_resolved_name(g)
                if not res.startswith("Unknown"):
                    return res
                # No OasisID of its own (common for AssetPools) - fall back to listing the resolved names of its individual members instead of a bare GUID.
                members = self.asset_pool_members.get(g)
                if members:
                    member_names = [self.get_resolved_name(mg) for mg in members]
                    member_names = [n for n in member_names if not n.startswith("Unknown")]
                    if member_names:
                        return ", ".join(member_names)
                return g
            return re.sub(r'(?<![+\d\-.])\b-?\d{4,20}\b(?![%])', r_g, str(text))

        parts = [p.strip() for p in raw_condition.split('|') if p.strip()]
        resolved_parts = []

        is_complex_condition = any(
            m in raw_condition for m in list(MODULE_MAPPING.keys()) +
            ["ConditionEmperorRelation", "ConditionDiplomacyState"] +
            list(CONDITION_LOCATIONS.keys())
        )

        for part in parts:
            if ":" in part:
                left, right = part.split(':', 1)
                left, right = left.strip(), right.strip()

                loc_label = ""
                if left in ("ConditionPlayerCounter", "ConditionCompareVariable", "ConditionRomanization"): loc_label = ""
                elif left in CONDITION_TYPES: loc_label = self.resolve_oasis_list(CONDITION_TYPES[left])
                elif left in MODULE_MAPPING: loc_label = self.resolve_oasis_list(MODULE_MAPPING[left])
                else: loc_label = resolve_all_guids(left)

                if loc_label: loc_label = loc_label.replace("{}", "").rstrip(':').strip()

                for comp, symbol in COMPARE_OPS.items(): right = right.replace(comp, symbol)

                if "ConditionEmperorRelation" in left:
                    for k, v in EMPEROR_RELATION_VALUES.items():
                        if k in right: right = right.replace(k, self.resolve_oasis_list(v))
                elif "ConditionDiplomacyState" in left:
                    for k, v in DIPLOMACY_STATE_VALUES.items():
                        if k in right: right = right.replace(k, self.resolve_oasis_list(v))

                if left == "ConditionReligion" and right.strip() == "0":
                    right = self.resolve_oasis_list(RELIGION_ZERO_ID)

                if left == "ConditionFestivalActive" and not right.strip():
                    right = self.resolve_oasis_list(FESTIVAL_ANY_ID)

                if left == "ConditionCompareVariable":
                    var_name, _, bool_val = right.strip().partition(' ')
                    var_name = re.sub(r'(?<!^)(?=[A-Z])', ' ', var_name.strip()).strip()
                    check = "✓" if bool_val.strip() == "1" else "✗"
                    var_icon = "data/ui/fhd/base/icon_content/quest_tracker/icon_2d_quest_tracker.png"
                    right = f"[SIMG:{var_icon}] {var_name} {check}"

                if left == "ConditionRaceOutcome":
                    position, _, event_guid = right.strip().partition(' ')
                    right = f"{position} | {event_guid}".strip()

                if left == "ConditionRomanization":
                    label = self.resolve_oasis_list(CONDITION_TYPES["ConditionRomanization"]).replace("{}", "").strip()
                    right = f"{label} {right.strip().replace(' ', '')}%"

                if "PopulationByGroup" in right:
                    right = right.replace("PopulationByGroup", "").strip()

                if "GoodsInStock" in right:
                    loc_storage = self.resolve_oasis_list(STORAGE_LOCA_ID).replace("{}", "").strip()
                    right = right.replace("GoodsInStock", loc_storage).strip()

                for attr_key, attr_oid in CONDITION_ATTRIBUTES.items():
                    if attr_key in right:
                        loc_attr = self.resolve_oasis_list(attr_oid)
                        if attr_key == "IslandsDiscovered":
                            loc_attr = re.sub(r'\{.*?\}|/', '', loc_attr).strip()
                        right = re.sub(r'\b' + re.escape(attr_key) + r'\b', loc_attr, right)

                right = resolve_all_guids(right)
                if loc_label: resolved_parts.append(f"{loc_label}: {right}")
                else: resolved_parts.append(right)
            else:
                sub_parts = [sp.strip() for sp in part.split(',')]
                res_sub = []
                for sp in sub_parts:
                    if sp in CONDITION_LOCATIONS: res_sub.append(self.resolve_oasis_list(CONDITION_LOCATIONS[sp]))
                    elif sp in MODULE_MAPPING: res_sub.append(self.resolve_oasis_list(MODULE_MAPPING[sp]).replace("{}", "").strip())
                    else: res_sub.append(resolve_all_guids(sp))
                resolved_parts.append(" ".join(res_sub))

        joiner = " | " if is_complex_condition else " "
        return joiner.join([p for p in resolved_parts if p])

    # Target hover tooltip for multi-target items. Pins it on click. Supports scrolling and 2 columns.
    def show_target_tooltip(self, event, sub_targets, pinned=False):
        if not sub_targets: return

        # If we just moved from one target to another, stop the 'actually_hide' task from the previous target immediately.
        if hasattr(self, "_hide_timer") and self._hide_timer:
            self.root.after_cancel(self._hide_timer)
            self._hide_timer = None

        # If already pinned, don't let a hover event overwrite it
        if getattr(self, "tooltip_pinned", False) and not pinned:
            return

        # Setup state
        self.tooltip_pinned = pinned

        # Cleanup existing window
        if hasattr(self, "target_tooltip") and self.target_tooltip:
            try: self.target_tooltip.destroy()
            except: pass

        self.target_tooltip = tk.Toplevel(self.root)
        self.target_tooltip.wm_overrideredirect(True)

        # Color coding: Gold for pinned, standard blue/grey for hover
        border_color = "#ffd700" if pinned else "#4a90e2"
        self.target_tooltip.configure(bg="#1a2e47", highlightbackground=border_color, highlightthickness=2)

        # 1. PREPARE DATA
        clean_text = sub_targets.strip()
        lines = [line.strip() for line in clean_text.split('\n') if line.strip()]
        num_total = len(lines)
        max_visible_rows = 20

        if num_total > max_visible_rows:
            is_split = True
            num_actual_rows = (num_total + 1) // 2
            left_col = lines[:num_actual_rows]
            right_col = lines[num_actual_rows:]
            display_rows = max_visible_rows
        else:
            is_split = False
            num_actual_rows = num_total
            display_rows = num_total

        # 2. CALCULATE WIDTHS
        def get_width(text_list):
            if not text_list: return 0
            return max(len(re.sub(r"\[SIMG:.*?\]", "   ", l)) for l in text_list)

        if is_split:
            max_l = get_width(left_col)
            max_r = get_width(right_col)
            col_width_px = (max_l * 9) + 50
            total_width = col_width_px + (max_r * 9) + 70
        else:
            max_w = get_width(lines)
            total_width = (max_w * 9) + 60
            col_width_px = 0

        # 3. CREATE UI
        line_height = 25
        header_height = 30 if pinned else 0
        margin_v = 15
        total_height = (min(display_rows, num_actual_rows) * line_height) + margin_v + header_height

        container = tk.Frame(self.target_tooltip, bg="#1a2e47")
        container.pack(fill="both", expand=True)

        if pinned:
            bar = tk.Frame(container, bg="#0d1b2a")
            bar.pack(side=tk.TOP, fill=tk.X)
            tk.Label(bar, text=" Pinned Asset Pool", bg="#0d1b2a", fg="#ffd700", font=(FONT_BODY[0], 9, "bold")).pack(side=tk.LEFT)
            close_btn = tk.Label(bar, text="× ", bg="#0d1b2a", fg="#ffd700", font=("Arial", 14, "bold"), cursor="hand2")
            close_btn.pack(side=tk.RIGHT)
            close_btn.bind("<Button-1>", lambda e: self.close_pinned_tooltip())

        tip_content = tk.Text(
            container, wrap=tk.NONE, bg="#1a2e47", fg="#ffffff", font=FONT_BODY,
            padx=10, pady=5, borderwidth=0, highlightthickness=0, cursor="arrow"
        )

        scrollbar = tk.Scrollbar(container, orient=tk.VERTICAL, command=tip_content.yview)
        tip_content.configure(yscrollcommand=scrollbar.set)

        if num_actual_rows > max_visible_rows:
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tip_content.pack(side=tk.LEFT, fill="both", expand=True)

        # 4. INSERT TEXT
        if is_split:
            tip_content.tag_configure("multi_col", tabs=(col_width_px,), spacing1=0, spacing3=0)
            combined_text = ""
            for i in range(num_actual_rows):
                l_item = left_col[i]
                r_item = right_col[i] if i < len(right_col) else ""
                combined_text += f"{l_item}\t{r_item}\n"
            self.insert_text_with_icons(tip_content, combined_text.strip(), ("multi_col"))
        else:
            tip_content.tag_configure("single_col", spacing1=0, spacing3=0)
            self.insert_text_with_icons(tip_content, clean_text, ("single_col"))

        tip_content.config(state=tk.DISABLED)

        # 5. POSITIONING & EVENTS
        self.target_tooltip.geometry(f"{int(total_width)}x{int(total_height)}")
        self.target_tooltip.wm_geometry(f"+{event.x_root + 10}+{event.y_root + 10}")

        if pinned:
            self.target_tooltip.focus_set()
            self.target_tooltip.bind("<FocusOut>", lambda e: self.close_pinned_tooltip())
        else:
            # Hover bridge logic
            self.target_tooltip.bind("<Enter>", self._on_tooltip_enter)
            self.target_tooltip.bind("<Leave>", self.hide_target_tooltip)

    def close_pinned_tooltip(self):
        self.tooltip_pinned = False
        if hasattr(self, "target_tooltip") and self.target_tooltip:
            self.target_tooltip.destroy()
            self.target_tooltip = None

    def hide_target_tooltip(self, event=None):
        if getattr(self, "tooltip_pinned", False):
            return
        if hasattr(self, "_hide_timer") and self._hide_timer:
            try:
                self.root.after_cancel(self._hide_timer)
            except:
                pass
        self._hide_timer = self.root.after(100, self._actually_hide)

    def _on_tooltip_enter(self, event):
        if hasattr(self, "_hide_timer") and self._hide_timer:
            self.root.after_cancel(self._hide_timer)
            self._hide_timer = None

    def _actually_hide(self):
        if hasattr(self, "target_tooltip") and self.target_tooltip:
            x, y = self.root.winfo_pointerxy()
            widget_under_mouse = self.root.winfo_containing(x, y)

            if widget_under_mouse and str(widget_under_mouse).startswith(str(self.target_tooltip)):
                self._hide_timer = None
                return

            self.target_tooltip.destroy()
            self.target_tooltip = None

        self._hide_timer = None

    def plain_building_name(self, guid):
        name = self.get_resolved_name(guid)
        suffix = self.region_suffix(guid)
        return name[:-len(suffix)] if suffix and name.endswith(suffix) else name

    # Plain building name -> {region: {is_floodplain, ...}} over every region-tagged building in the
    # game, i.e. which regional / land-riverbank versions of that building exist at all.
    # Rebuilt whenever the name cache is replaced (language or game version switch).
    def building_variants(self):
        if getattr(self, "_building_variants_for", None) is not self.name_resolution_cache:
            variants = {}
            for guid in set(self.asset_associated_region) | set(self.asset_farm_terrain):
                if self.get_resolved_name(guid).startswith("Unknown"):
                    continue
                region, floodplain = self.asset_region(guid)
                variants.setdefault(self.plain_building_name(guid), {}).setdefault(region, set()).add(floodplain)
            self._building_variants = variants
            self._building_variants_for = self.name_resolution_cache
        return self._building_variants

    # Text-only name (target dropdown): the region/riverbank tag is kept only when the game has more
    # than one version of the building, so the entries stay distinguishable.
    def target_display_name(self, guid):
        plain = self.plain_building_name(guid)
        versions = sum(len(flags) for flags in self.building_variants().get(plain, {}).values())
        return self.get_resolved_name(guid) if versions > 1 else plain

    # Region / land-riverbank icons behind a plain building name. present = {region: {is_floodplain, ...}}
    # for the version(s) being shown. Region icons only when the game has the building in more than
    # one region; land/riverbank icons only where both terrain versions exist.
    def variant_markers(self, plain_name, present):
        in_game = self.building_variants().get(plain_name, {})
        regions = [r for r in REGION_ORDER if r in present]
        show_regions = len(set(in_game) | set(regions)) > 1
        markers = []
        for r in regions:
            parts = [f"[SIMG:{REGION_TAGS[r][0]}]"] if show_regions else []
            if not {True, False} - (in_game.get(r, set()) | present[r]):
                icons = [f"[SIMG:{icon}]" for flag, icon in ((False, TERRAIN_LAND_ICON), (True, TERRAIN_FLOODPLAIN_ICON)) if flag in present[r]]
                parts.append(f"({'|'.join(icons)})")
            if parts:
                markers.append(" ".join(parts))
        return " · ".join(markers)

    # Helper to split Target GUIDs and resolve names for an asset pool's popup list.
    # Regional variants of one building are condensed into one line under the plain name. Region
    # icons appear only when the game has that building in more than one region (so they say which
    # one is meant, even if the pool lists just one); land/riverbank icons only where both exist.
    def get_target_info(self, group):
        if ":" in group:
            p_guid, m_str = group.split(":", 1)
            p_name = self.get_resolved_name(p_guid)

            sub_guids = [m.strip() for m in m_str.split(";") if m.strip()]
            variants = {}  # plain name -> {"icon", "regions": {region: {is_floodplain, ...}}}

            for m_guid in sub_guids:
                if self.get_resolved_name(m_guid).startswith("Unknown"): continue
                base = self.plain_building_name(m_guid)
                region, floodplain = self.asset_region(m_guid)

                entry = variants.setdefault(base, {"icon": None, "regions": {}})
                icon_path = self.get_target_icon(m_guid)
                # The default (Latium, land) variant's icon represents the condensed line.
                if icon_path and (entry["icon"] is None or (region == "Roman" and not floodplain)):
                    entry["icon"] = icon_path
                entry["regions"].setdefault(region, set()).add(floodplain)

            lines = []
            for base in sorted(variants, key=fold):
                entry = variants[base]
                icon_tag = f"[SIMG:{entry['icon']}] " if entry["icon"] else "• "
                lines.append(f"{icon_tag}{base} {self.variant_markers(base, entry['regions'])}".rstrip())

            # .strip() prevents the parser from seeing an extra line at the end
            return p_name, "\n".join(lines).strip()

        # Single target (inline in the effect line): plain name + the same markers as in the popups.
        if self.get_resolved_name(group).startswith("Unknown"):
            return group, ""
        region, floodplain = self.asset_region(group)
        plain = self.plain_building_name(group)
        return f"{plain} {self.variant_markers(plain, {region: {floodplain}})}".rstrip(), ""

    # Get and render icon for the target before the target text
    def get_target_icon(self, guid, is_ship=False):
        # 1. Ship override: Use fixed icon for GUID 500465
        if is_ship:
            return self.asset_guid_to_icon.get("500465", "")

        # 2. Multi-target AssetPool check: If it contains a ':', return "" for main view
        if ":" in str(guid):
            return ""

        # 3. Standard inheritance lookup for single GUIDs
        guid_str = str(guid).strip()
        current_guid = guid_str
        visited = set()

        while current_guid:
            if current_guid in visited: break
            visited.add(current_guid)

            icon = self.asset_guid_to_icon.get(current_guid, "")
            if icon: return icon

            # Check for AssetPool fallback if no direct icon (AssetPoolNamed pools are
            # indexed by first-item only; plain AssetPools -- e.g. ChangeNeedAttributesOf
            # targets -- are indexed by their full member list, so fall back to its first entry)
            first_child_guid = self.asset_pool_first_item.get(current_guid)
            if not first_child_guid:
                members = self.asset_pool_members.get(current_guid)
                if members:
                    first_child_guid = members[0]
            if first_child_guid:
                child_current = first_child_guid
                child_visited = set()
                while child_current:
                    if child_current in child_visited: break
                    child_visited.add(child_current)
                    child_icon = self.asset_guid_to_icon.get(child_current, "")
                    if child_icon: return child_icon
                    child_current = self.inheritance_lookup.get(child_current)

            current_guid = self.inheritance_lookup.get(current_guid)
        return ""

    # Complex String Formatting: one raw effect entry (e.g. "ProductivityUpgrade: +50%") -> display text with [SIMG:] icon tags,
    # \t columns (right-aligned value) and \n-separated "\t- " sub-lines. Used by the details panel and the version compare window.
    def resolve_effect_text(self, text):
        if not text or text == "None": return "None"

        def localize_generic(t):
            def replace_tech(m):
                tk_match = m.group(0)
                oid = BUFF_EFFECT_MAPPING.get(tk_match)
                if oid:
                    icon_path, loc_text = self.resolve_loca_and_icon(oid, tk_match)
                    loc_text = loc_text.replace(":", "").strip()
                    if icon_path:
                        return f"[SIMG:{icon_path}] {loc_text}"
                    return loc_text
                return tk_match
            t = re.sub(r'\b[a-zA-Z]+\b', replace_tech, t)

            def replace_guid(m):
                g = m.group(0)
                if len(g.replace('-', '')) < 4: return g
                res = self.get_resolved_name(g)

                if not res.startswith("Unknown"):
                    # --- FIX: Prepend the XML icon if it exists ---
                    icon_path = self.asset_guid_to_icon.get(g)
                    if icon_path:
                        return f"[SIMG:{icon_path}] {res}"
                    return res

                return g
            return re.sub(r'(?<![+\d\-.])\b-?\d{4,20}\b(?![%])', replace_guid, t)

        add_eff_guid = ADDITIONAL_EFFECTS_ID[1] if isinstance(ADDITIONAL_EFFECTS_ID, list) else ADDITIONAL_EFFECTS_ID

        # 1. SPECIAL CASE: ChangeNeedAttributesOf
        if "ChangeNeedAttributesOf" in text:
            # Find all occurrences: (Action) (GUID) (Attribute +Value)
            matches = re.findall(r'(ChangeNeedAttributesOf)\s+(-?\d+):\s*([^|]+)', text)

            if matches:
                # --- STEP 1: Action Mapping (Always use the first match to define the block type) ---
                action_key = matches[0][0]
                a_oid = BUFF_EFFECT_MAPPING.get(action_key)
                a_icon, a_loc = self.resolve_loca_and_icon(a_oid, action_key)

                # Safety check for the path-based mapping we saw in debug
                if not a_icon and isinstance(a_oid, str) and a_oid.endswith('.png'):
                    a_icon, a_loc = a_oid, self.localization_map.get(action_key, "Need Attributes")

                action_prefix = f"[SIMG:{a_icon}] {a_loc.strip()}"

                # --- STEP 2 & 3: Grouping Attributes by Target GUID ---
                # Format: { "2144": [formatted_attr_line1, formatted_attr_line2], ... }
                grouped_data = {}

                for _, target_guid, attr_raw in matches:
                    t_id = target_guid.strip()

                    # Process the Attribute (Step 3)
                    subp = attr_raw.strip().rsplit(' ', 1)
                    if len(subp) == 2:
                        name_raw, val_raw = subp
                        at_oid = BUFF_EFFECT_MAPPING.get(name_raw.strip())
                        at_icon, at_loc = self.resolve_loca_and_icon(at_oid, name_raw.strip())

                        attr_line = f"\t- [SIMG:{at_icon}] {at_loc}\t{val_raw.strip()}"
                    else:
                        attr_line = f"\t- {attr_raw.strip()}"

                    # Grouping
                    if t_id not in grouped_data:
                        grouped_data[t_id] = []
                    grouped_data[t_id].append(attr_line)

                # --- STEP 4: Final UI Block Construction ---
                result_blocks = []
                for guid, lines in grouped_data.items():
                    # Resolve Target Name & Icon from Asset Data (Step 2)
                    t_name = self.get_resolved_name(guid)
                    t_icon = self.get_target_icon(guid)
                    target_str = f"[SIMG:{t_icon}] {t_name}"

                    # Build the header line + all indented attributes
                    # Using \t for the header ensures insert_effect_block handles icons correctly
                    block = f"{action_prefix}\t{target_str}:\n" + "\n".join(lines)
                    result_blocks.append(block)

                return "\n\n".join(result_blocks)

        # 2. SPECIAL CASE: IncidentImmunity
        if "IncidentImmunity" in text:
            raw_content = text.replace("IncidentImmunity", "").replace(":", "").strip()
            raw_incidents = [i.strip() for i in raw_content.split(";") if i.strip()]
            processed_incidents = []
            for term in raw_incidents:
                mapping_val = INCIDENT_MAPPING.get(term)
                icon_path, loc_text = self.resolve_loca_and_icon(mapping_val, term)
                if icon_path:
                    processed_incidents.append(f"[SIMG:{icon_path}] {loc_text}")
                else:
                    processed_incidents.append(loc_text)

            header_guid = "-6905739525374090419"
            header_mapping = BUFF_EFFECT_MAPPING.get("IncidentImmunity", header_guid)
            h_icon, h_text = self.resolve_loca_and_icon(header_mapping, "Incident Immunity")
            header_with_icon = f"[SIMG:{h_icon}] {h_text.replace('{}', '').strip()}" if h_icon else h_text
            return f"{header_with_icon}: {', '.join(processed_incidents)}"

        # 3. SPECIAL CASE: Additional Effects (Radius/Scope)
        if add_eff_guid in text:
            add_eff_icon, add_eff_label = self.resolve_loca_and_icon(ADDITIONAL_EFFECTS_ID, "Additional Effects")
            header = add_eff_label.replace(':', '').strip()
            header_with_icon = f"[SIMG:{add_eff_icon}] {header}" if add_eff_icon else header

            parts = text.split(' ', 1)
            if len(parts) > 1:
                resolved_attrs = localize_generic(parts[1])
                attr_lines = []
                for a in resolved_attrs.split(','):
                    a = re.sub(r':\s*', ' ', a).strip()
                    # If the value itself carries its own icon tag (e.g. a resolved product GUID), split right before that tag so the icon stays glued to the value on the right instead of trailing off the label on the left.
                    icon_tags = list(re.finditer(r'\[(?:IMG|SIMG)[:\s].*?\]', a))
                    if len(icon_tags) >= 2:
                        split_pos = icon_tags[-1].start()
                        left, right = a[:split_pos].strip(), a[split_pos:].strip()
                        attr_lines.append(f"\t- {left}\t{right}")
                        continue
                    subp = a.rsplit(' ', 1)
                    if len(subp) == 2:
                        attr_lines.append(f"\t- {subp[0]}\t{subp[1]}")
                    else:
                        attr_lines.append(f"\t- {a}")
                return header_with_icon + ":\n" + "\n".join(attr_lines)
            return header_with_icon

        # 4. SPECIAL CASE: ReplaceInputs (Old Input Icon+Name -> New Input Icon+Name)
        elif "ReplaceInputs" in text:
            mapping_val = BUFF_EFFECT_MAPPING.get("ReplaceInputs")
            header_icon, header_text = self.resolve_loca_and_icon(mapping_val, "Replace Goods")
            header_with_icon = f"[SIMG:{header_icon}] {header_text}:"

            raw_data = text.replace("ReplaceInputs:", "").strip()
            if "->" in raw_data:
                old_guid, new_guid = [p.strip() for p in raw_data.split("->", 1)]
            else:
                old_guid, new_guid = raw_data.strip(), ""

            old_icon = self.asset_guid_to_icon.get(old_guid)
            old_name = self.get_resolved_name(old_guid)
            new_icon = self.asset_guid_to_icon.get(new_guid)
            new_name = self.get_resolved_name(new_guid)

            arrow_icon = "data/ui/fhd/base/icon_content/generic/icon_2d_arrow_right.png"
            sub_line = f"\t- [SIMG:{old_icon}] {old_name} [SIMG:{arrow_icon}] [SIMG:{new_icon}] {new_name}"
            return f"{header_with_icon}\n{sub_line}"

        # 5. SPECIAL CASE: SelfSupplyInput ("Self-supply {OldInput}" - a ReplaceInputs variant where NewInput is absent, meaning the input good is no longer required)
        elif "SelfSupplyInput" in text:
            old_guid = text.replace("SelfSupplyInput:", "").strip()
            old_icon = self.asset_guid_to_icon.get(old_guid)
            old_name = self.get_resolved_name(old_guid)
            old_str = f"[SIMG:{old_icon}] {old_name}" if old_icon else old_name

            template = self.localization_map.get("-6902431379744152273", "Self-supply {}")
            seg = template.split("{}")
            if len(seg) == 2:
                header_icon = "data/ui/fhd/base/icon_content/generic/icon_2d_generic_rotation.png"
                return f"[SIMG:{header_icon}] {seg[0]}{old_str}{seg[1]}"
            return text

        # 6. SPECIAL CASE: PassiveTradeReward ("{Amount}t {Reward} gained, for every {Amount}t {Sold} sold")
        elif "PassiveTradeReward" in text:
            raw_data = text.replace("PassiveTradeReward:", "").strip()
            parts = raw_data.split()
            if len(parts) == 4:
                reward_amount, reward_product, sold_amount, sold_product = parts

                reward_icon = self.asset_guid_to_icon.get(reward_product)
                reward_name = self.get_resolved_name(reward_product)
                reward_str = f"[SIMG:{reward_icon}] {reward_name}" if reward_icon else reward_name

                sold_icon = self.asset_guid_to_icon.get(sold_product)
                sold_name = self.get_resolved_name(sold_product)
                sold_str = f"[SIMG:{sold_icon}] {sold_name}" if sold_icon else sold_name

                template = self.localization_map.get("-6908854636596559606", "{}t {} gained, for every {}t {} sold")
                seg = template.split("{}")
                if len(seg) == 5:
                    header_icon = "data/ui/fhd/base/icon_content/generic/icon_2d_ship_civilian.png"
                    sentence = "".join([seg[0], reward_amount, seg[1], reward_str, seg[2], sold_amount, seg[3], sold_str, seg[4]])
                    return f"[SIMG:{header_icon}] {sentence}"
            return text

        # 7. SPECIAL CASE: GenerateLimitedLode ("Replenishes {Amount}t of {Fertility} every {Minutes} minutes")
        elif "GenerateLimitedLode" in text:
            raw_data = text.replace("GenerateLimitedLode:", "").strip()
            parts = raw_data.split()
            if len(parts) == 3:
                fertility_guid, amount, minutes = parts

                f_icon = self.get_target_icon(fertility_guid)
                f_name = self.get_resolved_name(fertility_guid)
                fertility_str = f"[SIMG:{f_icon}] {f_name}" if f_icon else f_name

                template = self.localization_map.get("-6906475771278835665", "Replenishes {}t of {} every {} minutes")
                seg = template.split("{}")
                if len(seg) == 4:
                    header_icon = "data/ui/fhd/base/icon_content/generic/icon_2d_fertility.png"
                    # The German source text reorders its arguments (minutes first); every other language keeps the English amount/fertility/minutes order.
                    if self.current_language == "german":
                        sentence = "".join([seg[0], minutes, seg[1], amount, seg[2], fertility_str, seg[3]])
                    else:
                        sentence = "".join([seg[0], amount, seg[1], fertility_str, seg[2], minutes, seg[3]])
                    return f"[SIMG:{header_icon}] {sentence}"
            return text

        # 8. SPECIAL CASE: AdditionalOutput
        elif "AdditionalOutput" in text:
            # 1. Resolve Header using BUFF_EFFECT_MAPPING entry
            # Entry: ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_goods.png", "-6899820196143793484"]
            mapping_val = BUFF_EFFECT_MAPPING.get("AdditionalOutput")
            header_icon, header_text = self.resolve_loca_and_icon(mapping_val, "Additional Output")

            header_with_icon = f"[SIMG:{header_icon}] {header_text}:"

            # 2. Parse the CSV Data (e.g., "AdditionalOutput: 31697 1/10")
            raw_data = text.replace("AdditionalOutput:", "").strip()
            parts = raw_data.split()

            if len(parts) >= 2:
                # GUID and Amount provided
                product_guid = parts[0]
                amount = parts[1]
                # Resolve product using single GUID string logic
                prod_icon = self.asset_guid_to_icon.get(product_guid)
                prod_text = self.get_resolved_name(product_guid)

            else:
                # No product GUID provided -> use your supplied fallback tuple
                fallback_val = ["data/ui/fhd/base/icon_content/generic/icon_2d_generic_item.png", "-6913919693270396287"]
                amount = parts[0] if parts else "1"
                prod_icon, prod_text = self.resolve_loca_and_icon(fallback_val, "Storage")

            # 3. Clean the product name
            clean_product_name = re.sub(r'<[^>]+>', '', prod_text).replace("{}", "").strip()

            # 4. Construct the output string (Matches "Additional Effects" layout)
            # \t- for indentation, second \t for right-aligned amount
            sub_line = f"\t- [SIMG:{prod_icon}] {clean_product_name}\t{amount}"

            return f"{header_with_icon}\n{sub_line}"

        # 9. SPECIAL CASE: GoodConsumptionUpgrade (same shape as the generic fallback below, just keeping the trailing colon that fallback headers otherwise strip)
        elif "GoodConsumptionUpgrade" in text:
            mapping_val = BUFF_EFFECT_MAPPING.get("GoodConsumptionUpgrade")
            header_icon, header_text = self.resolve_loca_and_icon(mapping_val, "Goods Consumption")
            header_with_icon = f"[SIMG:{header_icon}] {header_text}:"

            raw_val = text.split(':', 1)[1].strip() if ':' in text else ""
            localized_val = localize_generic(raw_val)
            if localized_val:
                return f"{header_with_icon}\t{localized_val}"
            return header_with_icon

        # 10. FINAL FALLBACK: Standard Effects (e.g., AttackPower: 10%)
        # Split into Key and Value
        parts = text.split(':', 1)
        tech_key = parts[0].strip()
        raw_val = parts[1].strip() if len(parts) > 1 else ""

        # Resolve the Label and Icon for the Key
        oid = BUFF_EFFECT_MAPPING.get(tech_key)
        icon_path, loc_title = self.resolve_loca_and_icon(oid, tech_key)

        # Fetch Icon and Name if the key is a GUID
        if not icon_path and tech_key.replace('-', '').isdigit():
            icon_path = self.asset_guid_to_icon.get(tech_key)
            loc_name = self.get_resolved_name(tech_key)
            if not loc_name.startswith("Unknown"):
                loc_title = loc_name

        title = loc_title.replace("{}", "").replace(":", "").strip().rstrip("!").strip()
        header_with_icon = f"[SIMG:{icon_path}] {title}" if icon_path else title

        # Localize the Value (important for OasisIDs in generic values)
        localized_val = localize_generic(raw_val)

        if localized_val:
            # Use \t for the Right-Alignment logic
            return f"{header_with_icon}\t{localized_val}"

        return header_with_icon

    # Main Logic of what happens when you click on an item in the left panel
    def on_item_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        guid = sel[0]
        data = next((item for item in self.items_data if item['GUID'] == guid), None)
        if not data: return

        # An open version compare window follows the selected item
        if getattr(self, 'compare_win', None) is not None:
            self._cmp_show_item(guid)

        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete("1.0", tk.END)

        # Details Setup
        rarity_raw = data.get('Rarity', 'None')
        rarity_guid = RARITY_LOCA_MAPPING.get(rarity_raw)
        if rarity_guid:
            rarity_display = self.localization_map.get(rarity_guid, rarity_raw).upper()
        else:
            rarity_display = rarity_raw.upper()

        # Get the Color
        rarity_color = RARITY_COLORS.get(rarity_raw, "#333333")
        item_name = self.get_resolved_name(guid)

        desc_id = data.get('InfoDescription', '').strip()
        description = self.localization_map.get(desc_id, f"ID: {desc_id}") if desc_id else "No description available."

        self.draw_header_gradient(rarity_color, rarity_display, item_name, description)

        width = self.header_canvas.winfo_width()
        if width <= 1: width = 800

        # Construct customized 128x128 icon
        size = (128, 128)
        alloc_raw = data.get('Allocation', '').strip()
        is_ship = alloc_raw.lower() in ["ships", "ship"]
        prefix = "ship" if is_ship else "villa"
        # No dedicated background art ships for Unique; reuse the Legendary frame.
        rarity_key = "legendary" if rarity_raw == "Unique" else rarity_raw.lower()

        bg_img = self.get_icon_image(f"data/ui/4k/base/features/goods_items/item_{prefix}_{rarity_key}_color.png", size)
        stroke_img = self.get_icon_image(f"data/ui/4k/base/features/goods_items/item_{prefix}_stroke_outer.png", size)
        item_img = self.get_icon_image(data['Icon'], size)

        base = Image.new("RGBA", size, (0,0,0,0))
        if bg_img: base.alpha_composite(bg_img)
        if stroke_img: base.alpha_composite(stroke_img)
        if item_img: base.alpha_composite(item_img)

        # DLC Version Icon Logic
        icon_path = data.get('Icon', '')
        origin_raw = data.get('Origin', '').strip()
        dlc_key = self.get_dlc_key_from_path(icon_path, origin_raw)

        # Only show obsidian price if it's dlc01 AND sold by the obsidian trader (GUID 145045)
        source_raw_price = data.get('Source', '')
        is_obsidian_item = (dlc_key == "dlc01") and ("145045" in source_raw_price)

        # Get the first icon path from your DLC_ICONS mapping
        dlc_icon_rel_path = DLC_ICONS.get(dlc_key, DLC_ICONS["base"])[0]

        # Load the icon (reusing your get_icon_image helper)
        dlc_icon_pil = self.get_icon_image(dlc_icon_rel_path, size=(32, 32))

        if dlc_icon_pil:
            dlc_photo = ImageTk.PhotoImage(dlc_icon_pil)
            # We must keep a reference so it doesn't get garbage collected
            self.header_dlc_icon = dlc_photo

            # Draw the icon on the canvas
            # Positioned at 152 vertical (matching your text) but shifted left
            # We use width - 110 to stay clear of the "GUID: 12345" text
            self.header_canvas.create_image(width - 40, 158, anchor="se", image=dlc_photo)

        # GUID in upper right corner
        self.header_canvas.create_text(width - 80, 152, anchor="se", text=f"{guid}", font=FONT_SMALL, fill=FG_DIM)

        photo = ImageTk.PhotoImage(base)
        self.icon_cache[guid + "_header"] = photo

        # 128x128 icon drawn at left edge
        self.header_canvas.create_image(15, 15, anchor="nw", image=self.icon_cache[guid + "_header"])

        big_sep = f"{'═' * 47}\n"

        # --- Niche & Allocation ---
        niche_raw = data.get('Niche', 'None')
        niche_val = NICHE_LOCA_MAPPING.get(niche_raw)
        n_icon, n_text = self.resolve_loca_and_icon(niche_val, niche_raw)

        alloc_raw = data.get('Allocation', '').strip()
        alloc_val = SLOT_LOCA_MAPPING.get(alloc_raw)
        a_icon, a_text = self.resolve_loca_and_icon(alloc_val, alloc_raw)

        self.details_text.insert(tk.END, big_sep)

        # 1. Create a transparent frame that spans the width of the text area
        # We use a slightly smaller width to account for margins
        f = tk.Frame(self.details_text, bg=BG_MAIN, width=790, height=25)
        f.pack_propagate(False) # Prevent the frame from shrinking to icon size

        # 2. Add Niche to the LEFT of this frame
        n_frame = tk.Frame(f, bg=BG_MAIN)
        n_frame.pack(side=tk.LEFT)
        if n_icon:
            img_n = self.get_icon_image(n_icon, (25, 25))
            if img_n:
                ph_n = ImageTk.PhotoImage(img_n)
                self.icon_cache[f"niche_{n_icon}"] = ph_n
                tk.Label(n_frame, image=ph_n, bg=BG_MAIN).pack(side=tk.LEFT)
        tk.Label(n_frame, text=n_text.upper(), font=FONT_UI_BOLD, fg=FG_MAIN, bg=BG_MAIN).pack(side=tk.LEFT, padx=10)

        # 3. Add Allocation to the RIGHT of this frame
        a_frame = tk.Frame(f, bg=BG_MAIN)
        a_frame.pack(side=tk.RIGHT)
        tk.Label(a_frame, text=a_text.upper(), font=FONT_UI_BOLD, fg=FG_MAIN, bg=BG_MAIN).pack(side=tk.RIGHT, padx=10)
        if a_icon:
            img_a = self.get_icon_image(a_icon, (25, 25))
            if img_a:
                ph_a = ImageTk.PhotoImage(img_a)
                self.icon_cache[f"alloc_{a_icon}"] = ph_a
                tk.Label(a_frame, image=ph_a, bg=BG_MAIN).pack(side=tk.RIGHT)

        # 4. Embed this entire horizontal "row" into the text widget
        self.details_text.window_create(tk.END, window=f)
        self.details_text.insert(tk.END, "\n")
        self.details_text.insert(tk.END, big_sep)

        # --- START MERGED CONTAINER TARGET AND REGULAR BUFFS ---
        # Record the start index here and only close it after all effects are done.
        merged_start = self.details_text.index(tk.INSERT)

        # The merged container's closing tag_add("section_bg", merged_start, merged_end) below blankets the whole range, so track the Mythic/regular separator's range here to punch the shading back out of it afterwards (it should show the plain BG_MAIN background).
        mythic_gap_ranges = []

        # Effect entries are formatted by resolve_effect_text() (shared with the version compare window)
        res_emb = self.resolve_effect_text

        # Insert Effects logic with bg tags, half spacing, and right-alignment
        def insert_effect_block(raw_str):
            if not raw_str or raw_str == "None" or not raw_str.strip():
                return

            start_idx = self.details_text.index(tk.INSERT)

            # 1. Flexible Splitting
            separator = '|' if '|' in raw_str else ','
            raw_list = [e.strip() for e in raw_str.split(separator) if e.strip()]

            # --- NEW with DLC01: Extract paired AddedFertility + FertilityPercent before main loop ---
            fertility_guid = None
            fertility_pct = None
            filtered_raw_list = []
            additional_output_entries = []
            for e in raw_list:
                if e.startswith("AddedFertility:"):
                    fertility_guid = e.split(":", 1)[1].strip()
                elif e.startswith("FertilityPercent:"):
                    fertility_pct = e.split(":", 1)[1].strip()
                elif "AdditionalOutput:" in e:
                    additional_output_entries.append(e)
                else:
                    filtered_raw_list.append(e)
            raw_list = filtered_raw_list

            # 2. Gather all resolved lines first
            all_lines = []
            for e in raw_list:
                resolved = res_emb(e)
                if not resolved or resolved == "None": continue
                all_lines.extend(resolved.split('\n'))

            # --- Merge multiple AdditionalOutput entries under a single shared header ---
            if additional_output_entries:
                resolved_chunks = [res_emb(e) for e in additional_output_entries]
                resolved_chunks = [c for c in resolved_chunks if c and c != "None"]
                if resolved_chunks:
                    all_lines.append(resolved_chunks[0].split('\n', 1)[0])
                    for chunk in resolved_chunks:
                        parts = chunk.split('\n', 1)
                        if len(parts) == 2:
                            all_lines.append(parts[1])

            # --- NEW with DLC01: Formating for Fertility Items: Append merged fertility line (icon + loca name left, percent right) ---
            if fertility_guid is not None:
                f_name = self.get_resolved_name(fertility_guid)
                f_icon, f_text = self.resolve_loca_and_icon(BUFF_EFFECT_MAPPING.get("AddedFertility"), "AddedFertility")
                specific_icon = self.get_target_icon(fertility_guid)
                name_str = f"[SIMG:{specific_icon}] {f_name}" if specific_icon else f_name
                label = f"{f_text} {name_str}".strip()
                left = f"[SIMG:{f_icon}] {label}" if f_icon else label
                pct = fertility_pct if fertility_pct is not None else "+100%"
                all_lines.append(f"{left}\t{pct}")

            # 3. Filter duplicate headers
            processed_lines = []
            last_header = None

            for line in all_lines:
                if not line.strip(): continue

                is_indented = line.startswith('\t-')

                if not is_indented:
                    # If this is a header (ends with colon) and matches the previous one, skip it!
                    if line.strip().endswith(':') and line == last_header:
                        continue
                    # Update our tracker to the new header
                    last_header = line

                processed_lines.append(line)

            # 4. Insert lines with dynamic spacing
            for i, line in enumerate(processed_lines):
                target_tag = "effect_line_indented" if line.startswith('\t-') else "effect_line"

                if '\t' in line:
                    self.insert_text_with_icons(self.details_text, f"{line}\n", (target_tag))
                else:
                    parts = line.rsplit(' ', 1)
                    if len(parts) == 2 and any(char.isdigit() for char in parts[1]):
                        self.insert_text_with_icons(self.details_text, f"{parts[0]}\t{parts[1]}\n", (target_tag))
                    else:
                        self.insert_text_with_icons(self.details_text, f"{line}\n", (target_tag))

                # Dynamic Spacing
                # We only add a half-space if the NEXT line is NOT an indented bullet. This naturally glues bullets to their header while keeping standard effects separated.
                if i < len(processed_lines) - 1:
                    next_line = processed_lines[i + 1]
                    if not next_line.startswith('\t-'):
                        self.details_text.insert(tk.END, "\n", ("half_space", "section_bg"))
                else:
                    # Always append a half-space at the very end of the block
                    self.details_text.insert(tk.END, "\n", ("half_space", "section_bg"))

            # Apply the background color to the whole block
            end_idx = self.details_text.index(tk.INSERT)
            self.details_text.tag_add("section_bg", start_idx, end_idx)

        # 1. Mythic Effect Rendering (on top, directly above the regular item effect)
        mythic_fx_raw = data.get('MythicEffect Effects', '').strip()
        if mythic_fx_raw and mythic_fx_raw != "None":
            mythic_icon = "data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png"
            mythic_header_text = self.localization_map.get("-6914281733318516038", "Heroic Effect").upper()

            header_frame = tk.Frame(self.details_text, bg=BG_MAIN, width=790, height=25)
            header_frame.pack_propagate(False)

            img_m = self.get_icon_image(mythic_icon, (25, 25))
            if img_m:
                ph_m = ImageTk.PhotoImage(img_m)
                self.icon_cache[f"mythic_hdr_{len(self.icon_cache)}"] = ph_m
                tk.Label(header_frame, image=ph_m, bg=BG_MAIN).pack(side=tk.LEFT)

            tk.Label(header_frame, text=f" {mythic_header_text}", font=FONT_UI_BOLD, fg=FG_MAIN, bg=BG_MAIN).pack(side=tk.LEFT)

            # Force the frame's geometry to settle at its full fixed width before embedding it - otherwise Tk can embed it at a stale/smaller size (since nothing anchors the right edge like the Niche/Allocation row does),
            # leaving a sliver of the row underneath showing through with the wrong (shaded-panel) background color.
            header_frame.update_idletasks()

            gap_start = self.details_text.index(tk.INSERT)
            self.details_text.window_create(tk.END, window=header_frame)
            self.details_text.insert(tk.END, "\n")
            self.details_text.insert(tk.END, "\n", ("half_space",))
            mythic_gap_ranges.append((gap_start, self.details_text.index(tk.INSERT)))

            mythic_target_raw = data.get('MythicEffect Targets', '').strip()
            if mythic_target_raw and mythic_target_raw != "None":
                mt_groups = [g.strip() for g in mythic_target_raw.split('|') if g.strip()]
            else:
                # AreaBuff-backed Mythic effects have no explicit Targets (they apply island-wide by construction), but the "on Island:" label should still show on its own.
                mt_groups = []

            on_island_label = self.localization_map.get("-6914791532715520795", "on Island:")
            if on_island_label and not mt_groups:
                # Only capitalize when it opens the line (no target names before it).
                on_island_label = on_island_label[0].upper() + on_island_label[1:]

            # Target names carry region tags now, so the line can outgrow a non-fullscreen window - opt it into word wrap (widget itself is wrap=NONE).
            target_line_start = self.details_text.index("end-1c")
            for i, group in enumerate(mt_groups):
                p_name, sub_text = self.get_target_info(group)
                t_icon = self.get_target_icon(group)
                icon_tag = f"[SIMG:{t_icon}] " if t_icon else ""

                tag = f"myth_tg_{i}"
                active_style = "multiple_targets" if sub_text else "single_targets"

                self.insert_text_with_icons(self.details_text, icon_tag, (active_style, "section_bg"))
                self.insert_text_with_icons(self.details_text, p_name, (tag, active_style, "section_bg"))

                # Only bind tooltip if there is actual sub_text (i.e. it's an Asset Pool)
                if sub_text:
                    self.details_text.tag_bind(tag, "<Enter>", lambda e, s=sub_text: self.show_target_tooltip(e, s, pinned=False))
                    self.details_text.tag_bind(tag, "<Leave>", self.hide_target_tooltip)
                    self.details_text.tag_bind(tag, "<Button-1>", lambda e, s=sub_text: self.show_target_tooltip(e, s, pinned=True))
                    self.details_text.tag_bind(tag, "<Enter>", lambda e: self.details_text.config(cursor="hand2"), add="+")
                    self.details_text.tag_bind(tag, "<Leave>", lambda e: self.details_text.config(cursor="arrow"), add="+")
                else:
                    self.details_text.tag_bind(tag, "<Enter>", lambda e: self.hide_target_tooltip(e))

                if i < len(mt_groups) - 1:
                    self.details_text.insert(tk.END, ", ", ("single_targets", "section_bg"))

            label_line = f" {on_island_label}\n" if mt_groups else f"{on_island_label}\n"
            self.details_text.insert(tk.END, label_line, ("single_targets", "section_bg"))
            self.details_text.tag_add("wrap_word", target_line_start, "end-1c")
            self.details_text.insert(tk.END, "\n", ("half_space", "section_bg"))

            insert_effect_block(mythic_fx_raw)

            # Separator between the Mythic Effect and the regular item effect, on the plain BG_MAIN background so it visually breaks the shaded panel.
            gap_start = self.details_text.index(tk.INSERT)
            self.details_text.insert(tk.END, big_sep)
            mythic_gap_ranges.append((gap_start, self.details_text.index(tk.INSERT)))

        # 2. Target Rendering (Bold, Hover restricted to Villas)
        target_raw = data.get('Targets', '').strip()
        if target_raw and target_raw != "None":
            target_oid = "-6899655277052108454" if alloc_raw == "Villa" else "-6915573523070985148"
            target_label = self.localization_map.get(target_oid, "Influences").replace(":", "").strip()
            raw_groups = [g.strip() for g in target_raw.split('|') if g.strip()]

            if alloc_raw == "Villa":
                # VILLA: [Icons/Names] [Label]
                target_line_start = self.details_text.index("end-1c")
                for i, group in enumerate(raw_groups):
                    p_name, sub_text = self.get_target_info(group)
                    t_icon = self.get_target_icon(group)
                    icon_tag = f"[SIMG:{t_icon}] " if t_icon else ""

                    tag = f"tg_hv_{i}"
                    active_style = "multiple_targets" if sub_text else "single_targets"

                    self.insert_text_with_icons(self.details_text, icon_tag, (active_style, "section_bg"))
                    self.insert_text_with_icons(self.details_text, p_name, (tag, active_style, "section_bg"))

                    # Only bind tooltip if there is actual sub_text
                    if sub_text:
                        self.details_text.tag_bind(tag, "<Enter>", lambda e, s=sub_text: self.show_target_tooltip(e, s, pinned=False))
                        # Hover to hide (only if not pinned)
                        self.details_text.tag_bind(tag, "<Leave>", self.hide_target_tooltip)
                        # Click to pin
                        self.details_text.tag_bind(tag, "<Button-1>", lambda e, s=sub_text: self.show_target_tooltip(e, s, pinned=True))
                        self.details_text.tag_bind(tag, "<Enter>", lambda e: self.details_text.config(cursor="hand2"), add="+")
                        self.details_text.tag_bind(tag, "<Leave>", lambda e: self.details_text.config(cursor="arrow"), add="+")
                    else:
                        # Explicitly bind to hide tooltip to ensure no old tooltip persists
                        self.details_text.tag_bind(tag, "<Enter>", lambda e: self.hide_target_tooltip(e))

                    if i < len(raw_groups) - 1:
                        self.details_text.insert(tk.END, ", ", ("single_targets", "section_bg"))

                # "Residences in range:"
                self.details_text.insert(tk.END, f" {target_label}:\n", ("single_targets", "section_bg"))
                self.details_text.tag_add("wrap_word", target_line_start, "end-1c")

            else:
                # SHIP: [Label] [Icons/Names]
                target_line_start = self.details_text.index("end-1c")
                self.details_text.insert(tk.END, f"{target_label} ", ("single_targets", "section_bg"))
                for i, group in enumerate(raw_groups):
                    p_name, _ = self.get_target_info(group)

                    t_icon = self.get_target_icon(group, is_ship=True)
                    icon_tag = f"[SIMG:{t_icon}] " if t_icon else ""

                    tag = f"sh_hv_{i}"
                    # Clear potential old ship hover tags
                    self.details_text.tag_unbind(tag, "<Enter>")

                    self.insert_text_with_icons(self.details_text, icon_tag, ("single_targets", "section_bg"))
                    self.insert_text_with_icons(self.details_text, p_name, ("single_targets", "section_bg"))

                    if i < len(raw_groups) - 1:
                        self.details_text.insert(tk.END, ", ", ("single_targets", "section_bg"))

                self.details_text.insert(tk.END, ":\n", ("single_targets", "section_bg"))
                self.details_text.tag_add("wrap_word", target_line_start, "end-1c")

            self.details_text.insert(tk.END, "\n", ("half_space", "section_bg"))

        insert_effect_block(data.get('Buff Effects', ''))

        # 3. Effect Rendering (Second part of the merged box)
        eff_raw = data.get('Effects', '').strip()
        insert_effect_block(eff_raw)

        # --- CLOSE MERGED CONTAINER ---
        merged_end = self.details_text.index(tk.INSERT)
        self.details_text.tag_add("section_bg", merged_start, merged_end)
        for gap_start, gap_end in mythic_gap_ranges:
            self.details_text.tag_remove("section_bg", gap_start, gap_end)
        self.details_text.insert(tk.END, "\n") # Outer gap after the merged box

        # --- BOOST CONDITION Section ---
        boost_cond_raw = data.get('Boost Condition', '').strip()
        if boost_cond_raw and boost_cond_raw != "None":
            boost_hint_raw = data.get('Boost Hint', '').strip()
            localized_hint = self.localization_map.get(boost_hint_raw, boost_hint_raw)
            formatted_condition = self.resolve_boost_condition(boost_cond_raw)

            # 1. Resolve icon and localized label
            boost_icon, boost_label = self.resolve_loca_and_icon(BOOST_HEADER_ID, "Boost Requirements")

            # 2. Create a Frame for the Header to allow for the custom icon scale
            header_frame = tk.Frame(self.details_text, bg=BG_MAIN)

            if boost_icon:
                img_b = self.get_icon_image(boost_icon, (25, 25))  # Scaled up to 25x25
                if img_b:
                    ph_b = ImageTk.PhotoImage(img_b)
                    # Unique key for cache
                    self.icon_cache[f"boost_hdr_{len(self.icon_cache)}"] = ph_b
                    tk.Label(header_frame, image=ph_b, bg=BG_MAIN).pack(side=tk.LEFT)

            # Add the Header Text
            tk.Label(header_frame, text=f" {boost_label.upper()}", font=FONT_UI_BOLD, fg=FG_MAIN, bg=BG_MAIN).pack(side=tk.LEFT)

            # 3. Insert the Frame and then the standard text
            self.details_text.window_create(tk.END, window=header_frame)
            self.details_text.insert(tk.END, "\n")

            # Apply the boost_header tag style to the hint text (icons only render via insert_text_with_icons -- formatted_condition may embed [SIMG:...] tags now).
            # "wrap_word" keeps long resolved text (e.g. an expanded AssetPool member list) from running off the right edge of the widget (which is wrap=NONE overall).
            self.insert_text_with_icons(self.details_text, f"{localized_hint} ({formatted_condition})\n\n", ("wrap_word",))

            # 4. Process the effects
            s_b = data.get('BoostBuff Effects', '').strip()
            insert_effect_block(s_b)

        # --- PRICE Section ---
        is_meta = data.get('IsMetaItem') == '1'
        meta_text = self.localization_map.get("-6901699015838422825", "Meta Item").strip()

        # Resolve localized "Price" label (icon ignored here, currency_icon used instead)
        _, price_label = self.resolve_loca_and_icon(PRICE_LABEL_ID, "Price")

        if is_meta:
            pr_val = meta_text
            currency_icon = SOURCE_LABELS["HallofFame"][0]
            left_label = price_label
            left_icon = self.asset_guid_to_icon.get("107517", "")
        elif rarity_raw == "Unique":
            pr_val = self.localization_map.get(RARITY_LOCA_MAPPING.get("Unique", ""), "Unique")
            currency_icon = self.asset_guid_to_icon.get("29293", "")
            left_label = price_label
            left_icon = self.asset_guid_to_icon.get("107517", "")
        elif rarity_raw == "Mythic":
            pr_val = data.get('NeededPrestige', '0') or '0'
            currency_icon = "data/ui/fhd/base/icon_content/attributes/icon_2d_prestige.png"
            left_label = self.localization_map.get("-6911554866663245776", "Prestige").strip()
            left_icon = "data/ui/fhd/base/icon_content/generic/icon_2d_visitor_prestigious.png"
        elif is_obsidian_item:
            pr_val = data.get('ObsidianPrice', '0')
            currency_icon = self.asset_guid_to_icon.get("145102", "")
            left_label = self.localization_map.get("-6900979948556600852", "Obsidian Item").strip()
            left_icon = self.asset_guid_to_icon.get("107517", "")
        else:
            pr_val = data.get('Price', '0')
            currency_icon = self.asset_guid_to_icon.get("1010017", PRICE_LABEL_ID[0])
            left_label = price_label
            left_icon = self.asset_guid_to_icon.get("107517", "")

        self.details_text.insert(tk.END, big_sep)

        # Container frame
        price_row = tk.Frame(self.details_text, bg=BG_MAIN, width=790, height=25)
        price_row.pack_propagate(False)

        # LEFT SIDE: optional icon + label
        left_group = tk.Frame(price_row, bg=BG_MAIN)
        left_group.pack(side=tk.LEFT)

        if left_icon:
            img_l = self.get_icon_image(left_icon, (25, 25))
            if img_l:
                ph_l = ImageTk.PhotoImage(img_l)
                self.icon_cache[f"price_left_icon_{len(self.icon_cache)}"] = ph_l
                tk.Label(left_group, image=ph_l, bg=BG_MAIN).pack(side=tk.LEFT)

        tk.Label(left_group, text=f" {left_label.upper()}:", font=FONT_UI_BOLD, fg=FG_MAIN, bg=BG_MAIN).pack(side=tk.LEFT)

        # RIGHT SIDE: currency icon + value
        right_group = tk.Frame(price_row, bg=BG_MAIN)
        right_group.pack(side=tk.RIGHT)

        tk.Label(right_group, text=pr_val, font=FONT_UI_BOLD, fg=FG_MAIN, bg=BG_MAIN).pack(side=tk.RIGHT, padx=10)

        if currency_icon:
            img_p = self.get_icon_image(currency_icon, (25, 25))
            if img_p:
                ph_p = ImageTk.PhotoImage(img_p)
                self.icon_cache[f"price_icon_{len(self.icon_cache)}"] = ph_p
                tk.Label(right_group, image=ph_p, bg=BG_MAIN).pack(side=tk.LEFT)

        self.details_text.window_create(tk.END, window=price_row)
        self.details_text.insert(tk.END, "\n")
        self.details_text.insert(tk.END, big_sep)

        # --- ITEM SOURCE Rendering (category filter row + list of the selected category) ---
        source_raw = data.get('Source', '').strip()
        if source_raw and source_raw != "None":
            self.render_source_section(source_raw)

        for name in self.details_text.window_names():
            self.bind_wheel_passthrough(self.details_text.nametowidget(name))

        self.details_text.config(state=tk.DISABLED)

    # Source section: header (hover = icon legend), one button per source category, and the
    # entries of the selected category below. Must stay the last section of the details panel --
    # switching category re-renders everything from the "source_list_start" mark to the end.
    def render_source_section(self, source_raw):
        t = self.details_text
        t.tag_configure("source_header", font=FONT_UI_BOLD)
        t.tag_configure("source_gap", spacing1=5)
        t.tag_configure("source_gap_wide", spacing1=9)
        t.tag_configure("source_gold", foreground="#ffd700")
        t.tag_configure("source_research", foreground="#eba117")

        groups = self.resolve_source_groups(source_raw)
        if not groups:
            return

        # Only the icon + title carry the legend trigger: a tagged trailing newline would stretch
        # the hover area across the whole empty remainder of the line.
        title = self.localization_map.get("-6907963067247957273", "SOURCES").upper()
        header_icon = "data/ui/fhd/base/icon_content/generic/icon_2d_generic_reward.png"
        self.insert_text_with_icons(t, f"[SIMG:{header_icon}] {title}:", ("source_header", "section_bg", "source_legend_trigger"))
        t.insert(tk.END, "\n", ("source_header", "section_bg"))
        t.insert(tk.END, "\n", ("half_space", "section_bg"))
        # The category tabs make the icon legend optional: it only opens on a click on the header.
        t.tag_bind("source_legend_trigger", "<Enter>", lambda e: t.config(cursor="question_arrow"))
        t.tag_bind("source_legend_trigger", "<Leave>", lambda e: [t.config(cursor="xterm"), self._hide_source_legend(e)])
        t.tag_bind("source_legend_trigger", "<Button-1>", self._toggle_source_legend)

        # Keep the chosen category while browsing items, as long as the next item has it too.
        self._source_groups = {g["key"]: g for g in groups}
        if getattr(self, "selected_source_category", None) not in self._source_groups:
            self.selected_source_category = groups[0]["key"]

        row = tk.Frame(t, bg=BG_SECTION)
        self._source_buttons = {}
        for g in groups:
            btn = tk.Label(row, image=self.get_icon_photo(g["icon"], (28, 28)), compound=tk.LEFT,
                           font=FONT_SMALL, fg=FG_MAIN, bg=BG_SECTION, padx=6, pady=2,
                           cursor="hand2", highlightthickness=1)
            btn.pack(side=tk.LEFT, padx=(0, 6))
            btn.bind("<Button-1>", lambda e, k=g["key"]: self._select_source_category(k))
            btn.bind("<Enter>", lambda e, k=g["key"]: k != self.selected_source_category and e.widget.config(bg=SOURCE_BTN_HOVER_BG))
            btn.bind("<Leave>", lambda e: self._style_source_buttons())
            self._source_buttons[g["key"]] = btn
        # Style before embedding so the row already has its final size when the text lays out the line.
        self._style_source_buttons()
        t.window_create(tk.END, window=row)
        t.insert(tk.END, "\n", ("section_bg",))

        t.mark_set("source_list_start", "end-1c")
        t.mark_gravity("source_list_start", tk.LEFT)
        self._render_source_list()

    def _toggle_source_legend(self, event):
        if getattr(self, "_source_legend_open", False):
            self._hide_source_legend(event)
        else:
            self.show_source_legend(event)
            self._source_legend_open = True
        return "break"

    def _hide_source_legend(self, event=None):
        if getattr(self, "_source_legend_open", False):
            self._source_legend_open = False
            self.hide_target_tooltip(event)

    # Type-ahead for the (readonly) filter dropdowns: pressing letters jumps to the next entry starting with them.
    # Works on the closed combobox (sets the value) and inside the opened list (moves the highlight).
    # =====================================================================================
    # VERSION COMPARE - what changed on an item between two game versions
    # =====================================================================================

    # Item rows, asset index and loca (current language) of one game version's data package, cached per (version, language).
    def load_version_package(self, version):
        cache = self.__dict__.setdefault("_version_pkg_cache", {})
        key = (str(version), self.current_language)
        if key in cache:
            return cache[key]
        for old_key in [k for k in cache if k[1] != self.current_language]:
            del cache[old_key]  # language switched: packages in the old language are dead weight
        base = os.path.join(VERSIONS_DIR, str(version))
        pkg = {"version": str(version), "items": {}, "index": {}, "loca": {},
               "name_cache": {}, "variants": None, "variants_for": None}
        try:
            with open(os.path.join(base, "items.csv"), encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    guid = (row.get("GUID") or "").strip()
                    if guid:
                        pkg["items"][guid] = row
        except Exception as e:
            print(f"Compare: items of {version} not loaded: {e}")
        for rel, target in (("assets_index.json", "index"), (os.path.join("loca", f"{self.current_language}.json"), "loca")):
            try:
                with open(os.path.join(base, rel), encoding="utf-8") as f:
                    pkg[target] = json.load(f)
            except Exception as e:
                print(f"Compare: {rel} of {version} not loaded: {e}")
        cache[key] = pkg
        return pkg

    # Temporarily point every name/icon lookup at another game version's data, so the existing resolvers
    # (names, targets, effects, sources, conditions) render that version's values. No-op for the loaded version.
    @contextlib.contextmanager
    def version_lookups(self, pkg):
        if pkg["version"] == str(self.current_game_version):
            yield
            return
        idx = pkg["index"]
        swap = {
            "asset_guid_to_loca_id": idx.get("loca", {}),
            "asset_guid_to_icon": idx.get("icon", {}),
            "inheritance_lookup": idx.get("base", {}),
            "asset_associated_region": idx.get("region", {}),
            "asset_farm_terrain": idx.get("farm", {}),
            "asset_pool_first_item": idx.get("first", {}),
            "asset_pool_members": idx.get("members", {}),
            "localization_map": pkg["loca"],
            "name_resolution_cache": pkg["name_cache"],
            "_building_variants": pkg["variants"],
            "_building_variants_for": pkg["variants_for"],
        }
        saved = {k: getattr(self, k, None) for k in swap}
        for k, v in swap.items():
            setattr(self, k, v)
        try:
            yield
        finally:
            pkg["variants"] = getattr(self, "_building_variants", None)
            pkg["variants_for"] = getattr(self, "_building_variants_for", None)
            for k, v in saved.items():
                setattr(self, k, v)

    @staticmethod
    def _cmp_value(row, col):
        v = (row.get(col) or "").strip() if row else ""
        return "" if v == "None" else v

    # A list field split into {entry key: raw entry}. Entries with the same key in both versions are compared
    # with each other (e.g. "ProductivityUpgrade: +50%" vs "+75%"); targets are compared building by building.
    @staticmethod
    def _cmp_entries(kind, raw):
        out = {}
        if not raw:
            return out
        if kind == "targets":
            for group in raw.split("|"):
                members = group.split(":", 1)[1] if ":" in group else group
                for m in members.split(";"):
                    m = m.strip()
                    if m:
                        out.setdefault(m, m)
        elif kind == "effects":
            sep = "|" if "|" in raw else ","  # same split as the details panel
            for entry in raw.split(sep):
                entry = entry.strip()
                if not entry:
                    continue
                base_key = entry.rsplit(":", 1)[0].strip() if ":" in entry else entry
                key, n = base_key, 2
                while key in out:
                    key, n = f"{base_key}#{n}", n + 1
                out[key] = entry
        elif kind == "sources":
            for part in raw.split("|"):
                part = part.strip()
                if not part:
                    continue
                m = re.match(r"(\d+)\s*\[", part)  # reward pools: same pool with another drop chance = changed entry
                out.setdefault(m.group(1) if m else part, part)
        return out

    def _cmp_field_changed(self, col, kind, row_a, row_b, pkg_a, pkg_b):
        va, vb = self._cmp_value(row_a, col), self._cmp_value(row_b, col)
        if kind == "loca":  # compare the text, not the loca id
            return pkg_a["loca"].get(va, va) != pkg_b["loca"].get(vb, vb)
        if kind in COMPARE_LIST_KINDS:
            return self._cmp_entries(kind, va) != self._cmp_entries(kind, vb)
        if kind == "flag":
            return (va == "1") != (vb == "1")
        return va != vb

    def _cmp_changed_fields(self, guid, pkg_a, pkg_b):
        row_a, row_b = pkg_a["items"].get(guid, {}), pkg_b["items"].get(guid, {})
        return [col for col, _, kind in COMPARE_FIELDS if self._cmp_field_changed(col, kind, row_a, row_b, pkg_a, pkg_b)]

    # Display lines (may carry [SIMG:] icon tags and \t value columns) of one field value / list entry,
    # rendered with whatever version's lookups are active.
    def _cmp_render(self, kind, value):
        if kind == "origin":
            dlc_key = ORIGIN_TO_DLC_KEY.get(value, "base")
            icon, text = self.resolve_loca_and_icon(DLC_ICONS.get(dlc_key, DLC_ICONS["base"]), value or "Base Game")
            return [f"[SIMG:{icon}] {text}" if icon else text]
        if not value:
            return []
        if kind == "loca":
            return [self.localization_map.get(value, value).strip()]
        if kind == "rarity":
            oid = RARITY_LOCA_MAPPING.get(value)
            return [self.localization_map.get(oid, value) if oid else value]
        if kind in ("slot", "niche"):
            mapping = SLOT_LOCA_MAPPING if kind == "slot" else NICHE_LOCA_MAPPING
            icon, text = self.resolve_loca_and_icon(mapping.get(value), value)
            return [f"[SIMG:{icon}] {text}" if icon else text]
        if kind == "icon":
            file_name = value.replace("\\", "/").rsplit("/", 1)[-1]
            return [f"[SIMG:{value}] {file_name}"]
        if kind == "flag":
            return ["Yes" if value == "1" else "No"]
        if kind == "condition":
            return [self.resolve_boost_condition(value)]
        if kind == "targets":
            name, _ = self.get_target_info(value)
            icon = self.get_target_icon(value)
            return [f"[SIMG:{icon}] {name}" if icon else name]
        if kind == "effects":
            lines = []
            for line in (self.resolve_effect_text(value) or value).split("\n"):
                if not line.strip() or line == "None":
                    continue
                if "\t" not in line:  # same right-aligned value column as the details panel
                    parts = line.rsplit(" ", 1)
                    if len(parts) == 2 and any(c.isdigit() for c in parts[1]) and not parts[1].endswith("]"):
                        line = f"{parts[0]}\t{parts[1]}"
                lines.append(line)
            return lines
        if kind == "sources":
            return (self.resolve_source(value) or [value])[:1]
        return [value]

    # {column: lines} for single-value fields, {column: {entry key: lines}} for list fields - rendered with pkg's data.
    def _cmp_render_row(self, pkg, row):
        out = {}
        if not row:
            return out
        with self.version_lookups(pkg):
            for col, _, kind in COMPARE_FIELDS:
                val = self._cmp_value(row, col)
                is_list = kind in COMPARE_LIST_KINDS
                try:
                    if is_list:
                        out[col] = {k: self._cmp_render(kind, e) for k, e in self._cmp_entries(kind, val).items()}
                    else:
                        out[col] = self._cmp_render(kind, val)
                except Exception as e:
                    print(f"Compare: could not render {col} of {pkg['version']}: {e}")
                    out[col] = {k: [e_raw] for k, e_raw in self._cmp_entries(kind, val).items()} if is_list else ([val] if val else [])
        return out

    def open_compare_window(self, guid=None):
        if len(self.available_versions) < 2:
            return
        if guid is None and hasattr(self, "tree"):
            sel = self.tree.selection()
            guid = sel[0] if sel else None

        win = getattr(self, "compare_win", None)
        if win is not None and win.winfo_exists():
            win.deiconify()
            win.lift()
            win.focus_force()
            if guid:
                self._cmp_show_item(guid)
            return

        self._cmp_guid = guid
        self._cmp_rendered_key = None
        self._cmp_rows = []

        win = tk.Toplevel(self.root)
        self.compare_win = win
        win.title("Compare Game Versions")
        win.configure(bg=BG_MAIN)
        self.root.update_idletasks()
        w_w, w_h = 1280, 820
        x = self.root.winfo_x() + max(0, (self.root.winfo_width() - w_w) // 2)
        y = self.root.winfo_y() + max(0, (self.root.winfo_height() - w_h) // 2)
        win.geometry(f"{w_w}x{w_h}+{x}+{y}")
        win.minsize(900, 500)
        if platform.system() == "Windows":
            try:
                win.iconbitmap(resource_path("data/ui/anno117_item_inspector.ico"))
            except Exception:
                pass
        win.protocol("WM_DELETE_WINDOW", self._cmp_close)

        # --- Row 1: version A -> version B ---
        bar = tk.Frame(win, bg=BG_MAIN, padx=10, pady=8)
        bar.pack(side=tk.TOP, fill=tk.X)
        displays = [self.version_display(v) for v in reversed(self.available_versions)]  # newest first, like the main dropdown
        self._cmp_display_to_id = {self.version_display(v): str(v) for v in self.available_versions}
        versions = [str(v) for v in self.available_versions]
        cur = str(self.current_game_version)
        i = versions.index(cur) if cur in versions else len(versions) - 1
        # Default: the loaded version against the one before it
        a, b = (versions[i - 1], versions[i]) if i > 0 else (versions[0], versions[1])

        tk.Label(bar, text="Compare:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 4))
        self._cmp_a_var = tk.StringVar(value=self.version_display(a))
        ttk.Combobox(bar, textvariable=self._cmp_a_var, values=displays, state="readonly", width=12).pack(side=tk.LEFT)
        tk.Label(bar, text="→", bg=BG_MAIN, fg=FG_MAIN, font=FONT_UI_BOLD).pack(side=tk.LEFT, padx=6)
        self._cmp_b_var = tk.StringVar(value=self.version_display(b))
        ttk.Combobox(bar, textvariable=self._cmp_b_var, values=displays, state="readonly", width=12).pack(side=tk.LEFT)
        tk.Button(bar, text="Swap", command=self._cmp_swap, bg=BG_SECTION, fg=FG_MAIN, cursor="hand2").pack(side=tk.LEFT, padx=8)
        self._cmp_summary = tk.Label(bar, text="", bg=BG_MAIN, fg=FG_DIM, font=FONT_BODY)
        self._cmp_summary.pack(side=tk.LEFT, padx=10)

        # --- Row 2: list filters ---
        bar2 = tk.Frame(win, bg=BG_MAIN, padx=10)
        bar2.pack(side=tk.TOP, fill=tk.X, pady=(0, 8))
        tk.Label(bar2, text="Search:", bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY).pack(side=tk.LEFT, padx=(0, 4))
        self._cmp_search_var = tk.StringVar()
        tk.Entry(bar2, textvariable=self._cmp_search_var, width=30).pack(side=tk.LEFT)
        check_opts = dict(bg=BG_MAIN, fg=FG_MAIN, selectcolor=BG_SECTION, activebackground=BG_MAIN,
                          activeforeground=FG_MAIN, font=FONT_BODY, cursor="hand2", highlightthickness=0)
        self._cmp_changed_only_var = tk.BooleanVar(value=True)
        tk.Checkbutton(bar2, text="Changed items only", variable=self._cmp_changed_only_var,
                       command=self._cmp_fill_list, **check_opts).pack(side=tk.LEFT, padx=(15, 5))
        self._cmp_show_same_var = tk.BooleanVar(value=False)
        tk.Checkbutton(bar2, text="Show unchanged fields", variable=self._cmp_show_same_var,
                       command=self._cmp_render_detail, **check_opts).pack(side=tk.LEFT, padx=5)
        legend = tk.Frame(bar2, bg=BG_MAIN)
        legend.pack(side=tk.RIGHT)
        for text, fg in (("New", CMP_ADD_FG), ("Removed", CMP_DEL_FG), ("Changed", CMP_CHANGED_FG)):
            tk.Label(legend, text=f"■ {text}", bg=BG_MAIN, fg=fg, font=FONT_SMALL).pack(side=tk.LEFT, padx=5)

        tk.Frame(win, bg="#444444", height=1).pack(side=tk.TOP, fill=tk.X)

        # --- Body: item list | diff of the selected item ---
        body = tk.PanedWindow(win, orient=tk.HORIZONTAL, bg=BG_MAIN, sashwidth=4, borderwidth=0)
        body.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(body, bg=BG_MAIN)
        style = ttk.Style()
        style.configure("Compare.Treeview", background=BG_MAIN, foreground=FG_MAIN, fieldbackground=BG_MAIN,
                        font=FONT_SMALL, rowheight=28, borderwidth=0)
        style.configure("Compare.Treeview.Heading", background=BG_SECTION, foreground=FG_MAIN, font=FONT_UI_BOLD, borderwidth=1)
        style.map("Compare.Treeview", background=[("selected", BG_SECTION)])
        l_scroll = tk.Scrollbar(left, bg=BG_MAIN, activebackground=BG_SECTION, troughcolor=BG_MAIN)
        l_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        tree = ttk.Treeview(left, columns=("Name", "Status"), show="headings", style="Compare.Treeview",
                            selectmode="browse", yscrollcommand=l_scroll.set)
        tree.heading("Name", text="Item Name", anchor="w")
        tree.heading("Status", text="Change")
        tree.column("Name", width=290, anchor="w", stretch=tk.YES)
        tree.column("Status", width=120, anchor="center", stretch=tk.NO)
        tree.tag_configure("new", foreground=CMP_ADD_FG)
        tree.tag_configure("removed", foreground=CMP_DEL_FG)
        tree.tag_configure("changed", foreground=CMP_CHANGED_FG)
        tree.tag_configure("same", foreground=FG_DIM)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        l_scroll.config(command=tree.yview)
        tree.bind("<<TreeviewSelect>>", self._cmp_on_select)
        self._cmp_tree = tree

        right = tk.Frame(body, bg=BG_MAIN)
        r_scroll = tk.Scrollbar(right, bg=BG_MAIN, activebackground=BG_SECTION, troughcolor=BG_MAIN, bd=0, highlightthickness=0)
        r_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        t = tk.Text(right, bg=BG_MAIN, fg=FG_MAIN, font=FONT_BODY, wrap=tk.NONE, padx=15, pady=10, borderwidth=0,
                    insertbackground=FG_MAIN, insertofftime=0, yscrollcommand=r_scroll.set, state=tk.DISABLED)
        t.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        r_scroll.config(command=t.yview)
        t.tag_configure("cmp_title", font=FONT_TITLE)
        t.tag_configure("cmp_dim", font=FONT_SMALL, foreground=FG_DIM)
        t.tag_configure("cmp_status", font=FONT_UI_BOLD)
        t.tag_configure("cmp_header", font=FONT_UI_BOLD, foreground=FG_MAIN, background=BG_SECTION, spacing1=4, spacing3=4)
        t.tag_configure("cmp_line", font=FONT_BODY, spacing1=2)
        t.tag_configure("cmp_ind", font=FONT_BODY, spacing1=2)
        t.tag_configure("cmp_wrap", wrap=tk.WORD, lmargin2=28)
        t.tag_configure("cmp_add", foreground=CMP_ADD_FG, background=CMP_ADD_BG)
        t.tag_configure("cmp_del", foreground=CMP_DEL_FG, background=CMP_DEL_BG)
        t.tag_configure("cmp_same", foreground=FG_DIM)
        t.tag_configure("cmp_gap", font=FONT_HALF_SPACE)
        # Effect values are right-aligned at the panel's right edge, which moves with the window size
        def retab(event):
            right_edge = max(300, event.width - 2 * 15 - 20)
            t.tag_configure("cmp_line", tabs=(right_edge, "right"))
            t.tag_configure("cmp_ind", tabs=(50, "left", right_edge, "right"))
        t.bind("<Configure>", retab)
        self._cmp_text = t

        body.add(left, width=440, minsize=300)
        body.add(right, minsize=450, stretch="always")

        self._cmp_a_var.trace("w", lambda *args: self._cmp_reload())
        self._cmp_b_var.trace("w", lambda *args: self._cmp_reload())
        self._cmp_search_var.trace("w", lambda *args: self._cmp_fill_list())

        self._cmp_reload()

    def _cmp_close(self):
        win = getattr(self, "compare_win", None)
        self.compare_win = None
        if win is not None:
            win.destroy()

    def _cmp_swap(self):
        a, b = self._cmp_a_var.get(), self._cmp_b_var.get()
        self._cmp_suppress_reload = True
        self._cmp_a_var.set(b)
        self._cmp_suppress_reload = False
        self._cmp_b_var.set(a)

    def _cmp_versions(self):
        return self._cmp_display_to_id.get(self._cmp_a_var.get()), self._cmp_display_to_id.get(self._cmp_b_var.get())

    # (Re)load both versions and rebuild the change list
    def _cmp_reload(self):
        win = getattr(self, "compare_win", None)
        if win is None or getattr(self, "_cmp_suppress_reload", False):
            return
        a, b = self._cmp_versions()
        if not a or not b:
            return
        # The display names carry "(latest)" - refresh the mapping in case the manifest changed
        self._cmp_display_to_id = {self.version_display(v): str(v) for v in self.available_versions}
        win.config(cursor="watch")
        win.update_idletasks()
        try:
            pkg_a, pkg_b = self.load_version_package(a), self.load_version_package(b)
            self._cmp_pkg_a, self._cmp_pkg_b = pkg_a, pkg_b
            items_a, items_b = pkg_a["items"], pkg_b["items"]
            names = {}
            with self.version_lookups(pkg_b):
                for guid in items_b:
                    names[guid] = self.get_resolved_name(guid)
            with self.version_lookups(pkg_a):
                for guid in items_a:
                    if guid not in names:
                        names[guid] = self.get_resolved_name(guid)
            rows = []
            counts = {"new": 0, "removed": 0, "changed": 0}
            for guid in set(items_a) | set(items_b):
                row_a, row_b = items_a.get(guid), items_b.get(guid)
                # Like the main list: items without any source aren't obtainable and aren't shown
                if not (self._cmp_value(row_a, "Source") or self._cmp_value(row_b, "Source")):
                    continue
                if row_a is None:
                    status, text = "new", "New"
                elif row_b is None:
                    status, text = "removed", "Removed"
                else:
                    n = len(self._cmp_changed_fields(guid, pkg_a, pkg_b))
                    status, text = ("changed", f"Changed ({n})") if n else ("same", "Unchanged")
                if status in counts:
                    counts[status] += 1
                rows.append((guid, names.get(guid, guid), status, text))
            rows.sort(key=lambda r: (CMP_STATUS_ORDER[r[2]], fold(r[1]), r[0]))
            self._cmp_rows = rows
            if a == b:
                summary = "Select two different game versions"
            else:
                summary = f"{a} → {b}:   {counts['new']} new  ·  {counts['removed']} removed  ·  {counts['changed']} changed"
            self._cmp_summary.config(text=summary)
        finally:
            win.config(cursor="")
        self._cmp_rendered_key = None
        self._cmp_fill_list()
        self._cmp_render_detail()

    def _cmp_fill_list(self):
        tree = self._cmp_tree
        query = fold(self._cmp_search_var.get().strip())
        changed_only = self._cmp_changed_only_var.get()
        tree.delete(*tree.get_children())
        for guid, name, status, text in self._cmp_rows:
            if changed_only and status == "same" and guid != self._cmp_guid:
                continue
            if query and query not in fold(name) and query not in guid:
                continue
            tree.insert("", tk.END, iid=guid, values=(name, text), tags=(status,))
        if self._cmp_guid and tree.exists(self._cmp_guid):
            tree.selection_set(self._cmp_guid)
            tree.see(self._cmp_guid)

    def _cmp_on_select(self, event=None):
        sel = self._cmp_tree.selection()
        if sel:
            self._cmp_guid = sel[0]
            self._cmp_render_detail()

    # Show an item (e.g. the one selected in the main list) - added to the list even when it is unchanged
    def _cmp_show_item(self, guid):
        if getattr(self, "compare_win", None) is None or guid == self._cmp_guid:
            return
        self._cmp_guid = guid
        tree = self._cmp_tree
        if not tree.exists(guid):
            self._cmp_fill_list()
        if tree.exists(guid):
            tree.selection_set(guid)
            tree.see(guid)
        self._cmp_render_detail()

    def _cmp_insert_lines(self, lines, style, wrap):
        sign = {"add": "+", "del": "−", "same": " "}[style]
        for line in lines:
            layout = "cmp_ind" if line.startswith("\t-") else "cmp_line"
            tags = (layout, f"cmp_{style}") + (("cmp_wrap",) if wrap else ())
            self.insert_text_with_icons(self._cmp_text, f"{sign} {line}\n", tags)

    def _cmp_render_detail(self):
        if getattr(self, "compare_win", None) is None:
            return
        a, b = self._cmp_versions()
        guid = self._cmp_guid
        show_same = self._cmp_show_same_var.get()
        key = (guid, a, b, show_same, self.current_language)
        if key == self._cmp_rendered_key:
            return
        self._cmp_rendered_key = key

        t = self._cmp_text
        t.config(state=tk.NORMAL)
        t.delete("1.0", tk.END)
        try:
            pkg_a, pkg_b = self._cmp_pkg_a, self._cmp_pkg_b
            if not guid:
                t.insert(tk.END, "Select an item on the left to see what changed between the two game versions.", "cmp_dim")
                return
            row_a, row_b = pkg_a["items"].get(guid), pkg_b["items"].get(guid)
            if row_a is None and row_b is None:
                t.insert(tk.END, f"Item {guid} exists in neither version.", "cmp_dim")
                return

            # --- Header: icon, name, GUID, overall status ---
            ref_pkg, ref_row = (pkg_b, row_b) if row_b is not None else (pkg_a, row_a)
            with self.version_lookups(ref_pkg):
                name = self.get_resolved_name(guid)
            icon = (ref_row.get("Icon") or "").strip()
            if icon:
                self.insert_text_with_icons(t, f"[IMG:{icon}] ", ("cmp_title",))
            t.insert(tk.END, f"{name}\n", "cmp_title")
            t.insert(tk.END, f"GUID {guid}\n", "cmp_dim")
            if row_a is None:
                t.insert(tk.END, f"New in {b} - not in {a}\n", ("cmp_status", "cmp_add"))
            elif row_b is None:
                t.insert(tk.END, f"Not in {b} - only in {a}\n", ("cmp_status", "cmp_del"))
            else:
                n = len(self._cmp_changed_fields(guid, pkg_a, pkg_b))
                if n:
                    t.insert(tk.END, f"{n} changed field{'s' if n != 1 else ''} from {a} to {b}\n", "cmp_status")
                else:
                    t.insert(tk.END, f"No changes between {a} and {b}\n", ("cmp_status", "cmp_same"))
            t.insert(tk.END, f"− {a}", ("cmp_dim", "cmp_del"))
            t.insert(tk.END, "    ", "cmp_dim")
            t.insert(tk.END, f"+ {b}", ("cmp_dim", "cmp_add"))
            t.insert(tk.END, "\n\n", "cmp_dim")

            render_a = self._cmp_render_row(pkg_a, row_a)
            render_b = self._cmp_render_row(pkg_b, row_b)

            # --- One block per field ---
            for col, label, kind in COMPARE_FIELDS:
                changed = self._cmp_field_changed(col, kind, row_a or {}, row_b or {}, pkg_a, pkg_b)
                if not changed and not show_same:
                    continue
                wrap = kind != "effects"
                if kind in COMPARE_LIST_KINDS:
                    raw_a = self._cmp_entries(kind, self._cmp_value(row_a, col))
                    raw_b = self._cmp_entries(kind, self._cmp_value(row_b, col))
                    if not raw_a and not raw_b:
                        continue
                    lines_a, lines_b = render_a.get(col, {}), render_b.get(col, {})
                    t.insert(tk.END, f" {label}\n", "cmp_header")
                    same = 0
                    for k in list(raw_b) + [k for k in raw_a if k not in raw_b]:
                        if k in raw_a and k in raw_b and raw_a[k] == raw_b[k]:
                            same += 1
                            if show_same:
                                self._cmp_insert_lines(lines_b.get(k, []), "same", wrap)
                            continue
                        if k in raw_a:
                            self._cmp_insert_lines(lines_a.get(k, []), "del", wrap)
                        if k in raw_b:
                            self._cmp_insert_lines(lines_b.get(k, []), "add", wrap)
                    if same and not show_same:
                        t.insert(tk.END, f"   + {same} unchanged entr{'y' if same == 1 else 'ies'}\n", "cmp_dim")
                else:
                    lines_a, lines_b = render_a.get(col, []), render_b.get(col, [])
                    if not lines_a and not lines_b:
                        continue
                    t.insert(tk.END, f" {label}\n", "cmp_header")
                    if changed:
                        self._cmp_insert_lines(lines_a or ["—"], "del", wrap)
                        self._cmp_insert_lines(lines_b or ["—"], "add", wrap)
                    else:
                        self._cmp_insert_lines(lines_b or lines_a, "same", wrap)
                t.insert(tk.END, "\n", "cmp_gap")
        except Exception:
            import traceback
            traceback.print_exc()
        finally:
            t.config(state=tk.DISABLED)
            t.yview_moveto(0)

    def _install_dropdown_typeahead(self):
        self._ta_buffer = ""
        self._ta_after = None

        def next_index(values, current):
            buf = self._ta_buffer.casefold()
            n = len(values)
            if n == 0:
                return None
            # Same letter pressed repeatedly -> cycle through entries starting with that letter
            cycling = len(set(buf)) == 1 and len(buf) > 1
            needle = buf[0] if cycling else buf
            start = current + 1 if (cycling or len(buf) == 1) else max(current, 0)
            for off in range(n):
                i = (start + off) % n
                if str(values[i]).casefold().startswith(needle):
                    return i
            return None

        def collect(char):
            if self._ta_after:
                self.root.after_cancel(self._ta_after)
            self._ta_buffer += char
            self._ta_after = self.root.after(900, lambda: setattr(self, "_ta_buffer", ""))

        def on_closed(event):
            w = event.widget
            if len(event.char) != 1 or not event.char.isprintable() or event.char == " ":
                return
            values = list(w.cget("values"))
            collect(event.char)
            idx = next_index(values, w.current())
            if idx is not None:
                w.current(idx)
                w.event_generate("<<ComboboxSelected>>")
            return "break"

        def on_open(event):
            lb = str(event.widget)  # popdown listbox is a Tcl-created widget, so drive it via tk.call
            if len(event.char) != 1 or not event.char.isprintable() or event.char == " ":
                return
            call = self.root.tk.call
            values = [str(v) for v in self.root.tk.splitlist(call(lb, "get", 0, "end"))]
            collect(event.char)
            sel = self.root.tk.splitlist(call(lb, "curselection"))
            idx = next_index(values, int(sel[0]) if sel else -1)
            if idx is not None:
                call(lb, "selection", "clear", 0, "end")
                call(lb, "selection", "set", idx)
                call(lb, "activate", idx)
                call(lb, "see", idx)
            return "break"

        self.root.bind_class("TCombobox", "<KeyPress>", on_closed, add="+")
        self.root.bind_class("ComboboxListbox", "<KeyPress>", on_open, add="+")

    # Embedded widgets (section header rows, price row, source tabs) swallow the mouse wheel --
    # hand it back to the details text so the panel scrolls wherever the cursor is.
    def bind_wheel_passthrough(self, widget):
        # Windows/macOS send <MouseWheel>; X11 (Linux) sends Button-4/5 instead.
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            widget.bind(sequence, self._forward_details_wheel, add="+")
        for child in widget.winfo_children():
            self.bind_wheel_passthrough(child)

    def _forward_details_wheel(self, event):
        if event.num == 4:
            self.details_text.yview_scroll(-4, "units")
        elif event.num == 5:
            self.details_text.yview_scroll(4, "units")
        else:
            self.details_text.event_generate("<MouseWheel>", delta=event.delta)
        return "break"

    # The selected tab expands to show its category title; the others show only icon + count.
    def _style_source_buttons(self):
        for key, btn in self._source_buttons.items():
            group = self._source_groups[key]
            count = f" ({group['count']})" if group["count"] > 1 else ""
            if key == self.selected_source_category:
                btn.config(text=f" {group['label']}{count}", bg=SOURCE_BTN_SELECTED_BG,
                           highlightbackground="#ffd700", highlightcolor="#ffd700")
            else:
                btn.config(text=f" {group['count']}" if group["count"] > 1 else "", bg=BG_SECTION,
                           highlightbackground="#ffffff", highlightcolor="#ffffff")

    def _select_source_category(self, key):
        if key == self.selected_source_category:
            return
        self.selected_source_category = key
        self._style_source_buttons()
        self.details_text.config(state=tk.NORMAL)
        self._render_source_list()
        self.details_text.config(state=tk.DISABLED)

    def _render_source_list(self):
        t = self.details_text
        group = self._source_groups.get(self.selected_source_category)
        # Up to end-1c: a range reaching "end" makes Tk delete the newline before it instead, which
        # would swallow the tab row's line break and glue the list onto the tabs.
        t.delete("source_list_start", "end-1c")
        if group is None:
            return

        # Gold marks the best chance within the category (on a contract line only the matching
        # difficulty); research pools keep their own colour.
        plain = ("source_line_split", "section_bg")
        gold = ("source_gold",) + plain
        is_research = group["icon"] in SOURCE_RESEARCH_ICONS
        top = max((e["pct"] for e in group["entries"]), default=0)

        def region_name(region):
            return self.localization_map.get(REGION_TAGS[region][1], region).strip()

        # Each line is a list of (text, tags) pieces.
        def line_pieces(entry):
            base = ("source_research",) + plain if is_research else plain

            def chance_tags(pct):
                return gold if not is_research and top > 0 and pct == top else base

            parts = sorted(entry["parts"], key=lambda p: (REGION_ORDER.index(p[4]), p[3]))
            if not parts:
                return [(f"- {entry['text']}", base)]
            regions = list(dict.fromkeys(p[4] for p in parts))

            # One region: Latium is the untagged default, any other gets the "(Aegyptus)" tag like targets do.
            if len(regions) == 1:
                suffix = "" if regions[0] == "Roman" else f" ({region_name(regions[0])})"
                if len(parts) == 1 and parts[0][0] is None:
                    return [(f"- {entry['text']}{suffix} [{parts[0][1]}]", chance_tags(parts[0][2]))]
                pieces = [(f"- {entry['text']}{suffix} –", base)]
                for i, (label, percent, pct, _, _) in enumerate(parts):
                    pieces.append((" " if i == 0 else " · ", base))
                    pieces.append((f"{label} {percent}", chance_tags(pct)))
                return pieces

            # Several regions: list the source once, each region's chances behind its region icon.
            pieces = [(f"- {entry['text']} –", base)]
            for i, (label, percent, pct, _, region) in enumerate(parts):
                pieces.append((" " if i == 0 else " · ", base))
                if i == 0 or region != parts[i - 1][4]:
                    icon = REGION_TAGS[region][0]
                    pieces.append((f"[SIMG:{icon}] " if self.get_icon_photo(icon) else f"{region_name(region)}: ", base))
                pieces.append((f"{label} {percent}" if label else percent, chance_tags(pct)))
            return pieces

        lines = [line_pieces(e) for e in group["entries"]]

        # Two columns only when both actually fit next to each other; otherwise one column, so
        # nothing ever gets pushed past the panel edge.
        font_obj = tkfont.Font(font=FONT_SMALL)

        def line_width(pieces):
            return self.measure_icon_text_width("".join(text for text, _ in pieces), font_obj)

        width = t.winfo_width()
        available = width - 2 * int(t.cget("padx")) - 20 if width > 1 else 790
        mid = (len(lines) + 1) // 2
        left, right = lines[:mid], lines[mid:]
        left_w = max((line_width(p) for p in left), default=0)
        right_w = max((line_width(p) for p in right), default=0)
        gap = 40
        if len(lines) >= 4 and left_w + gap + right_w <= available:
            t.tag_configure("source_line_split", font=FONT_SMALL, tabs=(str(left_w + gap), "left"))
            rows = [(left[i], right[i] if i < len(right) else None) for i in range(mid)]
        else:
            t.tag_configure("source_line_split", font=FONT_SMALL, tabs=())
            rows = [(line, None) for line in lines]

        for l_line, r_line in rows:
            for text, tags in l_line:
                self.insert_text_with_icons(t, text, tags)
            if r_line:
                t.insert(tk.END, "\t", plain)
                for text, tags in r_line:
                    self.insert_text_with_icons(t, text, tags)
            t.insert(tk.END, "\n", ("section_bg",))

        # Gap under the tab row: spacing above the first row rather than a spacer line (whose height would
        # depend on a font). Portrait rows are taller and already bring their own air, text/glyph rows need more.
        if rows:
            first_row = rows[0][0] + (rows[0][1] or [])
            has_portrait = any("[IMG:" in text for text, _ in first_row)
            t.tag_add("source_gap" if has_portrait else "source_gap_wide", "source_list_start")

if __name__ == "__main__":
    root = tk.Tk()
    app = ItemBrowserApp(root)
    root.mainloop()