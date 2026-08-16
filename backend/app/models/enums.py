from enum import Enum


class UnitSystem(str, Enum):
    SI = "SI"


class DesignCodeFamily(str, Enum):
    STRUCTURAL = "STRUCTURAL"
    RETAINING_WALL = "RETAINING_WALL"
    FOUNDATION = "FOUNDATION"
    SEISMIC = "SEISMIC"


class WallType(str, Enum):
    CANTILEVER = "CANTILEVER"
    L_TYPE = "L_TYPE"
    REVERSE_L_TYPE = "REVERSE_L_TYPE"
    INVERTED_T = "INVERTED_T"
    REVERSE_INVERTED_T = "REVERSE_INVERTED_T"
    COUNTERFORT = "COUNTERFORT"
    BUTTRESSED = "BUTTRESSED"


class SupportType(str, Enum):
    PROP = "PROP"
    FLOOR_SLAB = "FLOOR_SLAB"
    ANCHOR = "ANCHOR"
    OTHER = "OTHER"


class SupportRestraint(str, Enum):
    FREE = "FREE"
    PINNED = "PINNED"
    FIXED = "FIXED"
    PARTIAL = "PARTIAL"


class SoilCategory(str, Enum):
    BACKFILL = "BACKFILL"
    FOUNDATION = "FOUNDATION"
    SUBGRADE = "SUBGRADE"
    OTHER = "OTHER"


class LoadCategory(str, Enum):
    DEAD = "DEAD"
    LIVE = "LIVE"
    SURCHARGE = "SURCHARGE"
    WATER = "WATER"
    SEISMIC = "SEISMIC"
    OTHER = "OTHER"


class CheckStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    WARNING = "WARNING"
    NOT_CHECKED = "NOT_CHECKED"
    UNVERIFIED = "UNVERIFIED"
