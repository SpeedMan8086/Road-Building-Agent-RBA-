# ENG-009 qualification specification 1 • synthetic only

A. Require separate trusted receipt and processing grants, exact hashes
and metadata. Unknown, expired, revoked, out-of-area or redistribution
requests must fail before opening content. Reject altered bytes before
parsing. No archives, external links, DTDs, unknown fields or alternate paths.

B. controls.json is [longitude degrees, latitude degrees, WGS84 ellipsoid
height m] paired with east, north, up m. Origin (140,35,50). First three
are controls, final two held out. Independent offline PROJ 9.6.0 reference
via proj_trans, forward for controls, inverse for synthetic survey CSV.

    +proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad +step +proj=cart +ellps=WGS84 +step +proj=topocentric +ellps=WGS84 +lat_0=35 +lon_0=140 +h_0=50

Expect ENU and inverse height errors <=1e-7 m and angular error <=1e-10
degrees (double precision cancellation at Earth radius). Translate ENU
XY by (100,200) then use ENG-008 ties and held-outs to map sheet to
Blender (200-N,E-100). Registration residual <=1e-8 m. Reopened XY
roundtrip <=1e-5 m and inverse lon/lat <=2e-10 degrees at 40 m scale
(float32 spacing under 4 micrometers). Tangent up is zero for survey,
never the road height. Heights exclusively from levels.csv in LAB-Z.

C. Representative XML only. Split ENG-008 grid at E=120, agreeing
overlap. Both tiles include seam values, reject conflicting overlap.
At (120,200) expect 1, (125,195) expect 2.5 equal quarters.
All eight ENG-008 raster cases and step/mask policies apply. Reject
unknown axis/datum, excessive dimensions, extrapolation and duplicates.

D/E. Retain complete geo/fixtures/ORACLE.md visual, UV, grade, topology,
provisional, corruption and recovery requirements. Survey rows independently
inverted from geo fixture grid at U=0. Require their registered XY to agree
with original table within 1e-7 m. Preserve registered locks at stored
precision. B/C/E expected 25/72/10 quads, respectively. Reject ambiguous
branch, paint, missing XY or conflicting height. Trace cubic neighbor
support and both actual Z anchors across E gap. No change to sentinels
except deliberate nonphysics failure. No geographic accuracy claim.
F. Real data gated on separate authorization.
