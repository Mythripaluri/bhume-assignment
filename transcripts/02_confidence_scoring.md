# Confidence Scoring Design

## Objective

Develop a confidence score for each corrected parcel and identify uncertain predictions.

## Discussion

The assignment requires confidence values in addition to corrected geometries.

Several confidence signals were explored.

### Area Consistency

The dataset provides:

* map_area_sqm
* recorded_area_sqm

The assumption was that parcels whose mapped area closely matches their recorded area are more reliable.

An area score was computed based on the difference between the two values.

### Shift Confidence

The magnitude of the estimated village-wide shift was also considered.

Smaller shifts were treated as more reliable than larger shifts.

### Final Formula

confidence =
0.7 × area_score
+
0.3 × shift_confidence

Confidence values were clipped to the range [0, 1].

## Flagging Strategy

Plots with confidence below 0.5 were marked as:

flagged

Higher confidence plots were marked as:

corrected

## Outcome

The final model produced calibrated confidence values while maintaining a simple and interpretable scoring mechanism.
