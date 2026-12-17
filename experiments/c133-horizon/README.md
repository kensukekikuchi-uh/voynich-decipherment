# C133-P | How much does the sunrise horizon test add?

**The rising and setting signs are one condition, not two independent ones.** In the geometric sunrise model, once the Sun is in the reported interval, allowing the preceding hour makes this horizon condition automatic for the f7r and f8r examples. The narrower claim made specifically for f7v at the instant of sunrise is different. None of this reproduces a single date or establishes what a manuscript sign means.

The [site's December 11–13, 2026 updates](https://voynichmanuscriptdecoded.com/updates/index.html) report the following seasonal and horizon checks over 19 years in Florence. Use tropical signs, not astronomical constellation boundaries. Use a continuous window from 60 minutes before sunrise to sunrise when permitted. Model the target as the sign containing the eastern intersection of ecliptic and true horizon. The western intersection is exactly opposite.

| Case | Solar longitude window | Eastern / western | Time allowed | Admissible angular width, geometric center | With standard −50′ center |
|---|---|---|---|---:|---:|
| f7r | 330° to 15° | Pisces / Virgo | last hour incl. sunrise | 45° of 45° | 42.838–43.082° |
| f7v | same | same | sunrise alone | 30° of 45° | 30.131–30.164° |
| f8r | 288° to 310° | Capricorn / Cancer | last hour incl. sunrise | 22° of 22° | 22° of 22° |

For f7v, using the site's more general one-hour rule instead gives the f7r row. Under the −50′ convention, the allowed Pisces window at the model latitude 43.8° and obliquity 23.5° runs from 332.015334° through the equinox to 2.159856° at sunrise only. The preceding hour extends the upper end through 15° but cannot restore the excluded early part. The sensitivity ranges span nine latitude/tilt combinations, not uncertainty intervals for the historical observation.

## Derivation and limits

Model the Sun on the ecliptic. At true center sunrise, the Sun itself is on the eastern half of the geometric horizon. Its tropical longitude equals the ascendant. Thus Pisces rising is already fixed for longitudes 330° to 360°, excluding the latter endpoint, and implies Virgo setting. Seeing both does not produce a second independent datum.

For latitude φ and obliquity ε, set z = sin ε sin λ and C = √(1−z²). At altitude h the rising solution for local sidereal angle is

```
α = atan2(cos ε sin λ, cos λ)
g = (sin h − sin φ · z)/(cos φ · C)
T_h(λ) = α − acos g
```

Unwrap α continuously. Treat the solar window as [330°,375°) or [288°,310°). For a rising sign [s,s+30°), the target on at least one instant in the permitted window is equivalent to

```
T_0(s) ≤ T_h(λ) < T_0(s + 30°) + 15° × 1.0027379 × allowed_hours.
```

This is an interval, not a grid approximation. In radians, the derivative of T is cos ε / C² + (sin h · z − sin φ) sin ε cos λ / (cos φ · C³ √(1−g²)). In the modeled range, C > .913, |z| < .407, |g| < .48, and the absolute second term is < .63. The first term exceeds .91. Thus T increases strictly; invert the endpoints, clip to the stated sector, then round. A second implementation instead solved sunrise by vector altitude and intersected the horizon and ecliptic planes. Both produced identical rounded results.

[USNO altitude relation](https://aa.usno.navy.mil/faq/alt_az), [solar coordinate transformation](https://aa.usno.navy.mil/faq/sun_approx), [sidereal rotation](https://aa.usno.navy.mil/faq/GAST), [standard sunrise definition](https://aa.usno.navy.mil/faq/RST_defs); see also the [Swiss Ephemeris house-table formulas](https://www.astro.com/swisseph/Table_Arctic_Placidus_readme.pdf#page=10). Only geometric equations and a constant short-term spin factor are used, not an extrapolation of a modern solar ephemeris to historical dates. No horizon obstruction, elevation, time-varying refraction or literal historical observation is modeled. The −50′ sensitivity shifts the sunrise *time*, not the geometric horizon used to determine the signs. The longitude is conditioned on at sunrise, not recomputed at every instant in the preceding hour.

The reported counts of 714, 839 and 238 viable nights are **not** denominators here. Angular lengths are neither frequencies of eligible dates nor probabilities. The complete year selection for these cases, per-night gate decisions, aggregation and exact sunrise conventions were not reconstructed. Nothing here tests how the windows were obtained or a literal astrological/medical identification.

## Offline replication

Standard Python 3, no network, source images or dates needed.

```sh
sha256sum -c SHA256SUMS
python -B geometry.py --toys
python -B geometry.py
```

Rows: latitude and tilt in tenths of a degree (43, 43.8, 45; 23, 23.5, 24), absolute sunrise depression in arcminutes, permitted lead in minutes, sign start in degrees, lower/upper/width in microdegrees, full-sector flag. The width is rounded independently. The 72 rows match two independent methods: SHA-256 0134ad1720222cca45553c561324085ce5416eb141b18861fb87c96dc405be47. Specification c28261d60dd927c9b328f7755dc939b6c708dac568070c71aaf4044290b8eb92. Before scoring, 1,452 geometric checks here and 2,203 independent synthetic cases were used.
