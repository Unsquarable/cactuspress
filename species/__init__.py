"""Central Declarative Species Registry for Cactus Press.

Import `get_species`, `all_species`, `register_species`, and `ENGINE_VERSION` from here
instead of branching on `if species == 'vine'` across pipeline scripts.
"""

from __future__ import annotations

from .base import SpeciesDefinition
from .cactus import CACTUS_SPECIES
from .vine import VINE_SPECIES_DEF
from .weed import WEED_SPECIES_DEF

ENGINE_VERSION = "1.3.0"

SPECIES_REGISTRY: dict[str, SpeciesDefinition] = {
    CACTUS_SPECIES.key: CACTUS_SPECIES,
    VINE_SPECIES_DEF.key: VINE_SPECIES_DEF,
    WEED_SPECIES_DEF.key: WEED_SPECIES_DEF,
}


def register_species(defn: SpeciesDefinition) -> None:
    """Register a new declarative wild species at runtime or plugin load."""
    SPECIES_REGISTRY[defn.key.strip().lower()] = defn


def get_species(work_or_key: dict | str | None) -> SpeciesDefinition:
    """Resolve the `SpeciesDefinition` for a work JSON-LD dict or species key string."""
    if isinstance(work_or_key, dict):
        key = str(work_or_key.get("cactus:speciesType") or "cactus").strip().lower()
    else:
        key = str(work_or_key or "cactus").strip().lower()
    return SPECIES_REGISTRY.get(key, CACTUS_SPECIES)


def all_species() -> list[SpeciesDefinition]:
    """Return all registered species definitions in registration order."""
    return list(SPECIES_REGISTRY.values())
