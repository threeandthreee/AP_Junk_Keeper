import logging
from typing import NamedTuple
from worlds.AutoWorld import World, WebWorld
from BaseClasses import Item, Location, LocationProgressType, Tutorial
from .options import JunkKeeperOptions


DEFAULT = LocationProgressType.DEFAULT
PRIORITY = LocationProgressType.PRIORITY
EXCLUDED = LocationProgressType.EXCLUDED

logger = logging.getLogger("Junk Keeper Logger")

class SlotInfo(NamedTuple):
    name: str
    unplaced_items: list[Item]
    unfilled_locations: list[Location]


class JunkKeeperWebWorld(WebWorld):
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Junk Keeper for MultiWorld.",
            "English",
            "setup_en.md",
            "setup/en",
            ["threeandthree"]),
    ]


class JunkKeeperWorld(World):
    """
    Exclude locations in worlds equal to a percentage
    of useless items they put into the multiworld.
    """

    game = "Junk Keeper"
    web = JunkKeeperWebWorld()
    options_dataclass = JunkKeeperOptions
    options: JunkKeeperOptions

    item_name_to_id = {"Nothing": 10}
    location_name_to_id = {"Nowhere": 10}

    def pre_fill(self):
        base_junk_keep_percentage = self.options.junk_keep_percentage.value
        junk_keep_slot_exceptions = self.options.junk_keep_slot_exceptions.value

        base_prog_keep_percentage = self.options.prog_keep_percentage.value
        prog_keep_slot_exceptions = self.options.prog_keep_slot_exceptions.value

        slot_infos: dict[int, SlotInfo] = {}
        for slot, name in self.multiworld.player_name.items():
            slot_infos[slot] = SlotInfo(name, [], [])
        
        for item in self.multiworld.get_items():
            if item.location:
                continue
            slot_infos[item.player].unplaced_items.append(item)

        for location in self.multiworld.get_unfilled_locations():
            slot_infos[location.player].unfilled_locations.append(location)

        for info in slot_infos.values():
            unfilled_default_locations = [loc for loc in info.unfilled_locations if loc.progress_type == DEFAULT]
            self.random.shuffle(unfilled_default_locations)

            already_excluded = sum(1 for location in info.unfilled_locations if location.progress_type == EXCLUDED)
            junk_keep_rate = junk_keep_slot_exceptions.get(info.name, base_junk_keep_percentage) / 100
            excludable_item_count = sum(1 for item in info.unplaced_items if item.excludable)
            target_exclusions = int(excludable_item_count * junk_keep_rate) - already_excluded

            already_prioritized = sum(1 for location in info.unfilled_locations if location.progress_type == PRIORITY)
            prog_keep_rate = prog_keep_slot_exceptions.get(info.name, base_prog_keep_percentage) / 100
            progression_item_count = sum(1 for item in info.unplaced_items if item.advancement)
            target_prioritizations = int(progression_item_count * prog_keep_rate) - already_prioritized

            actually_excluded = 0
            actually_prioritized = 0
            for index, location in enumerate(unfilled_default_locations):
                if index < target_exclusions:
                    location.progress_type = EXCLUDED
                    actually_excluded += 1
                elif index < target_exclusions + target_prioritizations:
                    location.progress_type = PRIORITY
                    actually_prioritized += 1
                else:
                    break
            
            if actually_excluded or actually_prioritized:
                logger.info(f"Junk Keeper for slot {info.name}: {actually_excluded} excluded, {actually_prioritized} prioritized")
