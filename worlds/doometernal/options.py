from dataclasses import dataclass
from typing import ClassVar

from Options import (
    Accessibility as APAccessibility,
)
from Options import (
    Choice,
    DeathLinkMixin,
    NamedRange,
    OptionDict,
    OptionError,
    OptionGroup,
    OptionSet,
    PerGameCommonOptions,
    Range,
    StartInventoryPool,
    Toggle,
)
from Options import (
    DeathLink as APDeathLink,
)
from Options import (
    ProgressionBalancing as APProgressionBalancing,
)
from Options import (
    StartInventory as APStartInventory,
)

from .enemy_options import SPECIES_IDS
from .generated_content import CAMPAIGN_STAGES
from .items import FILLER_WEIGHT_NAMES, POOL_ITEM_LIMITS, SAFE_TRAP_NAMES, suit_perk_item_names
from .player_strings_generated import text as player_text


class StartInventory(APStartInventory):
    """Start with extra copies of these items; use start_inventory_from_pool to take copies from the pool instead."""


class _ExactLabelChoice(Choice):
    """Choice whose public labels are part of the APWorld contract."""

    labels: dict[int, str] = {}

    @classmethod
    def get_option_name(cls, value: int) -> str:
        return cls.labels[value]

    @classmethod
    def from_text(cls, text: str):
        normalized = text.strip().casefold()
        for value, label in cls.labels.items():
            if normalized == label.casefold():
                return cls(value)
        return super().from_text(text)


class Accessibility(APAccessibility):
    """Choose how much of your world Archipelago makes reachable.

    Full: Make every item and location reachable.
    Minimal: Make the items needed to finish your goal reachable.
    """


class ProgressionBalancing(APProgressionBalancing):
    """Help players in a multiworld find useful items at a similar pace.

    Disabled: Use the initial item placement.
    Normal: Move important items earlier for players who fall behind.
    Extreme: Give the strongest preference to earlier important items.
    0..99: Higher values give more help to players who fall behind.
    """


class DeathLink(APDeathLink):
    """Share deaths with other players who enable Death Link.

    On: Your deaths affect them, and their deaths affect you.
    Off: Keep deaths within your game.
    """


class UseDLCContent(Toggle):
    """Add The Ancient Gods weapons, Support Runes and enemy types to your campaign.

    On: Include DLC equipment and enemies.
    Off: Use equipment and enemies from the base game."""

    display_name = "Use DLC Content"
    default = 1


class MissionPool(_ExactLabelChoice):
    """Choose which missions can appear in your campaign.

    Base: The 13 base game missions.
    Full Saga: The base game, both DLC campaigns and The Dark Lord.
    DLC Only: The six DLC missions and The Dark Lord.
    Custom: Pick missions with Custom Missions and Custom Dark Lord."""

    display_name = "Mission Pool"
    option_base = 0
    option_full_saga = 1
    option_dlc_only = 2
    option_custom = 3
    default = option_full_saga
    labels = {
        option_base: "Base",
        option_full_saga: "Full Saga",
        option_dlc_only: "DLC Only",
        option_custom: "Custom",
    }


class CustomMissions(OptionSet):
    """Pick the missions you want when Mission Pool is Custom.

    Select a mission to add it to the choices for your campaign. Clear it to leave it out."""

    display_name = "Custom Missions"
    valid_keys = frozenset(stage["name"] for stage in CAMPAIGN_STAGES if stage["kind"] == "mission") | frozenset(
        stage["id"] for stage in CAMPAIGN_STAGES if stage["kind"] == "mission"
    )
    default = frozenset(stage["name"] for stage in CAMPAIGN_STAGES if stage["kind"] == "mission")


class CustomDarkLord(Toggle):
    """Add The Dark Lord to your choices when Mission Pool is Custom.

    On: Include the final battle with Davoth.
    Off: Build the campaign from your Custom Missions selection."""

    display_name = "Custom Dark Lord"
    default = 1


class MissionCount(NamedRange):
    """Choose how many missions to play in Random Mission Order or Mission Access as Items.

    All: Use every mission in your selected pool.
    6..19: Randomly choose that many missions from the pool.
    The Dark Lord is an additional boss stage. Vanilla Order uses the whole selected pool."""

    display_name = "Mission Count"
    range_start = 6
    range_end = 19
    special_range_names = {"all": 0}
    default = 0

    @classmethod
    def get_option_name(cls, value: int) -> str:
        if value == cls.special_range_names["all"]:
            return "All"
        return super().get_option_name(value)


class MissionOrder(_ExactLabelChoice):
    """Choose how you unlock missions.

    Vanilla Order: Play missions in their original order, with the goal mission last.
    Random Mission Order: Play a shuffled sequence, unlocking the next mission as you progress.
    Mission Access as Items: Find an Access item to unlock each mission.
    You can replay completed missions through the Fortress of Doom."""

    display_name = "Mission Order"
    option_vanilla_order = 0
    option_random_mission_order = 1
    option_mission_access_as_items = 2
    default = option_random_mission_order
    labels = {0: "Vanilla Order", 1: "Random Mission Order", 2: "Mission Access as Items"}


class StartingMissions(Range):
    """Choose how many missions are open at the start in Mission Access as Items.

    1: Start with one mission. 2 or 3: Start with that many choices."""

    display_name = "Starting Missions"
    range_start = 1
    range_end = 3
    default = 1


class FullSagaFinalBoss(_ExactLabelChoice):
    """Choose the last boss for the Complete the Full Saga goal.

    Random: Let the seed choose between the Icon of Sin and Davoth.
    Icon of Sin: End with the Icon of Sin.
    Davoth / The Dark Lord: End with Davoth.
    Vanilla Order ends with Davoth."""

    display_name = "Full Saga Final Boss"
    option_randomized = 0
    option_icon_of_sin = 1
    option_davoth = 2
    default = 0
    labels = {0: "Random", 1: "Icon of Sin", 2: "Davoth / The Dark Lord"}


class GoalMissionAsItem(Toggle):
    """Unlock your goal's boss mission by finding its Access item in Mission Access as Items.

    On: Find the boss mission's Access item to enter it.
    Off: Unlock the boss mission after completing the other missions.
    Extra victory objectives still need to be completed."""

    display_name = "Goal Mission as Item"


class Goal(_ExactLabelChoice):
    """Choose what you need to do to win.

    Acquire the Unmaykr: Beat the six base game Slayer Gates and collect the Unmaykr in the Fortress.
    Kill the Icon of Sin: Defeat the base game's final boss.
    Kill the Dark Lord: Defeat Davoth, the final boss of The Ancient Gods Part Two.
    Complete the Full Saga: Include the base game and both DLC campaigns, with your chosen boss as the finale.
    Complete N Master Levels: Finish the selected number of distinct included Master Levels.
    Victory Requirements adds extra objectives to your goal."""

    display_name = "Goal"
    option_acquire_the_unmaykr = 0
    option_kill_the_icon_of_sin = 1
    option_kill_the_dark_lord = 2
    option_complete_the_full_saga = 3
    option_complete_n_master_levels = 4
    default = option_acquire_the_unmaykr
    labels = {
        option_acquire_the_unmaykr: "Acquire the Unmaykr",
        option_kill_the_icon_of_sin: "Kill the Icon of Sin",
        option_kill_the_dark_lord: "Kill the Dark Lord",
        option_complete_the_full_saga: "Complete the Full Saga",
        option_complete_n_master_levels: "Complete N Master Levels",
    }


class IncludeMasterLevels(Toggle):
    """Include every qualified standard Master Level, each with its own Access item.

    Master Levels are independent of Mission Pool and Mission Order. Their enemies stay vanilla."""

    display_name = "Include Master Levels"


class MasterLevelCount(Range):
    """Choose how many distinct Master Levels to finish for Complete N Master Levels.

    Include Master Levels must be enabled. Replaying a completed Master Level counts once."""

    display_name = "Master Level Count"
    range_start = 1
    range_end = sum(stage["kind"] == "master" for stage in CAMPAIGN_STAGES)
    default = 1


VICTORY_REQUIREMENT_NAMES = frozenset(
    {
        "Complete all Master Levels",
        "Complete All Included Missions",
        "Complete All Slayer Gates",
        "Complete All Escalation Encounters",
        "Complete All Secret Encounters",
        "Complete All Mission Challenges",
        "Complete All Weapon Mastery Challenges",
        "Acquire the Unmaykr",
    }
)


class AdditionalVictoryRequirements(OptionSet):
    """Choose extra tasks to finish before you win. An empty selection uses just your Goal.

    Complete All Included Missions: Finish every mission in your campaign.
    Complete All Slayer Gates: Beat every included Slayer Gate.
    Complete All Escalation Encounters: Beat both waves of every included Escalation Encounter.
    Complete All Secret Encounters: Beat every included timed Secret Encounter.
    Complete All Mission Challenges: Finish the Mission Challenges in each included mission.
    Complete All Weapon Mastery Challenges: Finish every included weapon mastery challenge.
    Complete all Master Levels: Finish every included Master Level.
    Acquire the Unmaykr: Collect the Unmaykr from its case in the Fortress."""

    display_name = "Additional Victory Requirements"
    valid_keys = VICTORY_REQUIREMENT_NAMES

    def __init__(self, value, random_str=None):
        super().__init__(
            {"Complete All Included Missions" if key == "Complete All Enabled Missions" else key for key in value},
            random_str,
        )

    default = frozenset()


class SpecialWeapon(_ExactLabelChoice):
    """Choose which special weapon upgrades you can find.

    Progressive Special Weapon: Unlock the Crucible, then the Sentinel Hammer, then a fully upgraded Hammer.
    Progressive Sentinel Hammer: Unlock the Hammer, then a fully upgraded Hammer.
    The Crucible: Find the Crucible as a single item."""

    display_name = "Special Weapon"
    option_progressive_special_weapon = 0
    option_progressive_sentinel_hammer = 1
    option_the_crucible = 2
    default = option_progressive_special_weapon
    labels = {
        option_progressive_special_weapon: "Progressive Special Weapon",
        option_progressive_sentinel_hammer: "Progressive Sentinel Hammer",
        option_the_crucible: "The Crucible",
    }


class DeathLinkMode(_ExactLabelChoice):
    """Choose how deaths shared through Death Link affect you.

    Soft: Extra Lives or Saving Throw can save you from the shared death.
    Hardcore: A shared death kills you even if you have Extra Lives or Saving Throw."""

    display_name = "DeathLink Mode"
    option_soft = 0
    option_hardcore = 1
    default = option_soft
    labels = {
        option_soft: "Soft",
        option_hardcore: "Hardcore",
    }


class EnhancedMeleeDamage(Toggle):
    """Melee hits for 160 damage, much more than a normal punch."""

    display_name = "Enhanced Melee Damage"
    default = 0


class RandomizeChainsaw(Toggle):
    """Choose where you find the Chainsaw.

    On: Find it among the shuffled Archipelago items.
    Off: Pick it up in its usual place in Hell on Earth."""

    display_name = "Randomize Chainsaw"
    default = 0


class RandomizeDash(Toggle):
    """Choose where you find Dash.

    On: Find it among the shuffled Archipelago items.
    Off: Unlock it during mission progression.
    Playing before you find Dash can require bunny hopping or Ballista boosting."""

    display_name = "Randomize Dash"
    default = 0


class IncludeSlayerGates(Toggle):
    """Earn Archipelago items by completing Slayer Gates and find their keys among shuffled items.

    On: Add Slayer Gate rewards and keys. Off: Use the campaign's other rewards.
    The Acquire the Unmaykr goal requires Slayer Gates."""

    display_name = "Include Slayer Gates"
    default = 1


class IncludeSecretEncounters(Toggle):
    """Earn Archipelago items by completing the optional timed Secret Encounters.

    On: Add a reward for each included Secret Encounter. Off: Use the campaign's other rewards."""

    display_name = "Include Secret Encounters"
    default = 1


class ArenaChecks(_ExactLabelChoice):
    """Choose which levels give a check for each arena you clear.

    All Levels: every campaign mission, DLC mission and Master Level.
    DLC + Master Levels: DLC missions and Master Levels.
    Only DLC Levels: DLC missions only.
    Only Master Levels: Master Levels only.
    No Levels: no arena checks."""

    display_name = "Arena Checks"
    option_all_levels = 0
    option_dlc_and_master_levels = 1
    option_only_dlc_levels = 2
    option_only_master_levels = 3
    option_no_levels = 4
    default = 1
    labels: ClassVar[dict[int, str]] = {
        0: "All Levels",
        1: "DLC + Master Levels",
        2: "Only DLC Levels",
        3: "Only Master Levels",
        4: "No Levels",
    }


class IncludeWeaponMasteryChallenges(Toggle):
    """Earn Archipelago items by completing the 13 weapon mastery challenges.

    On: Add mastery challenge rewards. Off: Use the campaign's other rewards."""

    display_name = "Include Weapon Mastery Challenges"
    default = 1


class MasteryLogic(_ExactLabelChoice):
    """Weapon upgrade points cannot be refunded. Each mod needs three bundles of points.

    Strict waits until you have enough points for every active mastery.
    Excluded opens each mastery after three bundles. Its reward can only be a non-progression item.
    Relaxed opens each mastery after three bundles and allows progression rewards. Spending points on
    another mod can block your progress until more points arrive.
    Completing all masteries for victory requires enough points for every active mastery in all modes."""

    display_name = "Mastery Logic"
    option_strict = 0
    option_excluded = 1
    option_relaxed = 2
    default = option_strict
    labels = {option_strict: "Strict", option_excluded: "Excluded", option_relaxed: "Relaxed"}


class EasierSecretEncounters(Toggle):
    """Secret encounter timers get 50% more time (30 s -> 45 s)."""

    display_name = "Easier Secret Encounters"
    default = 0


class EnemyRandomizer(Toggle):
    """Randomize the enemies you fight and vary their health, damage and size.

    On: Use randomized enemies. Off: Fight the game's original enemies with their usual stats."""

    display_name = "Enemy Randomizer"
    default = 1


class EnemyPreset(_ExactLabelChoice):
    """Choose a starting setup for enemy randomization. You can adjust its settings afterward.

    Weak: soldiers, zombies, Imps, Gargoyles, Lost Souls, Maykr Drones. Heavy: Cacodemons, Hell Knights, Revenants, Mancubi and similar. Super-heavy: Barons, Tyrants, Doom Hunters, Marauders, Arch-viles. Special: Marauders, Arch-viles and Spirits.
    The first five presets change from the start to the end of the campaign with Progressive Difficulty on. They add no special enemies at the start, and later at most one at a time unless stated.

    UAC Patrol: 92% weak enemies at the start, 78% at the end, almost no super-heavies. Normal enemy stats.
    Sentinel Training: 86% weak at the start; 65% at the end, with 3% super-heavies. Normal enemy stats.
    Slayer's Path: 80% weak at the start; at the end 53% weak, 38% heavy and 7% super-heavy. Normal enemy stats.
    Hell's Vanguard: 72% weak at the start; at the end 39% weak, 45% heavy and 12% super-heavy. Up to 2 special enemies at a time. Late enemies get up to +25% health, +15% damage and +10% speed.
    Icon of Wrath: 65% weak at the start; at the end 28% weak, 50% heavy and 16% super-heavy. Up to 3 special enemies at a time. Late enemies get up to +35% health, +20% damage and +10% speed.
    Gore Nest: Mostly weak enemies, 80% more of them in each fight and more active at a time. Health 65-145% and damage 75-125% of normal. Up to 2 special enemies at a time, 4 late.
    Gladiator's Gauntlet: Mostly heavy and super-heavy enemies, fewer active at a time. Health 90-190% and damage 90-125% of normal. Up to 2 special enemies at a time, 4 late.
    Cultist Chaos: Every enemy type equally likely, 15% more enemies. Health 60-210% and damage 65-125% of normal. Up to 3 special enemies at a time, 6 late.
    Oops! All Imps: Only Imps (10% Stone Imps with the DLC), five times as many enemies. No added special enemies.
    Piñata Party: 80% Maykr Drones and 15% Blood Maykrs (with the DLC); all other enemies share the last 5%. 35% more enemies.
    Custom: Use your own enemy settings."""

    display_name = "Enemy Preset"
    option_uac_patrol = 0
    option_sentinel_training = 1
    option_slayers_path = 2
    option_hells_vanguard = 3
    option_icons_wrath = 4
    option_gore_nest = 5
    option_gladiators_gauntlet = 6
    option_cultist_chaos = 7
    option_oops_all_imps = 8
    option_pinata_party = 9
    option_custom = 10
    default = option_slayers_path
    labels = {
        option_uac_patrol: "UAC Patrol — Gentle",
        option_sentinel_training: "Sentinel Training — Light",
        option_slayers_path: "Slayer’s Path — Balanced",
        option_hells_vanguard: "Hell’s Vanguard — Intense",
        option_icons_wrath: "Icon of Wrath — Extreme",
        option_gore_nest: "Gore Nest — Swarm",
        option_gladiators_gauntlet: "Gladiator’s Gauntlet — Elite",
        option_cultist_chaos: "Cultist Chaos — Chaotic",
        option_oops_all_imps: "Oops! All Imps",
        option_pinata_party: "Piñata Party",
        option_custom: "Custom",
    }


class ProgressiveDifficulty(Toggle):
    """On: enemies grow from Early to Late Intensity as the campaign advances. Off: Early Intensity for the whole campaign."""

    display_name = "Progressive Difficulty"
    default = 1


class _EnemyRecipeRange(NamedRange):
    range_start = 1
    range_end = 10000
    special_range_names = {"auto": -1}
    default = -1


class EnemyIntensityEarly(_EnemyRecipeRange):
    """Choose how tough randomized fights should be near the start when Enemy Count is Auto.

    100%: Aim for normal enemy strength. Lower values make fights easier; higher values make them harder.
    Auto: Use the selected enemy preset."""

    display_name = "Early Intensity"


class EnemyIntensityLate(_EnemyRecipeRange):
    """Choose how tough randomized fights should become near the end when Enemy Count is Auto.

    100%: Aim for normal enemy strength. Lower values make fights easier; higher values make them harder.
    Auto: Use the selected enemy preset."""

    display_name = "Late Intensity"


class EnemyDensity(_EnemyRecipeRange):
    """Choose how many enemies can fight at the same time when Enemy Count is Auto.

    100%: Use the preset's simultaneous limit. Higher values allow more enemies together.
    Enemy Length controls the total number of enemies across the fight.
    Auto: Use the selected enemy preset."""

    display_name = "Density"
    range_end = 500


class EnemyLength(_EnemyRecipeRange):
    """Choose the total enemies across each arena when Enemy Count is Auto.

    100%: Keep the original total. 120%: Add up to 20% through finite spawn events.
    Maintained enemies keep their original active counts and replenishment quotas.
    Auto: Use the selected enemy preset."""

    display_name = "Enemy Length"
    range_start = 100
    range_end = 500


class EnemyVariety(_EnemyRecipeRange):
    """Choose how many different enemy types you tend to face in the same fight.

    0: Favor groups of the same enemy type.
    100: Favor a broad mix of enemy types. Values in between blend the two.
    Auto: Use the selected enemy preset."""

    display_name = "Variety"
    range_start = 0
    range_end = 100


class EnemyCountMode(_ExactLabelChoice):
    """Choose how to decide the number of randomized enemies in a fight.

    Preset: Use the selected enemy preset's count setting.
    Auto: Preserve original spawn requests. Length can add enemies over the fight; Density controls how many fight together.
    Multiplier: Multiply the fight's original enemy count using Enemy Count Multiplier.
    Enemies enter through the fight's normal spawn events."""

    display_name = "Enemy Count"
    option_preset = 0
    option_auto = 1
    option_multiplier = 2
    default = option_preset
    labels = {option_preset: "Preset", option_auto: "Auto", option_multiplier: "Multiplier"}


class EnemyCountMultiplier(_EnemyRecipeRange):
    """Choose how many enemies to request when Enemy Count is Multiplier.

    100%: Keep the original count. 200%: Request twice as many. 500%: Request five times as many.
    Auto: Use the selected enemy preset. The fight's available space can limit the result."""

    display_name = "Enemy Count Multiplier"
    range_end = 500


class EnemySizeVariationChance(_EnemyRecipeRange):
    """Choose the chance for an enemy to appear at half size or double size.

    0%: Use normal size. 100%: Give every enemy a chance split equally between half size and double size.
    Auto: Use the selected enemy preset. Size Ranges lets you choose other sizes."""

    display_name = "Size Variation Chance"
    range_start = 0
    range_end = 100


class Killsanity(Toggle):
    """Earn an Archipelago reward after every Kills per Check enemy deaths.

    The counter includes observed deaths from traps, respawns and mission replays.
    On: Add kill rewards. Off: Use the campaign's other rewards."""

    display_name = "Killsanity"
    default = 0


class KillsPerCheck(Range):
    """Send one check at each multiple of this many enemy deaths.

    Choose 1..1000 deaths per check. The default, 100, rewards 100, 200, 300 kills and so on."""

    display_name = "Kills per Check"
    range_start = 1
    range_end = 1000
    default = 100


class KillsanityMaximumMilestones(NamedRange):
    """Choose how many kill rewards to add to your campaign.

    Auto: Divide estimated campaign kills plus 10% by Kills per Check, round down, and cap at 50 rewards.
    1..2,000: Add that many kill rewards. Kills per Check sets the gap between rewards."""

    display_name = "Kill Rewards"
    range_start = 1
    range_end = 2000
    special_range_names = {"auto": -1}
    default = -1

    def __init__(self, value):
        if value != -1 and (type(value) is not int or not self.range_start <= value <= self.range_end):
            raise OptionError(player_text("apworld.errors", "kill_rewards_option_range"))
        super().__init__(value)


class RevealAPLocationsOnAutomap(Toggle):
    """Show Archipelago pickup locations on the DOOM Eternal Automap, making checks easier to find while exploring or replaying missions.

    On: Show the markers. Off: Explore with the usual Automap markers."""

    display_name = "Reveal AP Locations on Automap"
    default = 0


class SkipCutscenes(Toggle):
    """Skip the opening cutscenes of Hell on Earth, UAC Atlantica and The World Spear.
    Skip the endings and credits of Final Sin and The Dark Lord (Davoth).
    In The Holt, Samur's death scene plays and the DLC1 campaign credits are skipped."""

    display_name = "Skip Cutscenes"
    default = 1


class TrapPercentage(Range):
    """Choose the percentage of extra item rewards that become traps.

    0%: Fill them with helpful consumables. 100%: Fill them with your selected traps.
    Values in between mix consumables and traps."""

    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 10


class EnabledTraps(OptionSet):
    """Pick the traps that other players can send you.

    Enemy traps spawn the named enemy near you, from an Imp to an Arch-vile.
    Cueball Trap spawns an explosive Cueball.
    Ammo Drain Trap reduces your regular ammo. Fuel Drain Trap reduces Chainsaw fuel.
    BFG Drain Trap reduces BFG ammo. Clear all entries to use helpful consumables instead."""

    display_name = "Enabled Traps"
    valid_keys = SAFE_TRAP_NAMES
    default = SAFE_TRAP_NAMES


_STARTING_WEAPON_OPTION_NAMES = {
    1: "Heavy Cannon",
    2: "Plasma Rifle",
    3: "Rocket Launcher",
    4: "Ballista",
    5: "Chaingun",
    6: "Combat Shotgun",
    7: "Super Shotgun",
}


class CampaignDifficulty(_ExactLabelChoice):
    """The game's difficulty (affects enemy aggression and damage dealt to you), locked for the whole room. Ultra-Nightmare: dying restarts the level from the start."""

    display_name = "Campaign Difficulty"
    option_im_too_young_to_die = 0
    option_hurt_me_plenty = 1
    option_ultra_violence = 2
    option_nightmare = 3
    option_ultra_nightmare = 4
    default = 2

    labels: ClassVar[dict[int, str]] = {
        option_im_too_young_to_die: "I'm Too Young to Die",
        option_hurt_me_plenty: "Hurt Me Plenty",
        option_ultra_violence: "Ultra-Violence",
        option_nightmare: "Nightmare",
        option_ultra_nightmare: "Ultra-Nightmare",
    }

    @classmethod
    def from_text(cls, text: str):
        legacy_value = {
            "im too young to die": cls.option_im_too_young_to_die,
            "ultra violence": cls.option_ultra_violence,
        }.get(text.strip().casefold())
        if legacy_value is not None:
            return cls(legacy_value)
        return super().from_text(text)


class ResourceProfile(_ExactLabelChoice):
    """Choose how many upgrades, spare resources and recovery items you can find.

    Balanced: A varied supply suited to your campaign's length and fights.
    Generous: More alternatives and recovery items.
    Lean: Fewer spare upgrades and recovery items.
    Item Pool Overrides lets you choose exact amounts for individual items."""

    display_name = "Resource Profile"
    option_balanced = 0
    option_generous = 1
    option_lean = 2
    default = option_balanced
    labels = {option_balanced: "Balanced", option_generous: "Generous", option_lean: "Lean"}


class UsefulFortressRewards(Range):
    """Choose how many Fortress battery room rewards hold something useful.

    This percentage of the battery room rewards only holds progression or useful items, from any world. The others can hold filler and traps from other worlds; your own filler and traps only go there in a single-player seed.
    0%: no restriction. 100%: every battery room reward is useful."""

    display_name = "Useful Fortress Rewards"
    range_start = 0
    range_end = 100
    default = 75


class UsefulSlayerGateRewards(Range):
    """Choose how many Slayer Gate rewards hold something useful.

    This percentage of the Slayer Gate rewards only holds progression or useful items, from any world. The others can hold filler and traps from other worlds; your own filler and traps only go there in a single-player seed.
    0%: no restriction. 100%: every Slayer Gate reward is useful."""

    display_name = "Useful Slayer Gate Rewards"
    range_start = 0
    range_end = 100
    default = 75


class _BoundedItemDict(OptionDict):
    entry_limits = {}

    def __init__(self, value):
        for name, count in value.items():
            if name not in self.entry_limits or type(count) is not int or not 0 <= count <= self.entry_limits[name]:
                raise ValueError(
                    player_text(
                        "apworld.errors",
                        "invalid_item_override",
                        option=self.display_name,
                        item=repr(name),
                        count=repr(count),
                    )
                )
        super().__init__(value)


_ENEMY_NAMES = {
    species: {
        "archvile": "Arch-vile",
        "blood_angel": "Blood Maykr",
        "zombie_maykr": "Maykr Drone",
        "chaingun_soldier": "Riot Soldier",
        "zombie_t1_screecher": "Screecher Zombie",
        "zombie_tier_1": "Zombie",
        "zombie_tier_3": "Mecha Zombie",
    }.get(species, species.replace("_", " ").title())
    for species in SPECIES_IDS
}
_ENEMY_RANGE_LABELS = {
    "minimum": "Minimum",
    "maximum": "Maximum",
    "early_minimum": "Early Minimum",
    "early_maximum": "Early Maximum",
    "late_minimum": "Late Minimum",
    "late_maximum": "Late Maximum",
}


class EnemyWeights(_BoundedItemDict):
    """Choose how often each enemy type appears.

    Higher weights make an enemy more common. A weight of 20 is twice as likely as 10.
    Zero leaves that type out of random picks. Empty entries use the selected preset.
    Some scripted enemies and bosses keep their native behavior."""

    display_name = "Bestiary Weights"
    entry_limits = {species: 10000 for species in SPECIES_IDS}
    entry_labels = _ENEMY_NAMES
    default = {}


class _EnemyAttributeRanges(_BoundedItemDict):
    entry_limits = {field: 10000 for field in _ENEMY_RANGE_LABELS}
    entry_limits.update({f"{species}.{field}": 10000 for species in SPECIES_IDS for field in _ENEMY_RANGE_LABELS})
    entry_labels = {
        **_ENEMY_RANGE_LABELS,
        **{
            f"{species}.{field}": f"{label} — {_ENEMY_RANGE_LABELS[field]}"
            for species, label in _ENEMY_NAMES.items()
            for field in _ENEMY_RANGE_LABELS
        },
    }
    entry_minimum = 1
    default = {}

    def __init__(self, value):
        super().__init__(value)
        if 0 in self.value.values():
            raise ValueError(player_text("apworld.errors", "enemy_percentage_positive"))


class EnemyHealth(_EnemyAttributeRanges):
    """Choose enemy health as a percentage of its usual value: 50% is half health, 100% is normal, 200% is double.

    Minimum and Maximum: Pick each enemy's health between these values.
    Early Minimum/Maximum and Late Minimum/Maximum: Gradually change that range as you progress.
    Set both ends equal for a fixed value. Choose an enemy type to give it its own range.
    Empty entries use the selected preset. YAML example: imp.minimum: 50 and imp.maximum: 100."""

    display_name = "Health Ranges"


class EnemyDamage(_EnemyAttributeRanges):
    """Choose enemy damage as a percentage of its usual value: 50% is half damage, 100% is normal, 200% is double.

    Minimum and Maximum: Pick each enemy's damage between these values.
    Early Minimum/Maximum and Late Minimum/Maximum: Gradually change that range as you progress.
    Set both ends equal for a fixed value. Choose an enemy type to give it its own range.
    Empty entries use the selected preset."""

    display_name = "Damage Ranges"


class EnemySpeed(_EnemyAttributeRanges):
    """Choose how fast enemies move and attack: 100% is normal speed.

    Minimum and Maximum set a range. Early and Late values change the range as you progress.
    Choose an enemy type to give it its own range. Empty entries use the selected preset."""

    display_name = "Speed Ranges"


class EnemySize(_EnemyAttributeRanges):
    """Choose enemy size as a percentage: 50% is half size, 100% is normal, 200% is double.

    Minimum and Maximum set a range. Early and Late values change the range as you progress.
    Set both ends equal for a fixed size. Choose an enemy type to give it its own range.
    An enemy's Size Range takes priority over Size Variation Chance. Available space can limit its size."""

    display_name = "Size Ranges"


class EnemySpecialLimits(_BoundedItemDict):
    """Choose how many special enemies can fight you at the same time.

    Marauder, Arch-vile and Spirit: Set the limit for that enemy type.
    Combined Specials: Set the total limit for those three types together.
    Numbers stay fixed throughout the campaign. Empty entries use the preset and grow with Progressive Difficulty.
    Zero blocks random additions of that type.
    Some fights keep their special enemies."""

    display_name = "Special Enemy Limits"
    entry_limits = {
        "marauder": 2147483647,
        "archvile": 2147483647,
        "spirit": 2147483647,
        "combined_special": 2147483647,
    }
    entry_labels = {
        "marauder": "Marauder",
        "archvile": "Arch-vile",
        "spirit": "Spirit",
        "combined_special": "Combined Specials",
    }
    default = {}


class ItemPoolCounts(_BoundedItemDict):
    """Choose exact amounts of individual upgrades and permanent items to place in your campaign.

    Zero leaves the item out. Positive numbers add that many copies, up to the item's upgrade limit.
    Empty entries use Resource Profile. Required challenge items can raise the amount."""

    display_name = "Item Pool Overrides"
    entry_limits = POOL_ITEM_LIMITS


class FillerWeights(_BoundedItemDict):
    """Choose how often you find each helpful consumable in extra reward slots.

    Higher weights make an item more common. A weight of 20 is twice as likely as 10.
    Zero leaves an item out. Empty entries use Resource Profile."""

    display_name = "Filler Weights"
    entry_limits = {name: 10000 for name in FILLER_WEIGHT_NAMES}


class TrapWeights(_BoundedItemDict):
    """Choose how often each selected trap appears.

    Higher weights make a trap more common. A weight of 20 is twice as likely as 10.
    Zero leaves a trap out. Empty entries give traps equal weight."""

    display_name = "Trap Weights"
    entry_limits = {name: 10000 for name in SAFE_TRAP_NAMES}


class MasteryRequirements(_ExactLabelChoice):
    """How many repetitions each weapon mastery challenge needs."""

    display_name = "Mastery Requirements"
    option_original = 0
    option_half = 1
    option_quarter = 2
    default = option_half
    labels = {option_original: "Original", option_half: "Half", option_quarter: "Quarter"}


class LogicDifficulty(_ExactLabelChoice):
    """How prepared the randomizer expects you to be before harder levels. Relaxed: more weapons and upgrades are needed for harder levels to be in logic. Standard: balanced. Expert: you only need the bare minimum."""

    display_name = "Logic Difficulty"
    # the value orders how little equipment logic expects; expert expects the least
    option_expert = 0
    option_standard = 1
    option_relaxed = 2
    default = option_standard
    labels = {option_relaxed: "Relaxed", option_standard: "Standard", option_expert: "Expert"}


class StartingWeapon(Choice):
    """Choose the weapon you have when you start.

    Random: Let the seed choose your starting weapon.
    Combat Shotgun: A close-range shotgun. Super Shotgun: A powerful double-barrel shotgun.
    Heavy Cannon: Accurate rifle fire. Plasma Rifle: Rapid energy fire, useful against shields.
    Rocket Launcher: Explosive splash damage. Ballista: Heavy precision shots.
    Chaingun: Sustained rapid fire."""

    display_name = "Starting Weapon"
    option_random_weapon = 0
    locals().update(
        {
            f"option_{name.lower().replace(' ', '_').replace('-', '_')}": index
            for index, name in _STARTING_WEAPON_OPTION_NAMES.items()
        }
    )
    default = 6

    @classmethod
    def from_text(cls, text: str):
        # keep the random starting weapon tied to the seed.
        if text.lower() == "random":
            return cls(cls.option_random_weapon)
        return super().from_text(text)

    @classmethod
    def get_option_name(cls, value: int) -> str:
        return "Random" if value == cls.option_random_weapon else super().get_option_name(value)

    @property
    def selected_weapon_name(self) -> str | None:
        return _STARTING_WEAPON_OPTION_NAMES.get(self.value)


class PraetorSuitUpgradesInPool(NamedRange):
    """Choose how many individual Praetor Suit upgrades you can find.

    Auto: Include every Praetor Suit upgrade at any campaign length.
    Random: Let the seed choose a moderate amount.
    0: Leave suit upgrades out. A positive number adds exactly that many; the maximum includes them all."""

    display_name = "Praetor Suit Upgrades in Pool"
    range_start = 0
    range_end = len(suit_perk_item_names)
    default = -2
    special_range_names = {"random": -1, "auto": -2}

    @classmethod
    def get_option_name(cls, value: int) -> str:
        if value == cls.special_range_names["random"]:
            return "Random"
        return super().get_option_name(value)


@dataclass
class DoomEternalOptions(DeathLinkMixin, PerGameCommonOptions):
    start_inventory: StartInventory
    start_inventory_from_pool: StartInventoryPool
    accessibility: Accessibility
    progression_balancing: ProgressionBalancing
    death_link: DeathLink
    use_dlc_content: UseDLCContent
    mission_pool: MissionPool
    custom_missions: CustomMissions
    custom_dark_lord: CustomDarkLord
    mission_count: MissionCount
    mission_order: MissionOrder
    campaign_difficulty: CampaignDifficulty
    logic_difficulty: LogicDifficulty
    mastery_requirements: MasteryRequirements
    resource_profile: ResourceProfile
    useful_fortress_rewards: UsefulFortressRewards
    useful_slayer_gate_rewards: UsefulSlayerGateRewards
    item_pool_counts: ItemPoolCounts
    filler_weights: FillerWeights
    trap_weights: TrapWeights
    starting_missions: StartingMissions
    full_saga_final_boss: FullSagaFinalBoss
    goal_mission_as_item: GoalMissionAsItem
    goal: Goal
    include_master_levels: IncludeMasterLevels
    master_level_count: MasterLevelCount
    additional_victory_requirements: AdditionalVictoryRequirements
    special_weapon: SpecialWeapon
    death_link_mode: DeathLinkMode
    enhanced_melee_damage: EnhancedMeleeDamage
    randomize_chainsaw: RandomizeChainsaw
    randomize_dash: RandomizeDash
    include_slayer_gates: IncludeSlayerGates
    include_secret_encounters: IncludeSecretEncounters
    arena_checks: ArenaChecks
    easier_secret_encounters: EasierSecretEncounters
    enemy_randomizer: EnemyRandomizer
    enemy_preset: EnemyPreset
    enemy_intensity_early: EnemyIntensityEarly
    enemy_intensity_late: EnemyIntensityLate
    enemy_density: EnemyDensity
    enemy_length: EnemyLength
    enemy_variety: EnemyVariety
    progressive_difficulty: ProgressiveDifficulty
    enemy_count_mode: EnemyCountMode
    enemy_count_multiplier: EnemyCountMultiplier
    enemy_size_variation_chance: EnemySizeVariationChance
    enemy_weights: EnemyWeights
    enemy_health: EnemyHealth
    enemy_damage: EnemyDamage
    enemy_speed: EnemySpeed
    enemy_size: EnemySize
    enemy_special_limits: EnemySpecialLimits
    killsanity: Killsanity
    kills_per_check: KillsPerCheck
    killsanity_maximum_milestones: KillsanityMaximumMilestones
    include_weapon_mastery_challenges: IncludeWeaponMasteryChallenges
    mastery_logic: MasteryLogic
    reveal_ap_locations_on_automap: RevealAPLocationsOnAutomap
    skip_cutscenes: SkipCutscenes
    starting_weapon: StartingWeapon
    praetor_suit_upgrades_in_pool: PraetorSuitUpgradesInPool
    trap_percentage: TrapPercentage
    enabled_traps: EnabledTraps


def resolve_praetor_suit_upgrade_count(option_value: int, rng) -> int:
    if option_value >= 0:
        return option_value
    maximum = len(suit_perk_item_names)
    lower = max(1, maximum // 3)
    upper = min(maximum - 1, (2 * maximum + 2) // 3)
    candidates = list(range(lower, upper + 1))
    weights = [maximum + 1 - abs(2 * value - maximum) for value in candidates]
    return rng.choices(candidates, weights=weights, k=1)[0]


option_groups = [
    OptionGroup(
        "Campaign and Missions",
        [
            MissionPool,
            CustomMissions,
            CustomDarkLord,
            MissionCount,
            MissionOrder,
            StartingMissions,
            Goal,
            GoalMissionAsItem,
            FullSagaFinalBoss,
            AdditionalVictoryRequirements,
            IncludeMasterLevels,
            MasterLevelCount,
            IncludeSlayerGates,
            IncludeSecretEncounters,
            ArenaChecks,
            IncludeWeaponMasteryChallenges,
            MasteryLogic,
        ],
    ),
    OptionGroup(
        "Items and Pool",
        [
            UseDLCContent,
            StartingWeapon,
            SpecialWeapon,
            RandomizeChainsaw,
            RandomizeDash,
            ResourceProfile,
            UsefulFortressRewards,
            UsefulSlayerGateRewards,
            ItemPoolCounts,
            PraetorSuitUpgradesInPool,
            FillerWeights,
            TrapPercentage,
            EnabledTraps,
            TrapWeights,
        ],
    ),
    OptionGroup(
        "Enemies",
        [
            EnemyRandomizer,
            EnemyPreset,
            EnemyIntensityEarly,
            EnemyIntensityLate,
            EnemyDensity,
            EnemyLength,
            EnemyVariety,
            EnemyCountMode,
            EnemyCountMultiplier,
            EnemySizeVariationChance,
            EnemyWeights,
            EnemyHealth,
            EnemyDamage,
            EnemySpeed,
            EnemySize,
            EnemySpecialLimits,
        ],
    ),
    OptionGroup("Killsanity", [Killsanity, KillsPerCheck, KillsanityMaximumMilestones]),
    OptionGroup(
        "Difficulty",
        [
            CampaignDifficulty,
            LogicDifficulty,
            ProgressiveDifficulty,
            EnhancedMeleeDamage,
            EasierSecretEncounters,
            MasteryRequirements,
        ],
    ),
    OptionGroup(
        "Extras",
        [Accessibility, ProgressionBalancing, DeathLink, DeathLinkMode, RevealAPLocationsOnAutomap, SkipCutscenes],
    ),
    OptionGroup("Item & Location Options", [StartInventory]),
]
