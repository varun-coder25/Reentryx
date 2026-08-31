import math
import os
import json

from validation.falcon9_case import (
    get_falcon9_validation_mission
)

from physics.component_fragments import (
    run_component_fragmentation
)

from physics.fragment_trajectory import (
    propagate_all_fragments
)

from physics.trajectory import (
    simulate_reentry
)

from physics.impact_location import (
    calculate_all_impact_locations
)


VALIDATION_MEAN_ERROR_KM = 456.62


def get_trajectory_history(
    trajectory
):
    """
    Extract trajectory points.
    """

    if isinstance(
        trajectory,
        list
    ):
        return trajectory

    if isinstance(
        trajectory,
        dict
    ):
        return trajectory.get(
            "history",
            trajectory.get(
                "trajectory",
                []
            )
        )

    return []


def build_map_data():
    """
    Run the complete physics pipeline and prepare
    data for the interactive map.
    """

    mission = (
        get_falcon9_validation_mission()
    )

    (
        mission,
        breakup_point,
        separation_results,
        fragments
    ) = run_component_fragmentation(
        mission
    )

    parent_trajectory = (
        simulate_reentry(
            mission
        )
    )

    fragment_results = (
        propagate_all_fragments(
            fragments,
            breakup_point
        )
    )

    impact_data = (
        calculate_all_impact_locations(
            mission,
            fragment_results,
            parent_trajectory,
            breakup_point
        )
    )

    impact_locations = (
        impact_data[
            "locations"
        ]
    )

    breakup_position = (
        impact_data.get(
            "breakup_position"
        )
    )

    bearing = (
        impact_data.get(
            "bearing_deg"
        )
    )

    return {
        "mission":
            mission,

        "breakup_point":
            breakup_point,

        "breakup_position":
            breakup_position,

        "bearing":
            bearing,

        "parent_trajectory":
            parent_trajectory,

        "fragments":
            fragments,

        "fragment_results":
            fragment_results,

        "impact_locations":
            impact_locations
    }


def parent_track_data(
    parent_trajectory
):
    """
    Convert internal radian coordinates to
    Leaflet degree coordinates.
    """

    history = (
        get_trajectory_history(
            parent_trajectory
        )
    )

    track = []

    for point in history:

        if (
            "latitude" not in point
            or
            "longitude" not in point
        ):
            continue

        latitude = math.degrees(
            float(
                point["latitude"]
            )
        )

        longitude = math.degrees(
            float(
                point["longitude"]
            )
        )

        track.append([
            latitude,
            longitude
        ])

    return track


def fragment_data(
    fragments
):
    """
    Extract useful fragment information.
    """

    result = []

    for fragment in fragments:

        component = getattr(
            fragment,
            "component_name",
            "Unknown"
        )

        mass = getattr(
            fragment,
            "mass_kg",
            getattr(
                fragment,
                "mass",
                None
            )
        )

        area = getattr(
            fragment,
            "effective_area_m2",
            getattr(
                fragment,
                "area_m2",
                None
            )
        )

        result.append({
            "component":
                component,

            "mass":
                mass,

            "area":
                area
        })

    return result


def create_html(
    data,
    output_file
):
    """
    Generate interactive Leaflet map.
    """

    mission = data[
        "mission"
    ]

    breakup_position = data[
        "breakup_position"
    ]

    parent_trajectory = data[
        "parent_trajectory"
    ]

    fragments = data[
        "fragments"
    ]

    impact_locations = data[
        "impact_locations"
    ]

    track = parent_track_data(
        parent_trajectory
    )

    impacts = []

    for location in impact_locations:

        if not isinstance(
            location,
            dict
        ):
            continue

        if not location.get(
            "impact",
            False
        ):
            continue

        if (
            location.get(
                "latitude"
            ) is None
            or
            location.get(
                "longitude"
            ) is None
        ):
            continue

        impacts.append({

            "component":
                location.get(
                    "component",
                    "Unknown"
                ),

            "latitude":
                float(
                    location["latitude"]
                ),

            "longitude":
                float(
                    location["longitude"]
                ),

            "downrange_km":
                float(
                    location.get(
                        "downrange_km",
                        0.0
                    )
                ),

            "velocity":
                float(
                    location.get(
                        "impact_velocity_km_s",
                        0.0
                    )
                ),

            "flight_time":
                float(
                    location.get(
                        "flight_time_s",
                        0.0
                    )
                )
        })

    if breakup_position is None:

        breakup = [
            track[0][0],
            track[0][1]
        ]

    else:

        breakup = [
            float(
                breakup_position[
                    "latitude"
                ]
            ),

            float(
                breakup_position[
                    "longitude"
                ]
            )
        ]

    track_json = json.dumps(
        track
    )

    impacts_json = json.dumps(
        impacts
    )

    fragments_json = json.dumps(
        fragment_data(
            fragments
        ),
        default=str
    )

    html = f"""
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">

<title>
Falcon 9 Debris Footprint
</title>

<meta
name="viewport"
content="width=device-width, initial-scale=1.0">

<link
rel="stylesheet"
href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">

<style>

html,
body {{
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    font-family: Arial, sans-serif;
}}

#header {{
    height: 108px;
    padding: 12px 18px;
    box-sizing: border-box;
    background: #111827;
    color: white;
}}

#header h2 {{
    margin: 0 0 5px 0;
}}

#header p {{
    margin: 0 0 7px 0;
    font-size: 13px;
}}

.warning {{
    display: inline-block;
    padding: 4px 9px;
    border-radius: 4px;
    background: #92400e;
    font-size: 11px;
    font-weight: bold;
}}

#map {{
    width: 100%;
    height: calc(100vh - 108px);
}}

.panel {{
    background: white;
    padding: 12px 14px;
    border-radius: 7px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.25);
    line-height: 1.5;
}}

.warning-panel {{
    max-width: 350px;
    background: #fff7ed;
    border-left: 5px solid #ea580c;
    padding: 12px 14px;
    border-radius: 6px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    line-height: 1.45;
}}

</style>

</head>

<body>

<div id="header">

<h2>
Falcon 9 Re-entry Debris Footprint
</h2>

<p>
{mission.name}
</p>

<span class="warning">
REDUCED-ORDER MODEL — NOT CERTIFICATION-GRADE
</span>

</div>

<div id="map"></div>

<script
src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js">
</script>

<script>

const track =
    {track_json};

const impacts =
    {impacts_json};

const fragments =
    {fragments_json};

const breakup =
    {json.dumps(breakup)};

const validationErrorKm =
    {VALIDATION_MEAN_ERROR_KM};


// ---------------------------------------------------------
// Map
// ---------------------------------------------------------

const map =
    L.map(
        'map'
    ).setView(
        breakup,
        6
    );


// ---------------------------------------------------------
// OpenStreetMap
// ---------------------------------------------------------

L.tileLayer(
    'https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',
    {{
        maxZoom: 18,
        attribution:
            '&copy; OpenStreetMap contributors'
    }}
).addTo(
    map
);


// ---------------------------------------------------------
// Parent trajectory
// ---------------------------------------------------------

if (
    track.length > 1
) {{

    L.polyline(
        track,
        {{
            weight: 3,
            opacity: 0.8
        }}
    )
    .bindPopup(
        '<b>Modeled Parent Re-entry Trajectory</b>'
    )
    .addTo(
        map
    );

}}


// ---------------------------------------------------------
// Breakup
// ---------------------------------------------------------

L.circleMarker(
    breakup,
    {{
        radius: 9,
        weight: 3
    }}
)
.bindPopup(
    '<b>BREAKUP POINT</b>' +
    '<br>Latitude: ' +
    breakup[0].toFixed(4) +
    '°' +
    '<br>Longitude: ' +
    breakup[1].toFixed(4) +
    '°'
)
.addTo(
    map
);


// ---------------------------------------------------------
// Impact locations
// ---------------------------------------------------------

const impactPoints = [];

for (
    const impact of impacts
) {{

    const position = [
        impact.latitude,
        impact.longitude
    ];

    impactPoints.push(
        position
    );

    // Marker

    L.circleMarker(
        position,
        {{
            radius: 8,
            weight: 2
        }}
    )
    .bindPopup(

        '<b>' +
        impact.component +
        '</b>' +

        '<br><br>' +

        '<b>Status:</b> IMPACT' +

        '<br><b>Latitude:</b> ' +
        impact.latitude.toFixed(4) +
        '°' +

        '<br><b>Longitude:</b> ' +
        impact.longitude.toFixed(4) +
        '°' +

        '<br><b>Downrange:</b> ' +
        impact.downrange_km.toFixed(1) +
        ' km' +

        '<br><b>Impact velocity:</b> ' +
        impact.velocity.toFixed(3) +
        ' km/s' +

        '<br><b>Flight time:</b> ' +
        impact.flight_time.toFixed(1) +
        ' s'

    )
    .addTo(
        map
    );


    // Validation error envelope

    L.circle(
        position,
        {{
            radius:
                validationErrorKm * 1000.0,

            weight: 1,

            fillOpacity: 0.05,

            opacity: 0.35
        }}
    )
    .bindPopup(

        '<b>Validation Error Envelope</b>' +

        '<br><br>' +

        'Radius: approximately ' +

        validationErrorKm.toFixed(1) +

        ' km' +

        '<br><br>' +

        'This represents the mean geographic ' +
        'trajectory error measured during validation.' +

        '<br><br>' +

        '<b>It is NOT a probability or confidence interval.</b>'

    )
    .addTo(
        map
    );

}}


// ---------------------------------------------------------
// Approximate fragment footprint
// ---------------------------------------------------------

if (
    impactPoints.length > 1
) {{

    L.polygon(
        impactPoints,
        {{
            weight: 2,
            fillOpacity: 0.08,
            dashArray: '6,6'
        }}
    )
    .bindPopup(

        '<b>Approximate Fragment Footprint</b>' +

        '<br><br>' +

        'This polygon connects the modeled fragment ' +
        'impact points.' +

        '<br><br>' +

        'It is not a probability contour.'

    )
    .addTo(
        map
    );

}}


// ---------------------------------------------------------
// Fit map to the actual modeled region
// ---------------------------------------------------------

const bounds = [
    breakup
];

for (
    const point of impactPoints
) {{

    bounds.push(
        point
    );

}}

if (
    bounds.length > 1
) {{

    map.fitBounds(
        bounds,
        {{
            padding: [60, 60],
            maxZoom: 7
        }}
    );

}}


// ---------------------------------------------------------
// Summary
// ---------------------------------------------------------

const info =
    L.control(
        {{
            position: 'topright'
        }}
    );

info.onAdd =
    function() {{

        const div =
            L.DomUtil.create(
                'div',
                'panel'
            );

        div.innerHTML =

            '<b>Fragment Summary</b>' +

            '<br>Fragments: ' +
            fragments.length +

            '<br>Ground impacts: ' +
            impacts.length +

            '<br>Validation error: ' +
            validationErrorKm.toFixed(1) +
            ' km';

        return div;

    }};

info.addTo(
    map
);


// ---------------------------------------------------------
// Warning
// ---------------------------------------------------------

const warning =
    L.control(
        {{
            position: 'topleft'
        }}
    );

warning.onAdd =
    function() {{

        const div =
            L.DomUtil.create(
                'div',
                'warning-panel'
            );

        div.innerHTML =

            '<b>⚠ Reduced-order prediction</b>' +

            '<br><br>' +

            'The impact points are model predictions.' +

            '<br><br>' +

            'The circles visualize the geographic error ' +
            'measured during validation.' +

            '<br><br>' +

            'They are not certified exclusion zones ' +
            'or probability-of-impact regions.';

        return div;

    }};

warning.addTo(
    map
);

</script>

</body>

</html>
"""

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(
            html
        )


def main():

    print(
        "\nGENERATING DEBRIS FOOTPRINT MAP"
    )

    print(
        "=" * 80
    )

    data = build_map_data()

    output_file = os.path.join(
        os.getcwd(),
        "falcon9_debris_map.html"
    )

    create_html(
        data,
        output_file
    )

    impact_count = sum(
        1
        for location
        in data["impact_locations"]
        if (
            isinstance(
                location,
                dict
            )
            and
            location.get(
                "impact",
                False
            )
        )
    )

    print()

    print(
        "Map generated successfully."
    )

    print(
        f"Output: {output_file}"
    )

    print()

    print(
        f"Fragments: "
        f"{len(data['fragments'])}"
    )

    print(
        f"Impact locations: "
        f"{impact_count}"
    )

    print()

    print(
        "Validation-derived uncertainty:"
    )

    print(
        f"{VALIDATION_MEAN_ERROR_KM:.2f} km "
        "mean geographic trajectory error"
    )


if __name__ == "__main__":

    main()