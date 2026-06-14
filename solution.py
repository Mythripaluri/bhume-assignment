from pathlib import Path
from math import sqrt
import statistics
import sys
import geopandas as gpd
from shapely.affinity import translate
from bhume import load, score, write_predictions

VILLAGE_PATH = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "data/34855_vadnerbhairav_chandavad_nashik"
)

village = load(VILLAGE_PATH)

def _utm_for(geom):
    """Return suitable UTM CRS for metric operations."""
    lon = geom.centroid.x
    return f"EPSG:{32600 + int((lon + 180) // 6) + 1}"


def area_score(map_area, recorded_area):
    """
    Area consistency score between map area
    and recorded area.
    """

    if recorded_area is None or recorded_area <= 0:
        return 0.1

    ratio = map_area / recorded_area

    diff = abs(ratio - 1.0)

    return max(0.0, min(1.0, 1.0 - diff))


def shift_score(distance):
    """
    Confidence based on magnitude
    of estimated village shift.
    """

    if distance < 10:
        return 1.0
    elif distance < 20:
        return 0.8
    elif distance < 40:
        return 0.5
    else:
        return 0.2

def global_median_shift(
    village,
) -> tuple[gpd.GeoDataFrame, float]:

    if village.example_truths is None:
        raise ValueError(
            f"{village.slug} has no example_truths.geojson"
        )

    utm = _utm_for(
        village.example_truths.geometry.iloc[0]
    )

    official_u = village.plots.to_crs(utm)
    truth_u = village.example_truths.to_crs(utm)

    dxs = []
    dys = []

    for plot_number in village.example_truths.index:

        if plot_number not in official_u.index:
            continue

        official_centroid = (
            official_u.loc[
                plot_number,
                "geometry"
            ].centroid
        )

        truth_centroid = (
            truth_u.loc[
                plot_number,
                "geometry"
            ].centroid
        )

        dxs.append(
            truth_centroid.x - official_centroid.x
        )

        dys.append(
            truth_centroid.y - official_centroid.y
        )

    if not dxs:
        raise ValueError(
            "No overlapping plots between "
            "example truths and official plots"
        )

    median_dx = statistics.median(dxs)
    median_dy = statistics.median(dys)

    shift_distance = sqrt(
        median_dx**2 + median_dy**2
    )

    print(f"\nMedian shift X: {median_dx:.2f} m")
    print(f"Median shift Y: {median_dy:.2f} m")
    print(f"Shift distance: {shift_distance:.2f} m")

    shifted = official_u.copy()

    shifted["geometry"] = shifted.geometry.apply(
        lambda g: translate(
            g,
            median_dx,
            median_dy,
        )
    )

    preds = shifted.to_crs("EPSG:4326")

    preds["confidence"] = 0.5
    preds["status"] = "corrected"
    preds["method_note"] = (
        f"global median shift "
        f"dx={median_dx:.1f}m "
        f"dy={median_dy:.1f}m"
    )

    return (
        preds[
            [
                "plot_number",
                "status",
                "confidence",
                "method_note",
                "geometry",
            ]
        ],
        shift_distance,
    )

village.plots["area_score"] = (
    village.plots.apply(
        lambda row: area_score(
            row["map_area_sqm"],
            row["recorded_area_sqm"],
        ),
        axis=1,
    )
)

print(
    "\nMissing recorded areas:",
    village.plots["recorded_area_sqm"]
    .isna()
    .sum(),
)

print("\nArea Score Statistics:")
print(
    village.plots["area_score"]
    .describe()
)

preds, shift_distance = (
    global_median_shift(village)
)

shift_conf = shift_score(
    shift_distance
)

print(
    f"\nShift confidence: "
    f"{shift_conf:.2f}"
)

preds["confidence"] = (
    0.7 * village.plots["area_score"]
    + 0.3 * shift_conf
)

preds["confidence"] = (
    preds["confidence"]
    .clip(0, 1)
)

preds["status"] = preds[
    "confidence"
].apply(
    lambda c:
    "corrected"
    if c >= 0.5
    else "flagged"
)

preds.loc[
    preds["status"] == "flagged",
    "method_note",
] = (
    "Low confidence - "
    "possible area mismatch"
)
preds.loc[
    preds["status"] == "flagged",
    "method_note",
] = (
    "Low confidence - "
    "possible area mismatch"
)

flagged_ids = preds.index[
    preds["status"] == "flagged"
]

preds.loc[
    flagged_ids,
    "geometry"
] = village.plots.loc[
    flagged_ids,
    "geometry"
]

print("\nStatus Counts:")
print(
    preds["status"]
    .value_counts()
)

print("\nConfidence Statistics:")
print(
    preds["confidence"]
    .describe()
)

flagged_pct = round(
    (
        (preds["status"] == "flagged")
        .sum()
        / len(preds)
    )
    * 100,
    2,
)

print(
    f"\nFlagged Percentage: "
    f"{flagged_pct}%"
)

print("\nPublic Truth Evaluation:")
print(score(preds, village))

output_path = write_predictions(
    Path(VILLAGE_PATH)
    / "predictions.geojson",
    preds,
)

print(
    f"\nSaved predictions: "
    f"{output_path}"
)