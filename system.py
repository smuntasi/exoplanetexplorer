import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

PLANETS = [
    {"name": "b", "period": 10.30384,  "sma": 0.091, "radius_earth": 1.80, "color": "#c0875a"},
    {"name": "c", "period": 13.02401,  "sma": 0.106, "radius_earth": 2.87, "color": "#5a8fc0"},
    {"name": "d", "period": 22.68719,  "sma": 0.159, "radius_earth": 3.12, "color": "#7ec87e"},
    {"name": "e", "period": 31.99590,  "sma": 0.194, "radius_earth": 4.19, "color": "#c05a5a"},
    {"name": "f", "period": 46.68882,  "sma": 0.250, "radius_earth": 2.49, "color": "#b07ec8"},
    {"name": "g", "period": 118.37774, "sma": 0.462, "radius_earth": 3.33, "color": "#c8b07e"},
]

MAX_SMA = max(p["sma"] for p in PLANETS)
ORBIT_SCALE = 1.8 / MAX_SMA
STAR_DISPLAY_RADIUS = 0.12
TRAIL_LENGTH = 50
DT = 0.15
HISTORY = 300

for p in PLANETS:
    p["depth"] = (p["radius_earth"] * 0.00916 / 1.1) ** 2

fig = plt.figure(figsize=(16, 9), facecolor='black')
fig.suptitle("Kepler-11 System — Live View", color='white',
             fontsize=14, fontweight='bold', y=0.98)

ax = fig.add_axes([0.03, 0.06, 0.48, 0.90])
ax.set_facecolor('black')
ax.set_xlim(-2.2, 2.2)
ax.set_ylim(-2.0, 2.0)
ax.set_aspect('equal')
ax.axis('off')

# Right panel — luminosity charts
lc_axes = []
n = len(PLANETS)
for i in range(n):
    top = 0.91 - i * (0.85 / n)
    height = (0.85 / n) - 0.015
    lax = fig.add_axes([0.54, top, 0.43, height])
    lax.set_facecolor('black')
    lax.tick_params(colors='#555555', labelsize=7, length=2)
    for spine in ['top', 'right']:
        lax.spines[spine].set_visible(False)
    for spine in ['bottom', 'left']:
        lax.spines[spine].set_color('#333333')
    lax.set_xlim(0, HISTORY)
    lax.set_ylim(0.9985, 1.0005)
    lax.axhline(1.0, color='#333333', linewidth=0.8, linestyle='--')
    lax.set_ylabel("Flux", color=PLANETS[i]["color"], fontsize=7, labelpad=2)
    lax.yaxis.label.set_color(PLANETS[i]["color"])
    lax.text(0.98, 0.75, f"Kepler-11{PLANETS[i]['name']}",
             transform=lax.transAxes, color=PLANETS[i]["color"],
             fontsize=8, ha='right', alpha=0.9)
    lc_axes.append(lax)

# Starfield
np.random.seed(7)
for _ in range(400):
    x = np.random.uniform(-2.2, 2.2)
    y = np.random.uniform(-2.0, 2.0)
    s = np.random.exponential(0.6)
    a = np.random.uniform(0.15, 0.85)
    ax.plot(x, y, 'o', color='white', markersize=s, alpha=a, zorder=0)

# Star glow
for r, alpha in [(0.22, 0.06), (0.18, 0.10), (0.15, 0.15), (0.13, 0.20)]:
    ax.add_patch(plt.Circle((0, 0), r, color='#FFB833', alpha=alpha, zorder=1))

ax.add_patch(plt.Circle((0, 0), STAR_DISPLAY_RADIUS, color='#FDB813', zorder=2))
ax.add_patch(plt.Circle((0, 0), STAR_DISPLAY_RADIUS * 0.6,
                          color='#FFE897', alpha=0.4, zorder=3))
ax.text(0, -STAR_DISPLAY_RADIUS - 0.06, "Kepler-11",
        color='#888888', ha='center', fontsize=8)

# Earth viewpoint marker
earth_x, earth_y = 2.05, 0.0
ax.plot(earth_x, earth_y, 'o', color='#4fa3e0', markersize=7, zorder=10)
ax.text(earth_x, earth_y + 0.12, "Earth\nviewpoint",
        color='#4fa3e0', fontsize=6.5, ha='center', zorder=10)

# Line of sight
ax.plot([0, earth_x - 0.15], [0, 0], color='#4fa3e0',
        linewidth=0.6, linestyle=':', alpha=0.3, zorder=1)

# Orbit rings
for p in PLANETS:
    orbit_r = p["sma"] * ORBIT_SCALE
    ax.add_patch(plt.Circle((0, 0), orbit_r, fill=False,
                             color='#222222', linewidth=0.8, zorder=1))

planet_patches = []
trail_lines = []
label_texts = []
trail_points = [[] for _ in PLANETS]
lc_lines = []
lc_dots = []
flux_histories = [[] for _ in PLANETS]

for i, p in enumerate(PLANETS):
    orbit_r = p["sma"] * ORBIT_SCALE
    planet_r = (p["radius_earth"] / 11.2) * 0.045

    patch = plt.Circle((orbit_r, 0), planet_r, color=p["color"], zorder=5)
    ax.add_patch(patch)

    trail, = ax.plot([], [], '-', color=p["color"],
                     linewidth=1.2, alpha=0.35, zorder=4)

    label = ax.text(0, 0, f" {p['name']}", color=p["color"],
                    fontsize=7.5, zorder=6, alpha=0.85)

    lc_line, = lc_axes[i].plot([], [], color=p["color"],
                                linewidth=1.2, zorder=3)
    lc_dot, = lc_axes[i].plot([], [], 'o', color='white',
                               markersize=3.5, zorder=4)

    planet_patches.append(patch)
    trail_lines.append(trail)
    label_texts.append(label)
    lc_lines.append(lc_line)
    lc_dots.append(lc_dot)

# Info panel
for i, p in enumerate(PLANETS):
    ax.text(-2.15, -1.65 + i * 0.22,
            f"Kepler-11{p['name']}  |  {p['period']}d  |  {p['radius_earth']} R⊕",
            color=p["color"], fontsize=7, alpha=0.7)

# Scale bar
ax.plot([-2.15, -2.15 + 0.1 * ORBIT_SCALE], [-1.88, -1.88],
        color='#555555', linewidth=1.5)
ax.text(-2.15 + 0.05 * ORBIT_SCALE, -1.82, "0.1 AU",
        color='#555555', fontsize=7, ha='center')

time_text = ax.text(0, -1.88, '', color='#666666',
                    fontsize=8, ha='center')

def compute_flux(planet, angle):
    x = np.cos(angle)
    y_pos = np.sin(angle) * planet["sma"] * ORBIT_SCALE
    if x > 0 and abs(y_pos) < STAR_DISPLAY_RADIUS * 1.8:
        overlap = 1.0 - (abs(y_pos) / (STAR_DISPLAY_RADIUS * 1.8))
        return 1.0 - planet["depth"] * overlap * 12
    return 1.0

def animate(frame):
    t = frame * DT

    for i, p in enumerate(PLANETS):
        orbit_r = p["sma"] * ORBIT_SCALE
        planet_r = (p["radius_earth"] / 11.2) * 0.045
        angle = (2 * np.pi * t / p["period"]) + (i * 0.9)
        x = orbit_r * np.cos(angle)
        y = orbit_r * np.sin(angle)

        planet_patches[i].set_center((x, y))
        label_texts[i].set_position((x + planet_r + 0.02, y))

        trail_points[i].append((x, y))
        if len(trail_points[i]) > TRAIL_LENGTH:
            trail_points[i].pop(0)

        if len(trail_points[i]) > 1:
            trail_lines[i].set_data(
                [pt[0] for pt in trail_points[i]],
                [pt[1] for pt in trail_points[i]]
            )

        flux = compute_flux(p, angle)
        flux_histories[i].append(flux)
        if len(flux_histories[i]) > HISTORY:
            flux_histories[i].pop(0)

        xs = list(range(len(flux_histories[i])))
        lc_lines[i].set_data(xs, flux_histories[i])
        if flux_histories[i]:
            lc_dots[i].set_data([xs[-1]], [flux_histories[i][-1]])

    time_text.set_text(f"T = {t:.1f} days")

    return (*planet_patches, *trail_lines, *label_texts,
            *lc_lines, *lc_dots, time_text)

ani = animation.FuncAnimation(
    fig,
    animate,
    frames=5000,
    interval=20,
    blit=True
)

plt.show()