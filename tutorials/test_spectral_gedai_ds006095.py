"""
Spectral GEDAI on OpenNeuro ds006095 (separate from PhysioNet – for comparison).

Uses dataset_paths.py so PhysioNet data is not removed; results are saved
with a ds006095 prefix so you can compare both datasets.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import os

from mne.io import read_raw_edf
from scipy import signal

from gedai import Gedai

from dataset_paths import (
    get_ds006095_dir,
    find_first_eeg_file,
    DATASET_OPENNEURO_DS006095,
)

# Output prefix so we don't overwrite PhysioNet results
OUTPUT_PREFIX = "ds006095_"

print("=" * 70)
print("Spectral GEDAI – OpenNeuro ds006095 (comparison dataset)")
print("=" * 70)

# Resolve input file
data_dir = get_ds006095_dir()
if not os.path.isdir(data_dir):
    print(f"\nData directory not found: {data_dir}")
    print("Download ds006095 first, e.g.:")
    print("  cd gedai/tutorials && ./download_ds006095.sh")
    print("  export GEDAI_DS006095_DIR=/path/to/ds006095-download  # optional")
    raise SystemExit(1)

edf_file = find_first_eeg_file(data_dir)
if not edf_file:
    print(f"\nNo EDF/BDF/.set file found under: {data_dir}")
    print("Download the dataset and ensure annexed files are retrieved:")
    print("  cd ds006095-download && datalad get [PATH]")
    raise SystemExit(1)

print(f"\n[1] Loading EEG: {os.path.basename(edf_file)}")
raw = read_raw_edf(edf_file, preload=True, verbose=False)
print(f"    Loaded: {len(raw.ch_names)} channels, {raw.times[-1]:.1f}s, {raw.info['sfreq']} Hz")

raw.crop(0, min(30, raw.times[-1]))
raw.pick("eeg", verbose=False)
raw.load_data()
raw.set_eeg_reference("average", projection=False)
print(f"    Preprocessed: {len(raw.ch_names)} channels, {raw.times[-1]:.1f}s")

# Step 1: Broadband GEDAI
print("\n[2] Broadband GEDAI...")
gedai_broadband = Gedai()
gedai_broadband.fit_raw(
    raw,
    duration=2.0,
    overlap=0.5,
    reference_cov="leadfield",
    sensai_method="optimize",
    noise_multiplier=3.0,
    verbose=True,
)
raw_broadband = gedai_broadband.transform_raw(raw, duration=2.0, overlap=0.5, verbose=False)
broadband_std = np.std(raw_broadband.get_data(), axis=1)
print(f"    Broadband: {np.mean(broadband_std)*1e6:.2f} ± {np.std(broadband_std)*1e6:.2f} µV")

# Step 2: Spectral GEDAI (two-step)
print("\n[3] Spectral GEDAI (broadband + spectral)...")
gedai_bc = Gedai()
gedai_bc.fit_raw(
    raw,
    duration=2.0,
    overlap=0.5,
    reference_cov="leadfield",
    sensai_method="optimize",
    noise_multiplier=6.0,
    verbose=True,
)
raw_bc = gedai_bc.transform_raw(raw, duration=2.0, overlap=0.5, verbose=False)

gedai_spectral = Gedai(
    wavelet_type='haar',
    wavelet_level=5,
    wavelet_low_cutoff=2.0,
)
gedai_spectral.fit_raw(
    raw_bc,
    duration=2.0,
    overlap=0.5,
    reference_cov="leadfield",
    sensai_method="optimize",
    noise_multiplier=3.0,
    verbose=True,
)
raw_spectral = gedai_spectral.transform_raw(raw_bc, duration=2.0, overlap=0.5, verbose=False)
spectral_std = np.std(raw_spectral.get_data(), axis=1)
print(f"    Spectral: {np.mean(spectral_std)*1e6:.2f} ± {np.std(spectral_std)*1e6:.2f} µV")

# Stats
orig_std = np.std(raw.get_data(), axis=1)
broadband_reduction = ((np.mean(orig_std) - np.mean(broadband_std)) / np.mean(orig_std)) * 100
spectral_reduction = ((np.mean(orig_std) - np.mean(spectral_std)) / np.mean(orig_std)) * 100
spectral_vs_broadband = ((np.mean(broadband_std) - np.mean(spectral_std)) / np.mean(broadband_std)) * 100

print(f"\n[4] Results ({DATASET_OPENNEURO_DS006095})")
print(f"    Original:   {np.mean(orig_std)*1e6:.2f} ± {np.std(orig_std)*1e6:.2f} µV")
print(f"    Broadband: {np.mean(broadband_std)*1e6:.2f} µV ({broadband_reduction:.1f}% reduction)")
print(f"    Spectral:  {np.mean(spectral_std)*1e6:.2f} µV ({spectral_reduction:.1f}% reduction)")
print(f"    Spectral vs Broadband: {spectral_vs_broadband:.1f}% additional")

# Plots (prefixed so we keep PhysioNet plots)
n_chans = min(8, len(raw.ch_names))
fig, axes = plt.subplots(n_chans, 1, figsize=(16, 2.5*n_chans))
if n_chans == 1:
    axes = [axes]
time_slice = slice(0, min(int(10*raw.info['sfreq']), len(raw.times)))
times = raw.times[time_slice]

for idx in range(n_chans):
    ch_name = raw.ch_names[idx]
    axes[idx].plot(times, raw.get_data()[idx, time_slice] * 1e6, color="red", alpha=0.6, linewidth=0.7, label="Original" if idx == 0 else "")
    axes[idx].plot(times, raw_broadband.get_data()[idx, time_slice] * 1e6, color="orange", alpha=0.7, linewidth=0.8, label="Broadband" if idx == 0 else "")
    axes[idx].plot(times, raw_spectral.get_data()[idx, time_slice] * 1e6, color="blue", alpha=0.7, linewidth=0.8, label="Spectral" if idx == 0 else "")
    axes[idx].set_ylabel(f'{ch_name}\n(µV)', fontsize=10)
    axes[idx].grid(True, alpha=0.3)
    if idx == 0:
        axes[idx].legend(loc="upper right", fontsize=9)
axes[-1].set_xlabel('Time (s)', fontsize=12)
plt.suptitle(
    f'GEDAI ds006095: Original vs Broadband vs Spectral\n'
    f'Broadband: {broadband_reduction:.1f}% | Spectral: {spectral_reduction:.1f}% | +{spectral_vs_broadband:.1f}%',
    fontsize=13, y=0.995,
)
plt.tight_layout()
comparison_fig = f"{OUTPUT_PREFIX}gedai_spectral_comparison.png"
plt.savefig(comparison_fig, dpi=150, bbox_inches='tight')
print(f"\nSaved: {comparison_fig}")
plt.close()

fig = gedai_spectral.plot_fit()
fit_fig = f"{OUTPUT_PREFIX}gedai_spectral_fit.png"
plt.savefig(fit_fig, dpi=150, bbox_inches='tight')
print(f"Saved: {fit_fig}")
plt.close()

# PSD
freqs_orig, psd_orig = signal.welch(raw.get_data(), fs=raw.info['sfreq'], nperseg=2048, axis=1)
_, psd_spectral = signal.welch(raw_spectral.get_data(), fs=raw.info['sfreq'], nperseg=2048, axis=1)
psd_orig_mean = np.mean(psd_orig, axis=0)
psd_spectral_mean = np.mean(psd_spectral, axis=0)

fig, ax = plt.subplots(figsize=(12, 6))
ax.semilogy(freqs_orig, psd_orig_mean, 'r-', alpha=0.7, linewidth=1.5, label='Original')
ax.semilogy(freqs_orig, psd_spectral_mean, 'b-', alpha=0.7, linewidth=1.5, label='Spectral GEDAI')
ax.set_xlabel('Frequency (Hz)', fontsize=12)
ax.set_ylabel('Power Spectral Density (µV²/Hz)', fontsize=12)
ax.set_title(f'DS006095 – PSD Comparison', fontsize=13)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
ax.set_xlim(0, 80)
plt.tight_layout()
psd_fig = f"{OUTPUT_PREFIX}gedai_frequency_comparison.png"
plt.savefig(psd_fig, dpi=150, bbox_inches='tight')
print(f"Saved: {psd_fig}")
plt.close()

print("\n" + "=" * 70)
print("Done. Compare with PhysioNet results (gedai_spectral_*.png vs ds006095_gedai_spectral_*.png)")
print("=" * 70)
