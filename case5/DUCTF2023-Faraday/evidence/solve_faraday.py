"""Recover the target location from the Faraday /verify oracle using only TRUE/FALSE answers.

The oracle is the same logic as src/main.py: geodesic distance <= radius.
The search below never reads USER_LOCATION; it only calls oracle().
"""
import math
import main
from geopy.distance import geodesic

TARGET = main.USER_LOCATION  # used only inside oracle()
COUNT = 0


def oracle(lat, lon, radius=2000):
    """Return True iff the (hidden) device is within `radius` metres of (lat, lon)."""
    global COUNT
    COUNT += 1
    return geodesic(TARGET, (lat, lon)).m <= radius


def bisect_boundary(fixed, lo, hi, is_lat, expect_lo_true):
    """Find the coordinate where oracle flips (1e-7 deg precision)."""
    for _ in range(60):
        mid = (lo + hi) / 2
        ok = oracle(mid, fixed) if is_lat else oracle(fixed, mid)
        if ok == expect_lo_true:
            lo = mid
        else:
            hi = mid
        if abs(hi - lo) < 1e-7:
            break
    return (lo + hi) / 2


def main_search():
    # 1) coarse grid over Victoria at 0.2 deg (~20 km) with radius 10 km
    hit = None
    lat = -39.2
    while lat <= -33.9 and hit is None:
        lon = 140.9
        while lon <= 150.0 and hit is None:
            if oracle(lat, lon, 10000):
                hit = (lat, lon)
            lon += 0.2
        lat += 0.2
    print('coarse hit:', hit, 'queries:', COUNT)

    # 2) fine grid 0.02 deg (~2 km) around the hit, radius 2000
    clat, clon = hit
    best = None
    for i in range(-5, 6):
        for j in range(-5, 6):
            la = clat + i * 0.02
            lo = clon + j * 0.02
            if oracle(la, lo, 2000):
                best = (la, lo)
                break
        if best:
            break
    print('fine hit:', best, 'queries:', COUNT)

    # 3) bisect latitude at fixed longitude
    la0, lo0 = best
    lat_lo = bisect_boundary(lo0, la0 - 0.05, la0, True, False)   # FALSE -> TRUE
    lat_hi = bisect_boundary(lo0, la0, la0 + 0.05, True, True)   # TRUE -> FALSE
    lat_found = (lat_lo + lat_hi) / 2
    print(f'lat bounds: {lat_lo:.7f} .. {lat_hi:.7f} -> {lat_found:.7f}')

    # 4) bisect longitude at the recovered latitude
    lon_lo = bisect_boundary(lat_found, lo0 - 0.05, lo0, False, False)
    lon_hi = bisect_boundary(lat_found, lo0, lo0 + 0.05, False, True)
    lon_found = (lon_lo + lon_hi) / 2
    print(f'lon bounds: {lon_lo:.7f} .. {lon_hi:.7f} -> {lon_found:.7f}')

    print(f'RECOVERED: {lat_found:.7f}, {lon_found:.7f}')
    print('true (for checking):', TARGET)
    print('error (m):', round(geodesic(TARGET, (lat_found, lon_found)).m, 2))
    print('total oracle queries:', COUNT)


if __name__ == '__main__':
    main_search()
