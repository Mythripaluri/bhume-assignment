from bhume import load, score
import geopandas as gpd
from shapely.affinity import translate
import statistics
from math import sqrt
from bhume import write_predictions
village = load("data/34855_vadnerbhairav_chandavad_nashik")
def _utm_for(geom):
    lon = geom.centroid.x
    return f"EPSG:{32600 + int((lon + 180) // 6) + 1}"


def area_score(map_area, recorded_area):
    if recorded_area is None or recorded_area <= 0:
        return 0.1

    ratio = map_area / recorded_area

def area_score(map_area, recorded_area):
    if recorded_area is None or recorded_area <= 0:
        return 0.1

    ratio = map_area / recorded_area

    diff = abs(ratio - 1.0)

    score = max(0.0, 1.0 - diff)

    return min(score, 1.0)


def shift_score(distance):
    if distance < 10:
        return 1.0
    elif distance < 20:
        return 0.8
    elif distance < 40:
        return 0.5
    else:
        return 0.2

def global_median_shift(village) -> tuple[gpd.GeoDataFrame, float]:

    if village.example_truths is None:
        raise ValueError(
            f"{village.slug} has no example_truths.geojson"
        )

    utm = _utm_for(village.example_truths.geometry.iloc[0])

    official_u = village.plots.to_crs(utm)
    truth_u = village.example_truths.to_crs(utm)

    dxs = []
    dys = []

    for pn in village.example_truths.index:

        if pn in official_u.index:

            official_centroid = official_u.loc[pn, "geometry"].centroid
            truth_centroid = truth_u.loc[pn, "geometry"].centroid

            dxs.append(truth_centroid.x - official_centroid.x)
            dys.append(truth_centroid.y - official_centroid.y)

    if not dxs:
        raise ValueError(
            "No overlapping plots between example truths and official plots"
        )

    mdx = statistics.median(dxs)
    mdy = statistics.median(dys)

    shift_distance = sqrt(mdx**2 + mdy**2)

    print(f"Median shift X: {mdx:.2f} m")
    print(f"Median shift Y: {mdy:.2f} m")
    print(f"Shift distance: {shift_distance:.2f} m")

    shifted = official_u.copy()

    shifted["geometry"] = shifted.geometry.apply(
        lambda g: translate(g, mdx, mdy)
    )

    preds = shifted.to_crs("EPSG:4326")

    preds["confidence"] = 0.5
    preds["status"] = preds["confidence"].apply( lambda c: "flagged" if c < 0.5 else "corrected")
    preds["method_note"] = (
        f"global median shift dx={mdx:.1f}m dy={mdy:.1f}m"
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
village.plots["area_score"] = village.plots.apply(
    lambda row: area_score(
        row["map_area_sqm"],
        row["recorded_area_sqm"],
    ),
    axis=1,
)
print(village.plots["recorded_area_sqm"].isna().sum())
valid = village.plots["recorded_area_sqm"] > 0

ratio = (
    village.plots.loc[valid, "map_area_sqm"]
    / village.plots.loc[valid, "recorded_area_sqm"]
)

print(ratio.describe())
print(ratio.describe())
print("\nArea Score Distribution:")
print(village.plots["area_score"].value_counts())

preds, shift_distance = global_median_shift(village)

shift_conf = shift_score(shift_distance)

print(f"\nShift confidence: {shift_conf}")

preds["confidence"] = (
    0.7 * village.plots["area_score"]
    + 0.3 * shift_conf
)

preds["confidence"] = preds["confidence"].clip(0, 1)

preds["status"] = preds["confidence"].apply(
    lambda c: "flagged" if c < 0.35 else "corrected"
)

preds.loc[
    preds["status"] == "flagged",
    "method_note",
] = "Low confidence - possible area mismatch"

print("\nStatus Counts:")
print(preds["status"].value_counts())

print("\nSample Predictions:")
print(
    preds[
        [
            "plot_number",
            "status",
            "confidence",
        ]
    ].head()
)
print("\n")
print(score(preds, village))
write_predictions("data/34855_vadnerbhairav_chandavad_nashik/predictions.geojson", preds,)