"""
Quick GEDAI Test with Any EDF File
===================================

This script allows you to quickly test GEDAI on any EDF file.
Perfect for testing with TUH EEG Corpus or any other EEG dataset.

Usage:
    python3 test_any_edf_gedai.py /path/to/your/file.edf
    
    OR
    
    python3 test_any_edf_gedai.py  # Will prompt for file path
"""

import sys
import os
import matplotlib.pyplot as plt
from mne.io import read_raw_edf
import numpy as np

from gedai import Gedai
from gedai.viz import plot_mne_style_overlay_interactive

# %% Get EDF file path
if len(sys.argv) > 1:
    edf_file = sys.argv[1]
else:
    edf_file = input("Enter path to EDF file: ").strip().strip('"').strip("'")

if not os.path.exists(edf_file):
    print(f"Error: File not found: {edf_file}")
    sys.exit(1)

print("=" * 70)
print(f"Testing GEDAI on: {os.path.basename(edf_file)}")
print("=" * 70)

# %% Load EDF file
print("\nLoading EDF file...")
try:
    raw = read_raw_edf(edf_file, preload=True, verbose=False)
    print(f"✓ Loaded: {len(raw.ch_names)} channels, {raw.times[-1]:.1f} seconds, {raw.info['sfreq']} Hz")
except Exception as e:
    print(f"✗ Error loading file: {e}")
    sys.exit(1)

# %% Preprocess
print("\nPreprocessing...")

# Crop to first 30 seconds for faster testing (adjust as needed)
max_duration = 30
if raw.times[-1] > max_duration:
    print(f"Cropping to first {max_duration} seconds...")
    raw.crop(0, max_duration)

# Select EEG channels
original_ch_count = len(raw.ch_names)
if 'eeg' in [ch.lower() for ch in raw.get_channel_types()]:
    raw.pick('eeg')
    print(f"Selected {len(raw.ch_names)} EEG channels (from {original_ch_count} total)")
else:
    # Try to identify EEG channels by name
    eeg_keywords = ['EEG', 'FP', 'F', 'C', 'P', 'O', 'T', 'A', 'CZ', 'PZ', 'FZ']
    eeg_chans = [ch for ch in raw.ch_names 
                 if any(kw in ch.upper() for kw in eeg_keywords)]
    if eeg_chans:
        raw.pick(eeg_chans)
        print(f"Selected {len(eeg_chans)} EEG-like channels (from {original_ch_count} total)")
    else:
        print(f"Warning: Using all {len(raw.ch_names)} channels")

raw.load_data()
raw.set_eeg_reference("average", projection=False)
print(f"✓ Preprocessing complete: {len(raw.ch_names)} channels, {raw.times[-1]:.1f}s")

# %% Apply GEDAI
print("\n" + "=" * 70)
print("Applying GEDAI Denoising")
print("=" * 70)

gedai = Gedai()
duration = 2.0
overlap = 0.5

print(f"\nFitting GEDAI model...")
print(f"  Duration: {duration}s, Overlap: {overlap*100}%")

try:
    gedai.fit_raw(
        raw,
        duration=duration,
        overlap=overlap,
        reference_cov="leadfield",
        sensai_method="optimize",  # Faster than gridsearch
        noise_multiplier=3.0,
        verbose=True
    )
    print("✓ Model fitted!")
    
    # Plot fit
    fig = gedai.plot_fit()
    plt.savefig('gedai_fit.png', dpi=150, bbox_inches='tight')
    print("Saved fit plot: gedai_fit.png")
    plt.close()  # Close instead of show to avoid blocking
    
except Exception as e:
    print(f"✗ Fitting failed: {e}")
    print("\nPossible issues:")
    print("  - Channel names don't match standard 10-20 montage")
    print("  - Too few channels (< 10)")
    print("  - Data quality issues")
    sys.exit(1)

# %% Transform
print("\nDenoising data...")
try:
    raw_corrected = gedai.transform_raw(raw, duration=duration, overlap=overlap, verbose=True)
    print("✓ Denoising complete!")
except Exception as e:
    print(f"✗ Denoising failed: {e}")
    sys.exit(1)

# %% Visualize
print("\nCreating visualization...")
try:
    # Try non-interactive backend first
    import matplotlib
    matplotlib.use('Agg')  # Non-interactive backend
    plot_mne_style_overlay_interactive(raw, raw_corrected)
    print("✓ Comparison plot created!")
except Exception as e:
    print(f"Note: Interactive plot failed ({e}), creating static plot...")
    
    # Static plot
    ch_to_plot = min(6, len(raw.ch_names))
    fig, axes = plt.subplots(ch_to_plot, 1, figsize=(12, 2*ch_to_plot))
    if ch_to_plot == 1:
        axes = [axes]
    
    time_slice = slice(0, min(int(10*raw.info['sfreq']), len(raw.times)))
    
    for idx in range(ch_to_plot):
        ch_name = raw.ch_names[idx]
        axes[idx].plot(raw.times[time_slice], 
                      raw.get_data()[idx, time_slice] * 1e6,
                      label='Original', alpha=0.7, linewidth=0.5)
        axes[idx].plot(raw_corrected.times[time_slice],
                      raw_corrected.get_data()[idx, time_slice] * 1e6,
                      label='Denoised', alpha=0.7, linewidth=0.5)
        axes[idx].set_ylabel(f'{ch_name}\n(µV)')
        axes[idx].legend()
        axes[idx].grid(True, alpha=0.3)
    
    axes[-1].set_xlabel('Time (s)')
    plt.suptitle('GEDAI Denoising Results', fontsize=14)
    plt.tight_layout()
    plt.savefig('gedai_comparison.png', dpi=150, bbox_inches='tight')
    print("Saved comparison plot: gedai_comparison.png")
    plt.close()  # Close instead of show

# %% Statistics
print("\n" + "=" * 70)
print("Results Summary")
print("=" * 70)

orig_std = np.std(raw.get_data(), axis=1)
corr_std = np.std(raw_corrected.get_data(), axis=1)

reduction = ((np.mean(orig_std) - np.mean(corr_std)) / np.mean(orig_std)) * 100

print(f"\nNoise Reduction: {reduction:.1f}%")
print(f"Original std: {np.mean(orig_std)*1e6:.2f} ± {np.std(orig_std)*1e6:.2f} µV")
print(f"Denoised std:  {np.mean(corr_std)*1e6:.2f} ± {np.std(corr_std)*1e6:.2f} µV")
print("\n✓ Test completed successfully!")
