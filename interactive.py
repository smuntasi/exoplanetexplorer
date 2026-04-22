import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import lightkurve as lk
import os

CACHE_FILE = "kepler11_lc.fits"

if os.path.exists(CACHE_FILE):
    lc_flat = lk.read(CACHE_FILE)
else:
    search = lk.search_lightcurve("Kepler-11", mission="Kepler", cadence="long")
    lc = search.download_all().stitch().remove_nans().normalize()
    lc_flat = lc.flatten(window_length=401)
    lc_flat.to_fits(CACHE_FILE, overwrite=True)

PLANETS = [
    {"name": "Kepler-11b", "period": 10.30384,  "sma": 0.091, "radius_earth": 1.80, "color": "#c0875a"},
    {"name": "Kepler-11c", "period": 13.02401,  "sma": 0.106, "radius_earth": 2.87, "color": "#5a8fc0"},
    {"name": "Kepler-11d", "period": 22.68719,  "sma": 0.159, "radius_earth": 3.12, "color": "#7ec87e"},
    {"name": "Kepler-11e", "period": 31.99590,  "sma": 0.194, "radius_earth": 4.19, "color": "#c05a5a"},
    {"name": "Kepler-11f", "period": 46.68882,  "sma": 0.250, "radius_earth": 2.49, "color": "#b07ec8"},
    {"name": "Kepler-11g", "period": 118.37774, "sma": 0.462, "radius_earth": 3.33, "color": "#c8b07e"},
]

# Phase fold each planet and get binned data
planet_data = []
for p in PLANETS:
    folded = lc_flat.fold(period=p["period"])
    binned = folded.bin(time_bin_size=0.01)
    min_idx = binned.flux.value.argmin()
    min_phase = binned.phase.value[min_idx]

    mask = (binned.phase.value > min_phase - 0.4) & (binned.phase.value < min_phase + 0.4)
    phase = binned.phase.value[mask] - min_phase
    flux = binned.flux.value[mask]

    # Raw scattered points
    folded_mask = (folded.phase.value > min_phase - 0.4) & (folded.phase.value < min_phase + 0.4)
    raw_phase = folded.phase.value[folded_mask] - min_phase
    raw_flux = folded.flux.value[folded_mask]

    planet_data.append({
        **p,
        "phase": phase,
        "flux": flux,
        "raw_phase": raw_phase,
        "raw_flux": raw_flux,
        "depth_ppm": round((1.0 - flux.min()) * 1e6),
        "duration": round(phase[-1] - phase[0], 3),
    })

# Build the figure
# Rows: 1 for orbital diagram, then one per planet (for individual view)
# We use a single row of 6 subplots for the combined view

fig = make_subplots(
    rows=3,
    cols=3,
    subplot_titles=[p["name"] for p in PLANETS] + ["", "", ""],
    vertical_spacing=0.12,
    horizontal_spacing=0.08,
)

# Track which traces belong to which view
# View 0 = all combined, views 1-6 = individual planets

all_traces = []

# --- Combined view traces ---
positions = [(1,1),(1,2),(1,3),(2,1),(2,2),(2,3)]
for i, (p, pos) in enumerate(zip(planet_data, positions)):
    row, col = pos

    # Raw scatter
    scatter = go.Scatter(
        x=p["raw_phase"],
        y=p["raw_flux"],
        mode='markers',
        marker=dict(color=p["color"], size=2, opacity=0.3),
        name=p["name"],
        legendgroup=p["name"],
        showlegend=True,
        hovertemplate=(
            f"<b>{p['name']}</b><br>"
            f"Phase: %{{x:.3f}} days<br>"
            f"Flux: %{{y:.5f}}<br>"
            f"Period: {p['period']} days<br>"
            f"Radius: {p['radius_earth']} R⊕<br>"
            f"Transit depth: {p['depth_ppm']} ppm"
            "<extra></extra>"
        ),
        visible=True,
    )

    # Binned line
    line = go.Scatter(
        x=p["phase"],
        y=p["flux"],
        mode='lines',
        line=dict(color=p["color"], width=2.5),
        name=p["name"],
        legendgroup=p["name"],
        showlegend=False,
        hovertemplate=(
            f"<b>{p['name']} (binned)</b><br>"
            f"Phase: %{{x:.3f}} days<br>"
            f"Flux: %{{y:.5f}}"
            "<extra></extra>"
        ),
        visible=True,
    )

    fig.add_trace(scatter, row=row, col=col)
    fig.add_trace(line, row=row, col=col)

    # Axis labels
    fig.update_xaxes(
        title_text="Phase (days)" if row == 2 else "",
        color='#888888',
        gridcolor='#222222',
        zerolinecolor='#333333',
        row=row, col=col
    )
    fig.update_yaxes(
        title_text="Flux" if col == 1 else "",
        range=[0.994, 1.003],
        color='#888888',
        gridcolor='#222222',
        zerolinecolor='#333333',
        row=row, col=col
    )

# --- Build dropdown buttons ---
# One button for "All planets" and one for each individual planet

buttons = []

# All planets button — show everything
buttons.append(dict(
    label="All planets",
    method="update",
    args=[
        {"visible": [True] * len(fig.data)},
        {
            "title": "Kepler-11 System — All Planet Transits",
            "annotations": [
                dict(
                    text=p["name"],
                    x=positions[i][1] * 0.33 - 0.17,
                    y=1.0 - positions[i][0] * 0.38 + 0.38,
                    xref="paper", yref="paper",
                    showarrow=False,
                    font=dict(color=p["color"], size=12)
                )
                for i, p in enumerate(planet_data)
            ]
        }
    ]
))

# Individual planet buttons
for i, p in enumerate(planet_data):
    # Show only the two traces for this planet (scatter + line)
    visibility = [False] * len(fig.data)
    visibility[i * 2] = True
    visibility[i * 2 + 1] = True

    buttons.append(dict(
        label=p["name"],
        method="update",
        args=[
            {"visible": visibility},
            {
                "title": (
                    f"{p['name']} Transit — "
                    f"Period: {p['period']} days | "
                    f"Radius: {p['radius_earth']} R⊕ | "
                    f"Depth: {p['depth_ppm']} ppm | "
                    f"Duration: {p['duration']} days"
                ),
            }
        ]
    ))

# --- Layout ---
fig.update_layout(
    title=dict(
        text="Kepler-11 System — All Planet Transits",
        font=dict(color='white', size=16),
        x=0.5,
        xanchor='center',
    ),
    paper_bgcolor='#0a0a0a',
    plot_bgcolor='#0d0d0d',
    font=dict(color='#aaaaaa', family='monospace'),
    legend=dict(
        bgcolor='#111111',
        bordercolor='#333333',
        borderwidth=1,
        font=dict(color='#aaaaaa', size=10),
        itemclick='toggle',
        itemdoubleclick='toggleothers',
    ),
    updatemenus=[
        dict(
            buttons=buttons,
            direction="down",
            showactive=True,
            x=0.01,
            xanchor="left",
            y=1.12,
            yanchor="top",
            bgcolor='#1a1a1a',
            bordercolor='#444444',
            font=dict(color='white', size=11),
        )
    ],
    margin=dict(t=100, b=40, l=60, r=40),
    hoverlabel=dict(
        bgcolor='#1a1a1a',
        bordercolor='#444444',
        font=dict(color='white', size=11),
    ),
)

# Add horizontal reference lines at flux = 1.0 for each subplot
for i, pos in enumerate(positions):
    row, col = pos
    fig.add_hline(
        y=1.0,
        line=dict(color='#333333', width=1, dash='dash'),
        row=row, col=col
    )

fig.write_html("kepler11_interactive.html")
fig.show()