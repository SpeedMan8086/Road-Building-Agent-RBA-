# JP-P01 • Proposed reference-only pilot, blocked

**No acquisition or processing approval.** No payload acquired. The pilot is a
target for a rights review. It cannot be authorized for retrieval from the
information currently available.

## Documentation review on 2026-12-14

Cloud HTTPS CONNECT returned 403 before any page content at each official
documentation entry point below. No new network permission requested.
These are review leads only. No product-specific terms were verified.

- [GSI Fundamental Geospatial Data](https://www.gsi.go.jp/kiban/)
- [GSI usage guidance](https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html)
- [GSI download service](https://fgd.gsi.go.jp/download/menu.php)

Ask a permitted reviewer to record dated official specification and terms
URLs, versions, text digests, product identifier, availability and release
date. Check survey-product approval obligations, third-party exceptions,
automated access, derivative use, attribution wording, local retention,
commercial use and restrictions on transfer. Public availability confers
no approval. No Google or YouTube extraction, imagery, third-party scraping,
accounts, automated retrieval or license acceptance is included.

## Proposed extent and source schedule

Study the Gyoko-dori approach west of Tokyo Station, separate from Hakone.
Planning rectangle in WGS84 longitude/latitude degrees, west 139.7625,
east 139.7655, south 35.6810, north 35.6827. Proposed sampling transect
(139.7650,35.6814) to (139.7630,35.6820), approximately 193 m by local
scale. These are proposal coordinates only. Road intersection, precise
alignment, safety, public access, data availability and tile containment
need confirmation. Use this compact urban test to compare terrain against
independent deck measurements and expose mismatches. If the transect or
coverage fails, stop and resubmit. No production endpoints selected.

| Proposed source | Intended role | Required proof before approval |
| --- | --- | --- |
| GSI Fundamental Geospatial Data DEM5A, nominal 5 m candidate, one covering XML/GML extract | Elevation sampling only | Official product code, mesh ID, release and survey dates, XML profile, cell semantics, accuracy class, nodata, acquisition and reuse terms |
| CEO-supplied JP-P01 controls v1, separate licensed CSV tables | Explicit physical left/right edges, reference axis, independently measured Z | Written source rights, acquisition epoch, instrument and method, bounds, error budget, owner and transfer restrictions |
| Optional future GSI ortho or licensed survey vectors | Corroborate plan features only | Separate product, date, scale, geometry definition, occlusion checks, license and CEO decision. Excluded here. |

Product availability, edition, accuracy, exact file sizes, official CRS,
height realization and license remain **unknown**. Require provider metadata
including datum and epoch, horizontal axes and units, possible JGD2011 or
JGD2024 definitions, reference epoch corrections, and evidence of applicable
height revision and benchmark. If projected, require exact Japan Plane
Rectangular zone and axis definitions. Do not treat WGS84 as interchangeable,
assume east-first ordering, or use a guessed geoid. Japanese elevations and
ellipsoidal heights need a separately validated common reference. The
synthetic XML dialect and LAB-Z do not implement these conversions.

Request at least three noncollinear independent controls spanning the area
and two held-out checkpoints, plus leveled benchmarks and signed cross
sections at both ends and at each change in grade, width and banking.
Include uncertainty and registration thresholds before fitting. Never treat
markings, a terrain model or inferred profiles as verified asphalt.
Without credible controls, only separately authorized raster inspection
may proceed. Without both independent edges and elevations no road claim.

## Two decisions for the CEO

1. **Acquisition request JP-P01-A, pending final schedule.** After review,
   approve or deny one manual, zero-cost, local-only receipt by a named
   operator of the identified DEM5A extract and separately listed founder
   controls inside the rectangle. Attach exact filenames, products, editions,
   URLs or approved local delivery, grants, bounds, expiry and attribution.
   No larger enclosing tile without new approval. Planning estimate 1–10 MiB
   DEM XML, under 1 MiB controls, 64 MiB private workspace cap. No archives
   accepted. Revise intake limits only through separate review. Check sizes,
   hash into read-only quarantine, record origin, operator, UTC and SHA-256.
   Do not decode, derive or transfer under this grant.
2. **Processing request JP-P01-B, pending receipt.** Approve or deny exact
   quarantined hashes, validated provider adapter and CRS profile, scope,
   control tolerances, named workstation and permitted operations of
   inspection, registration, sampling and private comparison reporting.
   Exclude Blender construction, publication, raw redistribution, Cloud
   upload and commercial reuse. Require the exact provider credit, product,
   edition and modification notice on all permitted derivatives. No specific
   attribution wording is assumed. Propose deletion within 30 days of receipt
   or earlier on expiry/revocation with recorded disposal, subject to stricter
   rights. Confirm retention separately for logs and reports.

Record decisions, identity, terms, expiry, byte and operation budgets
separately. Any missing field, incompatible term, new edition or changed
area blocks the corresponding action until resubmission. Neither decision
is requested as a blanket authorization. No fee authorized.
