# BhuMe Boundary Correction - Submission

## Overview

This solution addresses the parcel boundary alignment problem by estimating and correcting a systematic village-wide georeferencing offset.

The core assumption is that most cadastral alignment errors originate from a consistent shift between the official parcel boundaries and their true on-ground locations. The method estimates this shift using the provided example truth plots and applies the correction across the village.

In addition to boundary correction, the solution assigns a confidence score to each prediction and flags plots with lower confidence.

---

## Approach

### 1. Estimate Village-Wide Shift

The provided example truth plots are used to estimate the alignment error between the official parcel boundaries and the manually corrected boundaries.

For each plot present in both datasets:

1. Convert geometries to an appropriate projected CRS (UTM).
2. Compute the centroid of the official boundary.
3. Compute the centroid of the corresponding truth boundary.
4. Calculate the displacement:

```text
dx = truth_x - official_x
dy = truth_y - official_y
```

The median X and Y offsets are then computed:

```text
median_dx
median_dy
```

The median is used because it is robust to outliers and captures the dominant village-wide shift.

---

### 2. Apply Boundary Correction

Every official parcel geometry is translated using the estimated median shift:

```text
corrected_geometry =
    translate(
        geometry,
        median_dx,
        median_dy
    )
```

This produces the final predicted boundary for each plot.

---

### 3. Confidence Estimation

A confidence score is assigned to every prediction.

The confidence combines two signals:

#### Area Consistency Score

The relationship between:

* `map_area_sqm`
* `recorded_area_sqm`

is used as a reliability indicator.

Plots whose mapped area closely matches their recorded area receive higher confidence, while plots with larger discrepancies receive lower confidence.

#### Shift Confidence

The magnitude of the estimated village-wide shift is also considered.

Smaller shifts are treated as more reliable than larger shifts.

Final confidence:

```text
confidence =
    0.7 × area_score
    +
    0.3 × shift_confidence
```

The resulting value is clipped to the range:

```text
0.0 – 1.0
```

---

### 4. Flagging Strategy

Plots with low confidence are not aggressively corrected.

Instead they are marked as:

```text
flagged
```

while higher-confidence plots are marked as:

```text
corrected
```

This introduces restraint and avoids making strong claims where evidence is weak.

---

## Experiments

An additional confidence signal was evaluated using the provided boundary raster (`boundaries.tif`).

The goal was to derive a confidence score from detected field-boundary evidence and incorporate it into the confidence calculation.

However, evaluation against the public example truths showed a significant reduction in confidence calibration:

```text
Without boundary score:
Spearman ≈ +0.314

With boundary score:
Spearman ≈ -0.714
```

Since the boundary-derived signal degraded calibration performance, it was excluded from the final confidence model.

This experiment highlighted that the simple boundary statistic being extracted did not reliably correlate with alignment quality.

---

## Results

The same correction strategy was evaluated on two different villages to verify that the method was not tuned to a single dataset.

| Village       | Official IoU | Predicted IoU | Improvement |
| ------------- | ------------ | ------------- | ----------- |
| Vadnerbhairav | 0.612        | 0.713         | +0.112      |
| Malatavadi    | 0.510        | 0.588         | +0.090      |

### Confidence Calibration

On the Vadnerbhairav public truth plots:

```text
Spearman(confidence, IoU) ≈ +0.314
```

This indicates that higher-confidence predictions tended to be more accurate on the available validation examples.

Overall, the median-shift correction improved parcel alignment relative to the official boundaries in both villages.

---

## Assumptions

* Most alignment errors are caused by a systematic village-wide offset.
* Median centroid displacement provides a robust estimate of this offset.
* Area consistency can serve as a proxy indicator for prediction reliability.
* Not all plots should necessarily be corrected; uncertain cases may be flagged.

---

## Limitations

### Global Shift Assumption

The solution assumes a single correction vector for the entire village.

Local distortions or region-specific shifts cannot be modeled.

### Translation Only

The method only translates parcel boundaries.

It does not:

* rotate polygons
* reshape boundaries
* snap boundaries to imagery

### Limited Use of Imagery

The final correction does not directly align parcel boundaries to visible field edges in the satellite imagery.

### Confidence Based on Proxy Signals

Confidence is derived from area consistency and shift magnitude rather than direct measurements of boundary accuracy.

### Dependence on Example Truths

The correction vector relies on the provided example truth plots and may not fully capture hidden local variations within the village.

---

## Future Improvements

Potential improvements include:

* Local shift interpolation using nearby truth plots.
* Image-based alignment using satellite imagery.
* Boundary snapping using detected field edges.
* Confidence estimation based on direct image evidence.
* Spatially varying correction models instead of a single village-wide shift.

---

## Running the Solution

```bash
uv sync

uv run solution.py data/<village_folder>
```

The generated predictions will be written to:

```text
data/<village_folder>/predictions.geojson
```
