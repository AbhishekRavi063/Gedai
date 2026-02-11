"""
Test Spectral GEDAI for High-Frequency Noise Removal
=====================================================

This script compares broadband GEDAI vs spectral GEDAI,
focusing on removing high-frequency noise.
"""

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from mne.io import read_raw_edf
import numpy as np
import os

from gedai import Gedai

from dataset_paths import get_physionet_edf

# %% Configuration (PhysioNet – kept for comparison with ds006095)
EDF_FILE = get_physionet_edf()

print("=" * 70)
print("Spectral GEDAI Test - High-Frequency Noise Removal")
print("=" * 70)

# %% Load and preprocess
print("\n[1] Loading EEG data...")
raw = read_raw_edf(EDF_FILE, preload=True, verbose=False)
print(f"✓ Loaded: {len(raw.ch_names)} channels, {raw.times[-1]:.1f} seconds")

raw.crop(0, 30)  # 30 seconds for testing
raw.pick("eeg").load_data()
raw.set_eeg_reference("average", projection=False)
print(f"✓ Preprocessed: {len(raw.ch_names)} channels, {raw.times[-1]:.1f}s")

# %% Step 1: Broadband GEDAI (baseline)
print("\n[2] Step 1: Broadband GEDAI (baseline)...")
gedai_broadband = Gedai()
print("  Fitting broadband model...")
gedai_broadband.fit_raw(
    raw,
    duration=2.0,
    overlap=0.5,
    reference_cov="leadfield",
    sensai_method="optimize",
    noise_multiplier=3.0,
    verbose=True
)
print("  Denoising...")
raw_broadband = gedai_broadband.transform_raw(raw, duration=2.0, overlap=0.5, verbose=False)
print("  ✓ Broadband denoising complete!")

# Calculate broadband stats
broadband_std = np.std(raw_broadband.get_data(), axis=1)
print(f"  Broadband result: {np.mean(broadband_std)*1e6:.2f} ± {np.std(broadband_std)*1e6:.2f} µV")

# %% Step 2: Spectral GEDAI (recommended pipeline)
print("\n[3] Step 2: Spectral GEDAI (recommended two-step pipeline)...")
print("  Step 2a: Broadband GEDAI (conservative, noise_multiplier=6.0)...")
gedai_broadband_conservative = Gedai()
gedai_broadband_conservative.fit_raw(
    raw,
    duration=2.0,
    overlap=0.5,
    reference_cov="leadfield",
    sensai_method="optimize",
    noise_multiplier=6.0,  # Conservative - preserve signals
    verbose=True
)
raw_broadband_conservative = gedai_broadband_conservative.transform_raw(
    raw, duration=2.0, overlap=0.5, verbose=False
)
print("  ✓ Conservative broadband complete!")

print("  Step 2b: Spectral GEDAI on cleaned data...")
# Spectral GEDAI: wavelet_level=5 decomposes into frequency bands
# wavelet_low_cutoff=2 Hz excludes very low frequencies
gedai_spectral = Gedai(
    wavelet_type='haar',
    wavelet_level=5,  # 5 frequency bands
    wavelet_low_cutoff=2.0  # Exclude frequencies below 2 Hz
)
gedai_spectral.fit_raw(
    raw_broadband_conservative,
    duration=2.0,  # Will be auto-adjusted for wavelet
    overlap=0.5,
    reference_cov="leadfield",
    sensai_method="optimize",
    noise_multiplier=3.0,
    verbose=True
)
raw_spectral = gedai_spectral.transform_raw(
    raw_broadband_conservative, duration=2.0, overlap=0.5, verbose=False
)
print("  ✓ Spectral denoising complete!")

# Calculate spectral stats
spectral_std = np.std(raw_spectral.get_data(), axis=1)
print(f"  Spectral result: {np.mean(spectral_std)*1e6:.2f} ± {np.std(spectral_std)*1e6:.2f} µV")

# %% Calculate improvements
print("\n[4] Calculating improvements...")
orig_std = np.std(raw.get_data(), axis=1)
broadband_reduction = ((np.mean(orig_std) - np.mean(broadband_std)) / np.mean(orig_std)) * 100
spectral_reduction = ((np.mean(orig_std) - np.mean(spectral_std)) / np.mean(orig_std)) * 100
spectral_vs_broadband = ((np.mean(broadband_std) - np.mean(spectral_std)) / np.mean(broadband_std)) * 100

print(f"\nResults Summary:")
print(f"  Original:        {np.mean(orig_std)*1e6:.2f} ± {np.std(orig_std)*1e6:.2f} µV")
print(f"  Broadband:       {np.mean(broadband_std)*1e6:.2f} ± {np.std(broadband_std)*1e6:.2f} µV ({broadband_reduction:.1f}% reduction)")
print(f"  Spectral:        {np.mean(spectral_std)*1e6:.2f} ± {np.std(spectral_std)*1e6:.2f} µV ({spectral_reduction:.1f}% reduction)")
print(f"  Spectral vs Broadband: {spectral_vs_broadband:.1f}% additional reduction")

# %% Create comparison plot
print("\n[5] Creating comparison plot...")
n_chans = min(8, len(raw.ch_names))
fig, axes = plt.subplots(n_chans, 1, figsize=(16, 2.5*n_chans))
if n_chans == 1:
    axes = [axes]

time_slice = slice(0, min(int(10*raw.info['sfreq']), len(raw.times)))
times = raw.times[time_slice]

for idx in range(n_chans):
    ch_name = raw.ch_names[idx]
    orig = raw.get_data()[idx, time_slice] * 1e6
    broadband = raw_broadband.get_data()[idx, time_slice] * 1e6
    spectral = raw_spectral.get_data()[idx, time_slice] * 1e6
    
    axes[idx].plot(times, orig, color="red", alpha=0.6, linewidth=0.7, 
                   label="Original" if idx == 0 else "")
    axes[idx].plot(times, broadband, color="orange", alpha=0.7, linewidth=0.8,
                   label="Broadband GEDAI" if idx == 0 else "")
    axes[idx].plot(times, spectral, color="blue", alpha=0.7, linewidth=0.8,
                   label="Spectral GEDAI" if idx == 0 else "")
    axes[idx].set_ylabel(f'{ch_name}\n(µV)', fontsize=10)
    axes[idx].grid(True, alpha=0.3)
    if idx == 0:
        axes[idx].legend(loc="upper right", fontsize=9)

axes[-1].set_xlabel('Time (s)', fontsize=12)
plt.suptitle(
    f'GEDAI Comparison: Original vs Broadband vs Spectral\n'
    f'Broadband: {broadband_reduction:.1f}% reduction | '
    f'Spectral: {spectral_reduction:.1f}% reduction | '
    f'Additional: {spectral_vs_broadband:.1f}%',
    fontsize=13, y=0.995
)
plt.tight_layout()
plt.savefig('gedai_spectral_comparison.png', dpi=150, bbox_inches='tight')
print("✓ Saved: gedai_spectral_comparison.png")

# %% Create fit plot for spectral
print("\n[6] Creating spectral GEDAI fit plot...")
fig = gedai_spectral.plot_fit()
plt.savefig('gedai_spectral_fit.png', dpi=150, bbox_inches='tight')
print("✓ Saved: gedai_spectral_fit.png")
plt.close()

# %% Frequency analysis
print("\n[7] Frequency analysis...")
from scipy import signal

# Compute power spectral density
freqs_orig, psd_orig = signal.welch(raw.get_data(), fs=raw.info['sfreq'], 
                                     nperseg=2048, axis=1)
freqs_broadband, psd_broadband = signal.welch(raw_broadband.get_data(), 
                                               fs=raw.info['sfreq'],
                                               nperseg=2048, axis=1)
freqs_spectral, psd_spectral = signal.welch(raw_spectral.get_data(),
                                            fs=raw.info['sfreq'],
                                            nperseg=2048, axis=1)

# Average across channels
psd_orig_mean = np.mean(psd_orig, axis=0)
psd_broadband_mean = np.mean(psd_broadband, axis=0)
psd_spectral_mean = np.mean(psd_spectral, axis=0)

# Plot PSD
fig, ax = plt.subplots(figsize=(12, 6))
ax.semilogy(freqs_orig, psd_orig_mean, 'r-', alpha=0.7, linewidth=1.5, label='Original')
ax.semilogy(freqs_broadband, psd_broadband_mean, 'orange', alpha=0.7, linewidth=1.5, 
            label='Broadband GEDAI')
ax.semilogy(freqs_spectral, psd_spectral_mean, 'b-', alpha=0.7, linewidth=1.5,
            label='Spectral GEDAI')
ax.set_xlabel('Frequency (Hz)', fontsize=12)
ax.set_ylabel('Power Spectral Density (µV²/Hz)', fontsize=12)
ax.set_title('Frequency Domain: Power Spectral Density Comparison', fontsize=13)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
ax.set_xlim(0, 80)  # Focus on 0-80 Hz
plt.tight_layout()
plt.savefig('gedai_frequency_comparison.png', dpi=150, bbox_inches='tight')
print("✓ Saved: gedai_frequency_comparison.png")
plt.close()

# High-frequency noise reduction (30-80 Hz)
hf_mask = (freqs_orig >= 30) & (freqs_orig <= 80)
hf_power_orig = np.trapz(psd_orig_mean[hf_mask], freqs_orig[hf_mask])
hf_power_broadband = np.trapz(psd_broadband_mean[hf_mask], freqs_broadband[hf_mask])
hf_power_spectral = np.trapz(psd_spectral_mean[hf_mask], freqs_spectral[hf_mask])

hf_reduction_broadband = ((hf_power_orig - hf_power_broadband) / hf_power_orig) * 100
hf_reduction_spectral = ((hf_power_orig - hf_power_spectral) / hf_power_orig) * 100

print(f"\nHigh-Frequency Noise (30-80 Hz) Reduction:")
print(f"  Original power:     {hf_power_orig:.2e} µV²/Hz")
print(f"  Broadband:         {hf_power_broadband:.2e} µV²/Hz ({hf_reduction_broadband:.1f}% reduction)")
print(f"  Spectral:          {hf_power_spectral:.2e} µV²/Hz ({hf_reduction_spectral:.1f}% reduction)")

print("\n" + "=" * 70)
print("Spectral GEDAI Test Complete!")
print("=" * 70)
print("\nGenerated files:")
print("  - gedai_spectral_comparison.png (time domain comparison)")
print("  - gedai_spectral_fit.png (spectral GEDAI fit plot)")
print("  - gedai_frequency_comparison.png (frequency domain comparison)")
