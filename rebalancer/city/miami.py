"""Simplified map of Miami, stored in code so the demo works offline.

Place names and their rough positions follow the real city. Coordinates are
approximate and were entered by hand. The network keeps only main connections.
Road length = straight-line distance x a detour factor, so lengths are
estimates and must not be presented as surveyed data.
"""

from __future__ import annotations

from functools import lru_cache

from rebalancer.core.models import City, Place, PlaceKind, Road, RoadType, straight_line_km

# A factor of at least 1 keeps the A* straight-line heuristic admissible.
DETOUR_FACTOR = {
    RoadType.HIGHWAY: 1.08,
    RoadType.CAUSEWAY: 1.05,
    RoadType.ARTERIAL: 1.18,
    RoadType.LOCAL: 1.28,
}

_K = PlaceKind
_PLACES: list[tuple[str, str, PlaceKind, float, float]] = [
    # Downtown and Brickell
    ("gov_center", "Government Center Station", _K.TRANSIT, 25.7763, -80.1960),
    ("bayfront", "Bayfront Park", _K.PARK, 25.7750, -80.1862),
    ("mdc", "Miami Dade College", _K.UNIVERSITY, 25.7795, -80.1905),
    ("museum_park", "Maurice A. Ferre Park", _K.PARK, 25.7850, -80.1870),
    ("brickell_city", "Brickell City Centre", _K.MALL, 25.7670, -80.1925),
    ("brickell_fin", "Brickell Financial District", _K.BUSINESS, 25.7590, -80.1915),
    ("brickell_stn", "Brickell Station", _K.TRANSIT, 25.7640, -80.1965),
    ("overtown", "Overtown", _K.RESIDENTIAL, 25.7880, -80.2000),
    # North of downtown
    ("edgewater", "Edgewater", _K.RESIDENTIAL, 25.8010, -80.1885),
    ("wynwood", "Wynwood", _K.LEISURE, 25.8010, -80.1990),
    ("midtown", "Midtown Miami", _K.MALL, 25.8075, -80.1935),
    ("design", "Design District", _K.MALL, 25.8135, -80.1935),
    ("little_haiti", "Little Haiti", _K.RESIDENTIAL, 25.8270, -80.1925),
    ("mimo", "MiMo District", _K.LEISURE, 25.8340, -80.1835),
    # West
    ("health", "Health District", _K.BUSINESS, 25.7900, -80.2130),
    ("allapattah", "Allapattah Station", _K.TRANSIT, 25.8110, -80.2235),
    ("ballpark", "Ballpark District", _K.LEISURE, 25.7781, -80.2197),
    ("calle_ocho", "Calle Ocho", _K.LEISURE, 25.7656, -80.2195),
    ("little_havana", "Little Havana West", _K.RESIDENTIAL, 25.7705, -80.2400),
    ("grapeland", "Grapeland Heights", _K.RESIDENTIAL, 25.7915, -80.2460),
    ("airport", "Miami Airport Station", _K.TRANSIT, 25.7975, -80.2590),
    ("blue_lagoon", "Blue Lagoon Offices", _K.BUSINESS, 25.7810, -80.2640),
    # South
    ("the_roads", "The Roads", _K.RESIDENTIAL, 25.7535, -80.2050),
    ("shenandoah", "Shenandoah", _K.RESIDENTIAL, 25.7555, -80.2270),
    ("vizcaya", "Vizcaya Station", _K.TRANSIT, 25.7495, -80.2125),
    ("grove_stn", "Coconut Grove Station", _K.TRANSIT, 25.7395, -80.2385),
    ("grove", "Coconut Grove Village", _K.LEISURE, 25.7280, -80.2425),
    ("dinner_key", "Dinner Key Waterfront", _K.PARK, 25.7285, -80.2340),
    ("douglas", "Douglas Road Station", _K.TRANSIT, 25.7325, -80.2560),
    ("miracle_mile", "Miracle Mile", _K.MALL, 25.7495, -80.2590),
    ("gables", "Coral Gables Homes", _K.RESIDENTIAL, 25.7380, -80.2710),
    ("um", "University of Miami", _K.UNIVERSITY, 25.7175, -80.2780),
    ("virginia_key", "Virginia Key Beach", _K.PARK, 25.7400, -80.1560),
    # Miami Beach and the bay
    ("south_pointe", "South Pointe Park", _K.PARK, 25.7660, -80.1340),
    ("alton5", "Fifth and Alton", _K.MALL, 25.7740, -80.1405),
    ("ocean_drive", "Ocean Drive", _K.LEISURE, 25.7795, -80.1315),
    ("flamingo", "Flamingo Park", _K.RESIDENTIAL, 25.7850, -80.1390),
    ("lincoln", "Lincoln Road", _K.MALL, 25.7907, -80.1360),
    ("convention", "Convention Center", _K.BUSINESS, 25.7955, -80.1335),
    ("venetian", "Venetian Islands", _K.RESIDENTIAL, 25.7905, -80.1620),
    ("mid_beach", "Mid-Beach", _K.RESIDENTIAL, 25.8135, -80.1245),
    ("north_beach", "North Beach", _K.RESIDENTIAL, 25.8540, -80.1215),
    ("bay_village", "North Bay Village", _K.RESIDENTIAL, 25.8475, -80.1540),
    # Junctions
    ("j_i95_395", "I-95 / I-395", _K.JUNCTION, 25.7878, -80.2055),
    ("j_i95_195", "I-95 / I-195", _K.JUNCTION, 25.8118, -80.2060),
    ("j_i95_79", "I-95 / 79th Street", _K.JUNCTION, 25.8465, -80.2085),
    ("j_i95_us1", "I-95 / US-1", _K.JUNCTION, 25.7515, -80.2085),
    ("j_836_27", "SR 836 / 27th Avenue", _K.JUNCTION, 25.7840, -80.2390),
    ("j_rick", "Rickenbacker Toll Plaza", _K.JUNCTION, 25.7475, -80.2015),
    ("j_watson", "Watson Island", _K.JUNCTION, 25.7860, -80.1755),
    ("j_bis36", "Biscayne / 36th Street", _K.JUNCTION, 25.8110, -80.1890),
    ("j_bis79", "Biscayne / 79th Street", _K.JUNCTION, 25.8465, -80.1840),
    ("j_alton41", "Alton / 41st Street", _K.JUNCTION, 25.8130, -80.1385),
]

_T = RoadType
_ROADS: list[tuple[str, str, str, RoadType]] = [
    # Highways
    ("j_i95_79", "j_i95_195", "I-95 North", _T.HIGHWAY),
    ("j_i95_195", "j_i95_395", "I-95 Midtown", _T.HIGHWAY),
    ("j_i95_395", "j_i95_us1", "I-95 Downtown", _T.HIGHWAY),
    ("j_i95_395", "j_836_27", "Dolphin Expressway East", _T.HIGHWAY),
    ("j_836_27", "blue_lagoon", "Dolphin Expressway West", _T.HIGHWAY),
    ("j_i95_395", "museum_park", "I-395", _T.HIGHWAY),
    ("j_i95_195", "j_bis36", "I-195", _T.HIGHWAY),
    # Causeways over the bay
    ("museum_park", "j_watson", "MacArthur Causeway West", _T.CAUSEWAY),
    ("j_watson", "alton5", "MacArthur Causeway East", _T.CAUSEWAY),
    ("edgewater", "venetian", "Venetian Causeway West", _T.CAUSEWAY),
    ("venetian", "lincoln", "Venetian Causeway East", _T.CAUSEWAY),
    ("j_bis36", "j_alton41", "Julia Tuttle Causeway", _T.CAUSEWAY),
    ("j_bis79", "bay_village", "JFK Causeway West", _T.CAUSEWAY),
    ("bay_village", "north_beach", "JFK Causeway East", _T.CAUSEWAY),
    ("j_rick", "virginia_key", "Rickenbacker Causeway", _T.CAUSEWAY),
    # Downtown and Brickell
    ("museum_park", "bayfront", "Biscayne Blvd Downtown", _T.ARTERIAL),
    ("museum_park", "mdc", "NE 2nd Avenue Downtown", _T.LOCAL),
    ("mdc", "bayfront", "NE 3rd Street", _T.LOCAL),
    ("mdc", "gov_center", "NW 1st Street", _T.LOCAL),
    ("bayfront", "brickell_city", "Brickell Avenue Bridge", _T.ARTERIAL),
    ("gov_center", "brickell_stn", "SW 2nd Avenue Bridge", _T.ARTERIAL),
    ("brickell_city", "brickell_stn", "SW 8th Street Brickell", _T.LOCAL),
    ("brickell_city", "brickell_fin", "Brickell Avenue", _T.ARTERIAL),
    ("brickell_stn", "brickell_fin", "SW 13th Street", _T.LOCAL),
    ("gov_center", "overtown", "NW 1st Avenue", _T.ARTERIAL),
    ("overtown", "j_i95_395", "NW 14th Street", _T.LOCAL),
    ("overtown", "museum_park", "NE 11th Street", _T.LOCAL),
    ("gov_center", "ballpark", "NW 7th Street / Flagler", _T.ARTERIAL),
    # North
    ("museum_park", "edgewater", "Biscayne Blvd Edgewater", _T.ARTERIAL),
    ("edgewater", "j_bis36", "Biscayne Blvd Midtown", _T.ARTERIAL),
    ("edgewater", "wynwood", "NE 20th Street", _T.LOCAL),
    ("overtown", "wynwood", "NW 2nd Avenue", _T.ARTERIAL),
    ("wynwood", "midtown", "NW 29th Street", _T.LOCAL),
    ("midtown", "j_bis36", "NE 36th Street", _T.LOCAL),
    ("midtown", "design", "NE 1st Avenue", _T.LOCAL),
    ("design", "j_bis36", "NE 38th Street", _T.LOCAL),
    ("design", "little_haiti", "NE 2nd Avenue North", _T.ARTERIAL),
    ("j_bis36", "mimo", "Biscayne Blvd North", _T.ARTERIAL),
    ("little_haiti", "mimo", "NE 62nd Street", _T.LOCAL),
    ("mimo", "j_bis79", "Biscayne Blvd MiMo", _T.ARTERIAL),
    ("little_haiti", "j_i95_79", "NW 54th Street / 7th Avenue", _T.ARTERIAL),
    ("j_i95_79", "j_bis79", "79th Street", _T.ARTERIAL),
    ("wynwood", "j_i95_195", "NW 5th Avenue", _T.LOCAL),
    # West
    ("health", "j_i95_395", "NW 12th Avenue Ramp", _T.ARTERIAL),
    ("health", "allapattah", "NW 12th Avenue North", _T.ARTERIAL),
    ("health", "ballpark", "NW 12th Avenue South", _T.ARTERIAL),
    ("health", "wynwood", "NW 20th Street", _T.ARTERIAL),
    ("allapattah", "j_i95_195", "NW 36th Street East", _T.ARTERIAL),
    ("allapattah", "airport", "NW 36th Street West", _T.ARTERIAL),
    ("ballpark", "calle_ocho", "SW 17th Avenue", _T.LOCAL),
    ("ballpark", "j_836_27", "NW 7th Street West", _T.ARTERIAL),
    ("calle_ocho", "brickell_stn", "SW 8th Street East", _T.ARTERIAL),
    ("calle_ocho", "little_havana", "SW 8th Street West", _T.ARTERIAL),
    ("calle_ocho", "shenandoah", "SW 16th Avenue", _T.LOCAL),
    ("little_havana", "j_836_27", "SW 27th Avenue North", _T.ARTERIAL),
    ("little_havana", "blue_lagoon", "Flagler Street West", _T.ARTERIAL),
    ("little_havana", "miracle_mile", "SW 37th Avenue North", _T.ARTERIAL),
    ("j_836_27", "grapeland", "NW 27th Avenue", _T.LOCAL),
    ("grapeland", "airport", "NW 21st Street", _T.ARTERIAL),
    ("airport", "blue_lagoon", "Le Jeune Road North", _T.ARTERIAL),
    ("blue_lagoon", "miracle_mile", "Le Jeune Road", _T.ARTERIAL),
    # South
    ("brickell_fin", "j_rick", "Brickell Avenue South", _T.ARTERIAL),
    ("j_rick", "j_i95_us1", "SW 26th Road", _T.LOCAL),
    ("brickell_stn", "the_roads", "SW 3rd Avenue", _T.ARTERIAL),
    ("the_roads", "j_i95_us1", "SW 15th Road", _T.LOCAL),
    ("the_roads", "shenandoah", "Coral Way East", _T.ARTERIAL),
    ("shenandoah", "miracle_mile", "Coral Way West", _T.ARTERIAL),
    ("j_i95_us1", "vizcaya", "US-1 Vizcaya", _T.ARTERIAL),
    ("vizcaya", "grove_stn", "US-1 Grove", _T.ARTERIAL),
    ("vizcaya", "dinner_key", "South Bayshore Drive", _T.ARTERIAL),
    ("shenandoah", "grove_stn", "SW 22nd Avenue", _T.LOCAL),
    ("grove_stn", "grove", "SW 27th Avenue South", _T.LOCAL),
    ("grove", "dinner_key", "Grand Avenue East", _T.LOCAL),
    ("grove_stn", "douglas", "US-1 Douglas", _T.ARTERIAL),
    ("grove", "douglas", "Grand Avenue West", _T.LOCAL),
    ("douglas", "miracle_mile", "Douglas Road", _T.ARTERIAL),
    ("douglas", "um", "US-1 South", _T.ARTERIAL),
    ("miracle_mile", "gables", "Granada Boulevard North", _T.LOCAL),
    ("gables", "douglas", "Bird Road", _T.LOCAL),
    ("gables", "um", "Granada Boulevard South", _T.LOCAL),
    # Miami Beach
    ("south_pointe", "alton5", "Alton Road South", _T.LOCAL),
    ("south_pointe", "ocean_drive", "Ocean Drive South", _T.LOCAL),
    ("alton5", "ocean_drive", "5th Street", _T.LOCAL),
    ("alton5", "flamingo", "Alton Road", _T.ARTERIAL),
    ("ocean_drive", "flamingo", "11th Street", _T.LOCAL),
    ("flamingo", "lincoln", "Meridian Avenue", _T.LOCAL),
    ("ocean_drive", "lincoln", "Collins Avenue South", _T.ARTERIAL),
    ("lincoln", "convention", "Washington Avenue", _T.LOCAL),
    ("convention", "mid_beach", "Collins Avenue", _T.ARTERIAL),
    ("lincoln", "j_alton41", "Alton Road North", _T.ARTERIAL),
    ("j_alton41", "mid_beach", "41st Street", _T.ARTERIAL),
    ("mid_beach", "north_beach", "Collins Avenue North", _T.ARTERIAL),
]

# Vans are parked in different parts of the city. A fleet of n vans always uses
# the first n entries, so fleet sizes 2-5 can be compared fairly.
_VAN_DEPOTS = ["gov_center", "lincoln", "miracle_mile", "design", "airport"]


@lru_cache(maxsize=1)
def load_miami() -> City:
    places = {pid: Place(pid, name, kind, lat, lon) for pid, name, kind, lat, lon in _PLACES}
    roads: dict[str, Road] = {}
    for a, b, name, road_type in _ROADS:
        road_id = f"{a}--{b}"
        if road_id in roads:
            raise ValueError(f"Duplicate road {road_id}")
        km = round(straight_line_km(places[a], places[b]) * DETOUR_FACTOR[road_type], 3)
        roads[road_id] = Road(road_id, a, b, name, road_type, km)
    return City("miami", "Miami (simplified)", places, roads, list(_VAN_DEPOTS))
