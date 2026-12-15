"""Ray-cast a liquid jet from simulated, axisymmetric radius profiles.

Usage: python emitter.py measurement.json emitter.webp
Requires NumPy, SciPy and Pillow. Supply an independently exported series of
profiles. The final frame contains attached_jet_profile and drops with x_m
and profile. Each profile has dx_m, first_edge_m, and a radii_m array. Drop
coordinates are relative to their centroid. Illumination is illustrative.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, gaussian_filter


def surface(frame):
    """Tabulate an axially smoothed radius function and slope in millimetres."""
    jet = frame["attached_jet_profile"]
    pieces = [(0, jet)] + [(d["x_m"], d["profile"]) for d in frame["drops"] if "profile" in d]
    step = 0.0002
    start = jet["first_edge_m"] * 1000 - 1
    end = max((x + p["first_edge_m"] + len(p["radii_m"]) * p["dx_m"]) * 1000
              for x, p in pieces)
    grid = np.arange(start, end + 1, step)
    radius = np.zeros_like(grid)
    for offset, p in pieces:
        first = (offset + p["first_edge_m"]) * 1000
        dx = p["dx_m"] * 1000
        samples = np.array(p["radii_m"]) * 1000
        last = first + len(samples) * dx
        x = np.r_[first, first + dx * (np.arange(samples.size) + .5), last]
        r = np.r_[0, samples, 0]
        sl = slice(*np.searchsorted(grid, [first, last]))
        # Smooth the discrete radial profile while conserving volume per component.
        profile = PchipInterpolator(x, r)(grid[sl])
        profile = gaussian_filter1d(profile, dx * .54 / step, mode='constant')
        profile *= np.sqrt(np.dot(samples, samples) * dx / (profile @ profile * step))
        radius[sl] = profile
    return start, step, radius, np.gradient(radius, step)


def dot(a, b):
    return (a * b).sum(axis=-1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def lamp(d, axis, size):
    """Rectangular studio softbox with feathered edges."""
    axis = unit(np.asarray(axis))
    right = unit(np.cross(axis, [0, 1, 0]))
    up = np.cross(axis, right)
    x = dot(d, right) / size[0]
    y = dot(d, up) / size[1]
    return np.exp(-x**4 - y**4) * (dot(d, axis) > 0)


def studio(d):
    c = np.full_like(d, [.003, .012, .038])
    panels = [
        ((-.4, .82, .2), (.54, .19), (4.7, 5.4, 8.6)),
        ((.6, .68, -.25), (.66, .088), (1.7, 3.1, 4.8)),
        ((.4, -.58, -.6), (.9, .14), (.018, .56, 2.7)),
        ((-.65, .20, -.25), (.09, .78), (.98, 3.3, 5.1)),
        ((.8, .18, .42), (.17, .77), (.39, 1.1, 2.6)),
        ((-.27, -.88, .16), (.77, .065), (.3, 1.7, 3.6)),
        ((-.6, .39, .54), (.64, .057), (1.9, 2.7, 3.0)),
        ((.3, .04, -.86), (.73, .47), (.035, .14, .32)),
        ((.70, -.16, -.52), (.31, .065), (.53, 2.8, 5.4)),
        ((.6, .24, .77), (.04, .49), (.77, 2.8, 5.3)),
        ((.7, -.18, .2), (.15, .81), (.24, .96, 4.6)),
        ((-.56, .50, -.88), (.76, .042), (.38, 2.6, 6.6)),
        ((-.69, .44, .07), (.33, .024), (2.4, 3.9, 5.5)),
        ((-.47, -.55, .68), (.38, .038), (.88, 2.1, 4.3)),
        ((.52, .66, -.31), (.82, .039), (3.9, 4.2, 5.7)),
    ]
    for axis, size, tint in panels:
        c += lamp(d, axis, size)[:, None] * tint
    return c


def shade(n, d):
    facing = np.clip(-dot(d, n), 0, 1)
    reflection = d + 2 * facing[:, None] * n
    fresnel = .09 + .91 * (1 - facing)**5
    highlight = studio(reflection)
    tint = np.outer((1 - facing)**3, [.01, .43, 1.54])
    body = np.outer((1 - facing)**1.12, [.001, .072, .42])
    body += np.outer(np.clip(-n[:, 1] + .51*n[:, 0], 0, 1)**3, [.012, .21, .86])
    body += np.array([.0004, .002, .012])
    # Approximate transmitted studio light using the deflection of a dielectric sphere.
    deflection = 2 * (np.arccos(facing) - np.arcsin(np.sqrt(1 - facing**2) / 1.40))
    tangent = unit(n + d*facing[:, None])
    transmitted = d*np.cos(deflection)[:, None] - tangent*np.sin(deflection)[:, None]
    diffuse = studio(transmitted) * [.009, .08, .24]
    light = (body + tint + diffuse) * (1 - fresnel[:, None])
    return light + (fresnel[:, None]+.27)*highlight


def render(profile, width, center, distance, span, angle, tilt):
    start, step, radius, slope = profile
    c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
    co, si = np.cos(np.deg2rad(tilt)), np.sin(np.deg2rad(tilt))
    height = width * 2 // 3
    sy, sx = np.mgrid[:height, :width]
    x = (sx+.5-width/2) / width
    y = (height/2-sy-.5) / width
    u = (x*co + y*si) * span
    v = (y*co - x*si) * span
    glow = np.exp(-4.5*x*x - 7*y*y - 12*(v/span)**2)
    pixels = np.array([.00055, .0012, .0032]) + glow[..., None] * [.001, .0075, .038]
    # March perspective rays across the radial extent of the jet.
    dx, dy = c + u*s/distance, s-u*c/distance
    dz = v/distance
    bound = radius.max() * 1.1
    for row in range(0, height, 140):
        window = slice(row, row+140)
        ix = np.where((dy[window] > 0) & (np.abs(dz[window])*(distance*s-bound) < bound*dy[window]))
        if not len(ix[0]):
            continue
        a, b, e = (arr[window][ix] for arr in (dx, dy, dz))
        xa = center + distance * (s*a/b - c)
        slope_x, slope_z = a/b, e/b
        za = distance*s*slope_z

        def inside(h):
            j = np.clip(((xa + h*slope_x-start)/step).astype(int), 0, radius.size-1)
            return h*h + (za+h*slope_z)**2 < radius[j]**2

        # Locate the visible boundary, then refine the ray intersection by bisection.
        hit = np.zeros_like(a, dtype=bool)
        upper = np.empty_like(a)
        increment = .0013
        for h in np.arange(-bound, bound, increment):
            found = inside(h) & ~hit
            upper[found] = h
            hit |= found
        ids = tuple(index[hit] for index in ix)
        a, b, e, upper, slope_x, slope_z, xa, za = (
            arr[hit] for arr in (a, b, e, upper, slope_x, slope_z, xa, za))
        lower = upper-increment
        for _ in range(9):
            mid = (lower+upper)*.5
            below = inside(mid)
            upper[below] = mid[below]
            lower[~below] = mid[~below]
        j = ((xa+upper*slope_x-start)/step).astype(int)
        yy, zz = upper, za+upper*slope_z
        radial = np.hypot(yy, zz)
        normal = unit(np.column_stack((-slope[j], yy/radial, zz/radial)))
        direction = unit(np.column_stack((a, b, e)))
        # Express directions in a camera-aligned frame to place lights.
        frame = np.array([[s*co, s*si, -c], [-c*co, -c*si, -s], [-si, co, 0.]])
        depth = b / (s + upper/distance)
        luminosity = np.clip(depth**1.42, .38, 1.08)
        pixels[window][ids] = shade(normal @ frame, direction @ frame) * luminosity[:, None]
    # Approximate a macro lens focused on a plane through the leading drop.
    depth = np.clip((.20-u/span) * 1.44, 0, 1)
    base = pixels.copy()
    for threshold, spread in ((.29, .0006), (.49, .00195), (.68, .0034)):
        blend = np.clip((depth - threshold) / .25, 0, 1)
        soft = gaussian_filter(base, (width * spread, width * spread, 0))
        pixels += blend[..., None] * (soft-pixels)
    pixels = np.clip(1.56*pixels / (1 + 1.10*pixels), 0, 1)**(1/2.2)
    return Image.fromarray((255*pixels+.5).astype(np.uint8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('measurements', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--width', type=int, default=1500)
    parser.add_argument(
        '--camera', nargs=5, type=float, default=[29.835, 2.02, .945, 157, -24],
        metavar=('CENTER_MM', 'DISTANCE_MM', 'SPAN_MM', 'ANGLE_DEG', 'TILT_DEG')
    )
    args = parser.parse_args()
    frame = json.loads(args.measurements.read_text())["frames"][-1]
    img = render(surface(frame), 2 * args.width, *args.camera)
    img = img.resize((args.width, args.width * 2 // 3), Image.Resampling.LANCZOS)
    img.save(args.output, quality=94, method=6)


if __name__ == '__main__':
    main()
