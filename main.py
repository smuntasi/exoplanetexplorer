import lightkurve as lk
import matplotlib.pyplot as plt
import os

CACHE_FILE = "kepler11_lc.fits"

if os.path.exists(CACHE_FILE):
    lc_flat = lk.read(CACHE_FILE)
else:
    search = lk.search_lightcurve("Kepler-11", mission="Kepler", cadence="long")
    lc = search.download_all().stitch().remove_nans().normalize()
    lc_flat = lc.flatten(window_length=401)
    lc_flat.to_fits(CACHE_FILE, overwrite=True)

# Confirmed orbital periods for each of Kepler-11's planets in days
planets = {
    "Kepler-11b": 10.30384,
    "Kepler-11c": 13.02401,
    "Kepler-11d": 22.68719,
    "Kepler-11e": 31.99590,
    "Kepler-11f": 46.68882,
}

fig, axes = plt.subplots(1, len(planets), figsize=(18, 5))
fig.suptitle("Kepler-11 Planet Transits", fontsize=14)

for ax, (name, period) in zip(axes, planets.items()):
    folded = lc_flat.fold(period=period)
    binned = folded.bin(time_bin_size=0.01)

    # Find the phase of the minimum flux to center the plot on the transit
    min_phase = binned.phase.value[binned.flux.value.argmin()]

    folded.scatter(ax=ax, color='lightgray', s=0.5, alpha=0.3, label='_nolegend_')
    binned.plot(ax=ax, color='royalblue', linewidth=2)
    ax.set_title(f"{name}\n{period} days")
    ax.set_xlabel("Phase (days)")

    # Center the view on where the dip actually is
    ax.set_xlim(min_phase - 1.0, min_phase + 1.0)
    ax.set_ylim(0.994, 1.003)

axes[0].set_ylabel("Normalized Flux")
plt.tight_layout()
plt.savefig("kepler11_transits.png", dpi=150, bbox_inches='tight')
plt.show()