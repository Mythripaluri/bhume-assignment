# Boundary Raster Experiments

## Objective

Evaluate whether boundaries.tif could improve confidence estimation.

## Discussion

The assignment provides a boundary raster containing automatically detected field-boundary hints.

I experimented with extracting a boundary-based confidence signal from this raster.

The process involved:

1. Loading boundaries.tif.
2. Extracting raster windows around parcel geometries.
3. Computing a boundary score from raster values.
4. Incorporating this score into confidence estimation.

### Experiment

The boundary score was added as an additional confidence signal.

### Results

Without boundary score:

Spearman ≈ +0.314

With boundary score:

Spearman ≈ -0.714

## Conclusion

The boundary-derived signal significantly reduced confidence calibration quality.

This suggested that the simple raster statistic being extracted did not reliably correlate with actual parcel alignment accuracy.

## Decision

The boundary score was excluded from the final confidence model.

This decision was based on measured validation results rather than intuition.
