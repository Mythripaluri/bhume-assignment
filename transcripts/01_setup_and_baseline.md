# Setup and Baseline Implementation

## Objective

Understand the starter kit, run the provided baseline, and establish an initial solution for parcel boundary correction.

## Discussion

I first set up the BhuMe starter kit using uv and verified that all required dependencies were installed successfully.

The village dataset contained:

* input.geojson
* imagery.tif
* boundaries.tif
* example_truths.geojson

After running the provided quickstart example, I analyzed the baseline implementation in `global_median_shift()`.

The baseline computes the centroid difference between official parcel boundaries and example truth boundaries, estimates a median village-wide shift, and applies the same translation to all plots.

Key observations:

* The majority of plots appeared to have a consistent offset.
* A village-wide shift could provide a meaningful improvement.
* The median offset is robust to outliers.

## Decision

Use the global median shift approach as the foundation of the final solution.

## Outcome

Implemented a solution that:

1. Computes centroid offsets.
2. Calculates median X and Y displacement.
3. Applies the shift to every parcel.
4. Generates valid predictions.geojson output.

The baseline already produced measurable IoU improvements over the official parcel boundaries.
