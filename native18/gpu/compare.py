"""Summarize measured presentation times and temperature samples per backend."""
import argparse
import csv
import math
from pathlib import Path
from statistics import median

def summary(path):
    with path.open(newline='') as source:
        rows = list(csv.DictReader(source))
    frames = [int(row['present_ns']) for row in rows if row['present_ns']]
    temps = [float(row['temp_c']) for row in rows if row['temp_c']]
    delta = [(b-a)/1e6 for a,b in zip(frames,frames[1:])]
    if not delta or any(value <= 0 for value in delta):
        raise ValueError(f'{path}: need at least two strictly increasing presentation times')
    p95 = sorted(delta)[math.ceil(.95*len(delta))-1]
    temperature = f'{temps[0]:.1f} → {temps[-1]:.1f} °C, peak {max(temps):.1f}' if temps else 'unavailable'
    print(f'{path.stem}: {1000*len(delta)/sum(delta):.2f} FPS, median {median(delta):.2f} ms, '
          f'p95 {p95:.2f} ms, temperature {temperature}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('captures', nargs='+', type=Path)
    for capture in parser.parse_args().captures:
        summary(capture)
