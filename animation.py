import lightkurve as lk
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.patches as patches
import numpy as np
import os

CACHE_FILE = "kepler11_lc.fits"

if os.path.exists(CACHE_FILE):
    lc_flat = lk.read(CACHE_FILE)
else:
    search = lk.search_lightcurve("Kepler-11", mission="Kepler", cadence="long")
    lc = search.download_all().stitch().remove_nans().normalize()
    lc_flat = lc.flatten(window_length=401)
    lc_flat.to_fits(CACHE_FILE, overwrite=True)

period = 31.99590
folded = lc_flat.fold(period=period)
binned = folded.bin(time_bin_size=0.01)

min_idx = binned.flux.value.argmin()
min_phase = binned.phase.value[min_idx]

mask = (binned.phase.value > min_phase - 0.4) & (binned.phase.value < min_phase + 0.4)
transit_phase = binned.phase.value[mask] - min_phase
transit_flux = binned.flux.value[mask]

# Smooth the flux with a rolling average for cleaner animation
window = 3
transit_flux_smooth = np.convolve(transit_flux, np.ones(window)/window, mode='same')

dip_depth = 1.0 - transit_flux.min()
planet_radius = np.sqrt(dip_depth)

# --- Figure setup ---
fig = plt.figure(figsize=(11, 8), facecolor='black')
fig.suptitle("Kepler-11e Transit", color='white', fontsize=15,
             fontweight='bold', y=0.97, alpha=0.9)

ax_star = fig.add_axes([0.05, 0.38, 0.90, 0.55])
ax_star.set_facecolor('black')
ax_star.set_xlim(-2.0, 2.0)
ax_star.set_ylim(-1.4, 1.4)
ax_star.set_aspect('equal')
ax_star.axis('off')

ax_lc = fig.add_axes([0.10, 0.07, 0.85, 0.25])
ax_lc.set_facecolor('black')
ax_lc.tick_params(colors='#aaaaaa', labelsize=9)
for spine in ['bottom', 'left']:
    ax_lc.spines[spine].set_color('#555555')
for spine in ['top', 'right']:
    ax_lc.spines[spine].set_visible(False)
ax_lc.set_xlabel("Phase (days)", color='#aaaaaa', fontsize=10)
ax_lc.set_ylabel("Normalized Flux", color='#aaaaaa', fontsize=10)
ax_lc.set_xlim(transit_phase[0], transit_phase[-1])
ax_lc.set_ylim(transit_flux.min() - 0.0008, transit_flux.max() + 0.0005)

# Reference line at flux = 1.0
ax_lc.axhline(1.0, color='#333333', linewidth=1, linestyle='--')

# Full light curve in dim gray
ax_lc.plot(transit_phase, transit_flux_smooth, color='#333333', linewidth=1.5)

# --- Starfield ---
np.random.seed(42)
n_stars = 300
star_x = np.random.uniform(-2.0, 2.0, n_stars)
star_y = np.random.uniform(-1.4, 1.4, n_stars)
star_sizes = np.random.exponential(0.8, n_stars)
star_alphas = np.random.uniform(0.2, 0.9, n_stars)

for x, y, s, a in zip(star_x, star_y, star_sizes, star_alphas):
    ax_star.plot(x, y, 'o', color='white', markersize=s,
                 alpha=a, zorder=0)

# --- Star glow layers ---
glow_layers = [
    (1.35, '#FFA500', 0.04),
    (1.22, '#FFB833', 0.07),
    (1.14, '#FFC84A', 0.10),
    (1.08, '#FFD966', 0.14),
    (1.03, '#FFE57F', 0.18),
]
for r, color, alpha in glow_layers:
    glow = plt.Circle((0, 0), r, color=color, alpha=alpha, zorder=1)
    ax_star.add_patch(glow)

# Main star body with subtle limb darkening effect
star_main = plt.Circle((0, 0), 1.0, color='#FDB813', zorder=2)
ax_star.add_patch(star_main)

# Limb darkening — darker ring around the edge of the star
limb = plt.Circle((0, 0), 1.0, color='#CC8800', alpha=0.25, zorder=3)
ax_star.add_patch(limb)

# Inner bright center
center_glow = plt.Circle((0, 0), 0.55, color='#FFE897', alpha=0.4, zorder=4)
ax_star.add_patch(center_glow)

# --- Planet ---
planet = plt.Circle((0, 0), planet_radius, color='#0d0d1a', zorder=6)
ax_star.add_patch(planet)

# Planet atmosphere ring
atmo = plt.Circle((0, 0), planet_radius * 1.15,
                  color='#334466', alpha=0.3, zorder=5)
ax_star.add_patch(atmo)

# --- Shadow trail behind planet ---
n_trail = 12
trail_circles = []
for i in range(n_trail):
    alpha = (i / n_trail) * 0.18
    tc = plt.Circle((-99, 0), planet_radius * 0.9,
                    color='#0d0d1a', alpha=alpha, zorder=5)
    ax_star.add_patch(tc)
    trail_circles.append(tc)

# --- Light curve elements ---
lc_line, = ax_lc.plot([], [], color='#4488ff', linewidth=2.0, zorder=4)
lc_dot, = ax_lc.plot([], [], 'o', color='white', markersize=7,
                      zorder=5, markeredgecolor='#4488ff', markeredgewidth=1.5)

# Vertical phase marker
phase_marker = ax_lc.axvline(transit_phase[0], color='#ffffff',
                              alpha=0.2, linewidth=1, linestyle=':')

# Info text
phase_text = ax_star.text(0, -1.28, '', color='#aaaaaa',
                           ha='center', fontsize=10)

flux_label = ax_lc.text(0.98, 0.10, '', transform=ax_lc.transAxes,
                         color='white', fontsize=10, ha='right')

# Star and planet info labels
ax_star.text(-1.95, 1.25, "Star: Kepler-11", color='#888888',
             fontsize=9, ha='left')
ax_star.text(-1.95, 1.10, "Distance: ~2000 light years", color='#888888',
             fontsize=9, ha='left')
ax_star.text(1.95, 1.25, "Planet: Kepler-11e", color='#888888',
             fontsize=9, ha='right')
ax_star.text(1.95, 1.10, f"Orbital period: 31.99 days", color='#888888',
             fontsize=9, ha='right')

def animate(i):
    t = transit_phase[i]
    x_range = 1.0 + planet_radius
    x = np.interp(t, [transit_phase[0], transit_phase[-1]], [-x_range, x_range])

    # Move planet
    planet.set_center((x, 0))
    atmo.set_center((x, 0))

    # Move trail
    for j, tc in enumerate(trail_circles):
        trail_x = x - (j + 1) * (2 * x_range / len(transit_phase)) * 2
        tc.set_center((trail_x, 0))

    # Update light curve
    lc_line.set_data(transit_phase[:i+1], transit_flux_smooth[:i+1])
    lc_dot.set_data([transit_phase[i]], [transit_flux_smooth[i]])
    phase_marker.set_xdata([t, t])

    # Update labels
    phase_text.set_text(f"Phase: {t:+.3f} days")
    flux_label.set_text(f"Flux: {transit_flux_smooth[i]:.5f}")

    return (planet, atmo, lc_line, lc_dot, phase_marker,
            phase_text, flux_label, *trail_circles)

ani = animation.FuncAnimation(
    fig,
    animate,
    frames=len(transit_phase),
    interval=60,
    blit=True
)

ani.save("transit_animation.gif", writer='pillow', fps=18, dpi=120)
plt.show()