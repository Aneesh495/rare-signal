"""Historical, obsolete, and classical entity-name resolution with timeframe awareness."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ObsoleteNameEntry:
    """Mapping from historical/obsolete surface form to modern canonical entity."""

    obsolete_normalized: str
    modern_canonical_id: str
    modern_display_name: str
    domain: str
    active_until_year: int | None
    note: str


@dataclass(frozen=True)
class ObsoleteResolution:
    """Result of resolving a historical/obsolete name against optional timeframe constraints."""

    matched: bool
    entry: ObsoleteNameEntry | None
    valid_for_timeframe: bool
    caveat: str | None


_OBSOLETE_REGISTRY: tuple[ObsoleteNameEntry, ...] = (
    ObsoleteNameEntry("ceylon", "country:sri_lanka", "Sri Lanka", "geography", 1972, "Renamed Sri Lanka in 1972"),
    ObsoleteNameEntry("siam", "country:thailand", "Thailand", "geography", 1949, "Officially renamed Thailand in 1939/1949"),
    ObsoleteNameEntry("burma", "country:myanmar", "Myanmar", "geography", 1989, "Renamed Myanmar in 1989; Burma remains recognized historically"),
    ObsoleteNameEntry("persia", "country:iran", "Iran", "geography", 1935, "International name shifted to Iran in 1935"),
    ObsoleteNameEntry("abyssinia", "country:ethiopia", "Ethiopia", "geography", 1941, "Historical European exonym for Ethiopia"),
    ObsoleteNameEntry("rhodesia", "country:zimbabwe", "Zimbabwe", "geography", 1980, "Became independent Zimbabwe in 1980"),
    ObsoleteNameEntry("zaire", "country:dr_congo", "Democratic Republic of the Congo", "geography", 1997, "Name used 1971 to 1997"),
    ObsoleteNameEntry("upper volta", "country:burkina_faso", "Burkina Faso", "geography", 1984, "Renamed Burkina Faso in 1984"),
    ObsoleteNameEntry("swaziland", "country:eswatini", "Eswatini", "geography", 2018, "Renamed Eswatini in 2018"),
    ObsoleteNameEntry("formosa", "place:taiwan", "Taiwan", "geography", 1949, "Historical Portuguese/European name for Taiwan"),
    ObsoleteNameEntry("constantinople", "city:istanbul", "Istanbul", "geography", 1930, "Officially renamed Istanbul in 1930"),
    ObsoleteNameEntry("byzantium", "city:istanbul", "Istanbul", "geography", 330, "Ancient Greek city preceding Constantinople"),
    ObsoleteNameEntry("leningrad", "city:saint_petersburg", "Saint Petersburg", "geography", 1991, "Name used 1924 to 1991"),
    ObsoleteNameEntry("petrograd", "city:saint_petersburg", "Saint Petersburg", "geography", 1924, "Name used 1914 to 1924"),
    ObsoleteNameEntry("stalingrad", "city:volgograd", "Volgograd", "geography", 1961, "Renamed Volgograd in 1961"),
    ObsoleteNameEntry("bombay", "city:mumbai", "Mumbai", "geography", 1995, "Officially renamed Mumbai in 1995"),
    ObsoleteNameEntry("madras", "city:chennai", "Chennai", "geography", 1996, "Officially renamed Chennai in 1996"),
    ObsoleteNameEntry("calcutta", "city:kolkata", "Kolkata", "geography", 2001, "Officially renamed Kolkata in 2001"),
    ObsoleteNameEntry("peking", "city:beijing", "Beijing", "geography", 1979, "Older postal/Wade-Giles romanization of Beijing"),
    ObsoleteNameEntry("edo", "city:tokyo", "Tokyo", "geography", 1868, "Renamed Tokyo in 1868"),
    ObsoleteNameEntry("new amsterdam", "city:new_york_city", "New York City", "geography", 1664, "Dutch colonial name until 1664"),
    ObsoleteNameEntry("christiania", "city:oslo", "Oslo", "geography", 1925, "Historical name of Oslo 1624 to 1925"),
    ObsoleteNameEntry("saigon", "city:ho_chi_minh_city", "Ho Chi Minh City", "geography", 1976, "Officially renamed in 1976"),
    ObsoleteNameEntry("konigsberg", "city:kaliningrad", "Kaliningrad", "geography", 1946, "Renamed Kaliningrad in 1946"),
    ObsoleteNameEntry("quicksilver", "element:mercury", "Mercury", "chemistry", 1850, "Classical alchemical name for element Hg"),
    ObsoleteNameEntry("brimstone", "element:sulfur", "Sulfur", "chemistry", 1850, "Classical name for element S"),
    ObsoleteNameEntry("plumbum", "element:lead", "Lead", "chemistry", 1800, "Latin name giving chemical symbol Pb"),
    ObsoleteNameEntry("aurum", "element:gold", "Gold", "chemistry", 1800, "Latin name giving chemical symbol Au"),
    ObsoleteNameEntry("argentum", "element:silver", "Silver", "chemistry", 1800, "Latin name giving chemical symbol Ag"),
    ObsoleteNameEntry("ferrum", "element:iron", "Iron", "chemistry", 1800, "Latin name giving chemical symbol Fe"),
    ObsoleteNameEntry("cuprum", "element:copper", "Copper", "chemistry", 1800, "Latin name giving chemical symbol Cu"),
    ObsoleteNameEntry("stibium", "element:antimony", "Antimony", "chemistry", 1800, "Latin name giving chemical symbol Sb"),
    ObsoleteNameEntry("wolfram", "element:tungsten", "Tungsten", "chemistry", 1949, "IUPAC/Germanic name giving symbol W"),
    ObsoleteNameEntry("natrium", "element:sodium", "Sodium", "chemistry", 1850, "Neo-Latin name giving chemical symbol Na"),
    ObsoleteNameEntry("kalium", "element:potassium", "Potassium", "chemistry", 1850, "Neo-Latin name giving chemical symbol K"),
    ObsoleteNameEntry("hydrargyrum", "element:mercury", "Mercury", "chemistry", 1850, "Neo-Latin name giving chemical symbol Hg"),
    ObsoleteNameEntry("columbium", "element:niobium", "Niobium", "chemistry", 1949, "Former US name for Niobium until 1949"),
    ObsoleteNameEntry("eka silicon", "element:germanium", "Germanium", "chemistry", 1886, "Mendeleev predicted name prior to 1886 discovery"),
    ObsoleteNameEntry("eka aluminum", "element:gallium", "Gallium", "chemistry", 1875, "Mendeleev predicted name prior to 1875 discovery"),
    ObsoleteNameEntry("eka boron", "element:scandium", "Scandium", "chemistry", 1879, "Mendeleev predicted name prior to 1879 discovery"),
    ObsoleteNameEntry("planet x", "dwarf_planet:pluto", "Pluto", "astronomy", 1930, "Pre-discovery designation before 1930"),
    ObsoleteNameEntry("brontosaurus", "dinosaur:brontosaurus", "Brontosaurus", "paleontology", None, "Historically merged with Apatosaurus (1903) and revalidated as distinct genus in 2015"),
)


class ObsoleteNameResolver:
    """Resolves obsolete or historical names with explicit temporal compatibility checks."""

    def __init__(self, entries: tuple[ObsoleteNameEntry, ...] = _OBSOLETE_REGISTRY) -> None:
        self._by_surface: dict[str, ObsoleteNameEntry] = {
            e.obsolete_normalized: e for e in entries
        }

    def resolve(
        self,
        normalized_surface: str,
        *,
        timeframe_start: int | None = None,
        timeframe_end: int | None = None,
        allow_obsolete: bool = True,
    ) -> ObsoleteResolution:
        entry = self._by_surface.get(normalized_surface)
        if entry is None:
            return ObsoleteResolution(
                matched=False,
                entry=None,
                valid_for_timeframe=True,
                caveat=None,
            )

        if not allow_obsolete:
            return ObsoleteResolution(
                matched=True,
                entry=entry,
                valid_for_timeframe=False,
                caveat=f"Obsolete name '{normalized_surface}' rejected under strict modern naming ({entry.note})",
            )

        if entry.active_until_year is not None and timeframe_start is not None:
            if timeframe_start > entry.active_until_year:
                return ObsoleteResolution(
                    matched=True,
                    entry=entry,
                    valid_for_timeframe=False,
                    caveat=(
                        f"Historical name '{normalized_surface}' predates requested timeframe "
                        f"start {timeframe_start} (ended {entry.active_until_year})"
                    ),
                )

        if entry.active_until_year is not None and timeframe_end is not None and timeframe_end > entry.active_until_year:
            return ObsoleteResolution(
                matched=True,
                entry=entry,
                valid_for_timeframe=True,
                caveat=f"Historical alias '{normalized_surface}' -> '{entry.modern_display_name}': {entry.note}",
            )

        return ObsoleteResolution(
            matched=True,
            entry=entry,
            valid_for_timeframe=True,
            caveat=f"Historical alias '{normalized_surface}' -> '{entry.modern_display_name}': {entry.note}",
        )

    def all_entries(self) -> tuple[ObsoleteNameEntry, ...]:
        return tuple(self._by_surface.values())
