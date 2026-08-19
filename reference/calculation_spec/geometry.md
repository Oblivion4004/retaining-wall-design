# Geometry Specification

## Status

- VERIFIED FROM EXCEL: wall height, base datum, and top-of-wall elevation are treated as the primary vertical reference for the domain model.
- UNVERIFIED: the exact sign convention for toe/heel orientation and the precise definition of wall thickness at the top and base are not yet confirmed from the legacy workbook.
- DESIGN ASSUMPTION: the model uses a simple vertical coordinate system where elevation 0.0 is the base datum and the wall top is at the declared wall height.

## Coordinate convention

- Wall height datum: elevation 0.0 at the base datum; the top of the wall is at elevation equal to the wall height.
- Foundation/base datum: the base datum is the reference for support elevations and groundwater elevation.
- Support elevation datum: support elevations are measured from the same base datum, so a support at 4.0 means 4.0 m above the base datum.
- Toe direction: the model does not yet define a signed toe/heel orientation; it only records toe and heel lengths as scalar dimensions.
- Heel direction: same as toe direction; orientation is not yet encoded in the domain model.
- Wall thickness definition: top thickness and base thickness are stored as scalar dimensions and are not yet tied to any geometric relationship.
- Base width definition: base width is a scalar horizontal dimension measured across the base footprint.
- Base thickness definition: base thickness is the vertical thickness of the base slab and is not yet tied to the foundation depth.

## Notes

The geometry model intentionally does not invent relationships between height, base width, toe length, heel length, top thickness, or base thickness. Those relationships will be introduced later only when they are verified from the legacy Excel or from the governing design code.

## Domain convention for support boundaries

- Support elevations at 0.0 or at the wall height are accepted as geometric boundaries.
- The segment generator is deterministic and does not emit zero-length segments.
- Geometric wall segments are defined by support elevations and the wall top; they are not effective structural lengths.
