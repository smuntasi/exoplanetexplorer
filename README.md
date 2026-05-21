# Kepler-11 Exoplanet Transit Explorer

A Python-based toolkit for downloading, processing, and visualizing real NASA Kepler
photometry data for the Kepler-11 star system. This project pulls raw light curve data
directly from the Mikulski Archive for Space Telescopes (MAST) and reproduces the
transit detection pipeline that confirmed six exoplanets orbiting a single star 2000
light years away.

Everything you see here is built on real data. The dips in the light curves are actual
brightness measurements of a real star taken by the Kepler space telescope over four
years. The planet sizes and orbital periods are derived from that raw photometry, not
looked up from a table.


## What is a transit

When a planet's orbital plane is aligned with our line of sight, it periodically passes
in front of its host star and blocks a small fraction of the star's light. For
Kepler-11's planets this dimming ranges from roughly 200 to 1400 parts per million.
Kepler measured this with a photometric precision of around 20 ppm, which is what made
detecting Earth-scale planets possible from 2000 light years away.

The core analysis technique is phase folding. Given a known orbital period, the entire
four-year light curve is divided into chunks equal to one orbital period and stacked on
top of each other. Random noise cancels out across hundreds of stacked transits while
the periodic signal accumulates, producing a clean transit shape from data that looks
like noise at first glance.


## The Kepler-11 system

Kepler-11 is a sun-like star with six confirmed planets, five of which were announced
simultaneously in a 2010 Nature paper. All five inner planets orbit closer to their star
than Mercury orbits the sun. The system is viewed nearly edge-on from Earth which is why
all six planets produce detectable transits, making it one of the most thoroughly
characterized multi-planet systems known.

Planet properties used in this project:

Planet | Period (days) | Semi-major axis (AU) | Radius (Earth radii)
b      | 10.30384      | 0.091                | 1.80
c      | 13.02401      | 0.106                | 2.87
d      | 22.68719      | 0.159                | 3.12
e      | 31.99590      | 0.194                | 4.19
f      | 46.68882      | 0.250                | 2.49
g      | 118.37774     | 0.462                | 3.33


## Project structure

exoplanetexplorer/
  main.py            Downloads Kepler-11 light curve, phase folds on each planet,
                     produces static transit plots saved as kepler11_transits.png

  animation.py       Animates the Kepler-11e transit with a live light curve
                     panel updating in sync with the planet crossing the star face

  system.py          Real-time orbital simulation of all six planets with
                     accurate periods, semi-major axes, and proportional planet sizes

  interactive.py     Plotly browser-based dashboard with dropdown planet selector,
                     hover tooltips showing flux and transit depth, exports to HTML


## Dependencies

pip install lightkurve matplotlib numpy astropy plotly pillow

Requires Python 3.9 or higher. A virtual environment is strongly recommended.


## Setup

git clone https://github.com/smuntasi/exoplanetexplorer.git
cd exoplanetexplorer
python -m venv .venv

Windows:
.venv\Scripts\activate

Mac/Linux:
source .venv/bin/activate

pip install lightkurve matplotlib numpy astropy plotly pillow


## Running the scripts

main.py

Downloads all available Kepler quarters for Kepler-11 from MAST on first run and
caches the processed light curve as kepler11_lc.fits. Subsequent runs load from
cache instantly. Outputs a five-panel figure showing phase-folded transits for
planets b through f, saved as kepler11_transits.png.

animation.py

Animates the Kepler-11e transit using the real binned phase-folded light curve. The
planet size is calculated directly from the transit depth using the formula
r_planet = sqrt(depth) * r_star. Loads from the FITS cache so no re-downloading.

system.py

Real-time matplotlib animation of all six planets orbiting Kepler-11 simultaneously.
Orbital radii are scaled to true relative proportions using published semi-major axes.
Planet sizes are proportional to each other based on real radius measurements but
exaggerated for visibility. Includes a trail system and an Earth viewpoint indicator
showing the line of sight along which transits are detected.

interactive.py

Generates kepler11_interactive.html and opens it in your default browser. Shows all
six transit light curves in a 2x3 grid with a dropdown to isolate individual planets.
Hover tooltips display phase, flux, orbital period, planet radius, and transit depth
in parts per million. The HTML file is self-contained and can be shared without
any dependencies.


## Data source

All photometry is downloaded via the lightkurve Python package from the Mikulski
Archive for Space Telescopes (MAST) at https://mast.stsci.edu

Planetary parameters are sourced from the NASA Exoplanet Archive at
https://exoplanetarchive.ipac.caltech.edu


## Notes

The .fits cache file is excluded from version control via .gitignore. It will be
regenerated automatically on first run. The same applies to output images and GIFs.

Transit depth values in interactive.py are computed from the binned phase-folded
light curve minimum rather than a model fit, so they are approximate. For precise
depth measurements a trapezoidal or Mandel-Agol transit model should be fitted to
the data.