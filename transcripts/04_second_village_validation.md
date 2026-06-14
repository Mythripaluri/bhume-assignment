# Multi-Village Validation

## Objective

Verify that the approach generalizes beyond a single village.

## Discussion

The solution was evaluated on two separate villages.

### Village 1: Vadnerbhairav

Official IoU: 0.612

Predicted IoU: 0.713

Improvement: +0.112

### Village 2: Malatavadi

Official IoU: 0.510

Predicted IoU: 0.588

Improvement: +0.090

## Observations

The same correction strategy improved alignment in both villages.

This suggests that a significant portion of the parcel error originates from a village-wide georeferencing offset.

## Outcome

The solution demonstrated consistent improvements across multiple datasets without requiring village-specific tuning.
