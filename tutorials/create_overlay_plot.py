"""
Create EEG Overlay Plot: Original vs Denoised
==============================================

This script loads the previously denoised data and creates an overlay plot
showing the original noisy EEG vs the GEDAI-denoised EEG.
"""

import sys
import os
import matplotlib
matplotlib.use('TkAgg')  # Use interactive backend
import matplotlib.pyplot as plt
from mne.io import read_raw_edf
import numpy as np

from gedai import Gedai
from gedai.viz import plot_mne_style_overlay_interactive

# %% Configuration
EDF_FILE = "/Users/abhishekr/Documents/EEG/EEG oandf/eeg_mi_project/data/physionet_eegbci/MNE-eegbci-data/files/eegmmidb/1.0.0/S001/S001R04.edf"

if len(sys.argv) > 1:
    EDF_FILE = sys.argv[1]

print("=" * 70)
print("Creating EEG Overlay Plot: Original vs Denoised")
print("=" * 70)

# %% Load and preprocess original data
print("\n[1] Loading original EEG data...")
raw_original = read_raw_edf(EDF_FILE, preload=True, verbose=False)
print(f"✓ Loaded: {len(raw_original.ch_names)} channels, {raw_original.times[-1]:.1f} seconds")

# Crop to 30 seconds
raw_original.crop(0, 30)
raw_original.pick("eeg").load_data()
raw_original.set_eeg_reference("average", projection=False)
print(f"✓ Preprocessed: {len(raw_original.ch_names)} channels, {raw_original.times[-1]:.1f}s")

# %% Apply GEDAI denoising
print("\n[2] Applying GEDAI denoising...")
gedai = Gedai()
duration = 2.0
overlap = 0.5

print("  Fitting GEDAI model...")
gedai.fit_raw(
    raw_original,
    duration=duration,
    overlap=overlap,
    reference_cov="leadfield",
    sensai_method="optimize",
    noise_multiplier=3.0,
    verbose=True
)
print("  ✓ Model fitted!")

print("  Denoising data...")
raw_denoised = gedai.transform_raw(raw_original, duration=duration, overlap=overlap, verbose=True)
print("  ✓ Denoising complete!")

# %% Calculate statistics
print("\n[3] Calculating statistics...")
orig_std = np.std(raw_original.get_data(), axis=1)
denoised_std = np.std(raw_denoised.get_data(), axis=1)
reduction = ((np.mean(orig_std) - np.mean(denoised_std)) / np.mean(orig_std)) * 100

print(f"\nResults:")
print(f"  Noise Reduction: {reduction:.1f}%")
print(f"  Original std: {np.mean(orig_std)*1e6:.2f} ± {np.std(orig_std)*1e6:.2f} µV")
print(f"  Denoised std:  {np.mean(denoised_std)*1e6:.2f} ± {np.std(denoised_std)*1e6:.2f} µV")

# %% Create overlay plot
print("\n[4] Creating interactive overlay plot...")
print("=" * 70)
print("Interactive Plot Controls:")
print("  ← → : Scroll through time")
print("  ↑ ↓ : Zoom in/out")
print("  D   : Toggle difference mode (show what was removed)")
print("  N   : Show denoised only")
print("  O   : Show original only")
print("  Close window to exit")
print("=" * 70)

try:
    fig, ax = plot_mne_style_overlay_interactive(
        raw_original, 
        raw_denoised,
        title="GEDAI Denoising: Original (Red) vs Denoised (Blue)"
    )
    print("\n✓ Interactive plot opened!")
    print("Use the controls above to explore the data.")
    
except Exception as e:
    print(f"\n✗ Interactive plot failed: {e}")
    print("Creating static comparison plot instead...")
    
    # Create static plot
    n_chans_to_plot = min(8, len(raw_original.ch_names))
    fig, axes = plt.subplots(n_chans_to_plot, 1, figsize=(14, 2*n_chans_to_plot))
    if n_chans_to_plot == 1:
        axes = [axes]
    
    time_slice = slice(0, min(int(10*raw_original.info['sfreq']), len(raw_original.times)))
    times = raw_original.times[time_slice]
    
    for idx in range(n_chans_to_plot):
        ch_name = raw_original.ch_names[idx]
        orig_data = raw_original.get_data()[idx, time_slice] * 1e6  # Convert to µV
        denoised_data = raw_denoised.get_data()[idx, time_slice] * 1e6
        
        axes[idx].plot(times, orig_data, 
                      color="red", alpha=0.7, linewidth=0.8,
                      label="Original" if idx == 0 else None)
        axes[idx].plot(times, denoised_data,
                      color="blue", alpha=0.7, linewidth=0.8,
                      label="Denoised" if idx == 0 else None)
        axes[idx].set_ylabel(f'{ch_name}\n(µV)', fontsize=10)
        axes[idx].grid(True, alpha=0.3)
        if idx == 0:
            axes[idx].legend(loc="upper right")
    
    axes[-1].set_xlabel('Time (s)', fontsize=12)
    plt.suptitle(f'GEDAI Denoising Results ({reduction:.1f}% noise reduction)', 
                 fontsize=14, y=0.995)
    plt.tight_layout()
    
    # Save static plot
    output_file = 'gedai_overlay_comparison.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"\n✓ Static plot saved: {output_file}")
    plt.show()

print("\n" + "=" * 70)
print("Done!")
print("=" * 70)
