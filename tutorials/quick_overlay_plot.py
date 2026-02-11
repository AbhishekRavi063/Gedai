"""
Quick Overlay Plot - Original vs Denoised EEG
=============================================
Creates a saved overlay comparison plot
"""

import matplotlib
matplotlib.use('Agg')  # Non-interactive for saving
import matplotlib.pyplot as plt
from mne.io import read_raw_edf
import numpy as np
from gedai import Gedai

# Load data
edf_file = "/Users/abhishekr/Documents/EEG/EEG oandf/eeg_mi_project/data/physionet_eegbci/MNE-eegbci-data/files/eegmmidb/1.0.0/S001/S001R04.edf"
print("Loading data...")
raw = read_raw_edf(edf_file, preload=True, verbose=False)
raw.crop(0, 30)
raw.pick("eeg").load_data()
raw.set_eeg_reference("average", projection=False)

# Denoise
print("Denoising with GEDAI...")
gedai = Gedai()
gedai.fit_raw(raw, duration=2.0, overlap=0.5, reference_cov="leadfield", 
               sensai_method="optimize", noise_multiplier=3.0, verbose=False)
raw_denoised = gedai.transform_raw(raw, duration=2.0, overlap=0.5, verbose=False)

# Create overlay plot
print("Creating overlay plot...")
n_chans = min(8, len(raw.ch_names))
fig, axes = plt.subplots(n_chans, 1, figsize=(14, 2*n_chans))
if n_chans == 1:
    axes = [axes]

time_slice = slice(0, min(int(10*raw.info['sfreq']), len(raw.times)))
times = raw.times[time_slice]

for idx in range(n_chans):
    ch_name = raw.ch_names[idx]
    orig = raw.get_data()[idx, time_slice] * 1e6
    denoised = raw_denoised.get_data()[idx, time_slice] * 1e6
    
    axes[idx].plot(times, orig, color="red", alpha=0.7, linewidth=0.8, label="Original" if idx == 0 else "")
    axes[idx].plot(times, denoised, color="blue", alpha=0.7, linewidth=0.8, label="Denoised" if idx == 0 else "")
    axes[idx].set_ylabel(f'{ch_name}\n(µV)', fontsize=10)
    axes[idx].grid(True, alpha=0.3)
    if idx == 0:
        axes[idx].legend(loc="upper right")

axes[-1].set_xlabel('Time (s)', fontsize=12)
orig_std = np.std(raw.get_data(), axis=1).mean() * 1e6
denoised_std = np.std(raw_denoised.get_data(), axis=1).mean() * 1e6
reduction = ((orig_std - denoised_std) / orig_std) * 100

plt.suptitle(f'GEDAI Denoising: Original (Red) vs Denoised (Blue) - {reduction:.1f}% Noise Reduction', 
             fontsize=14, y=0.995)
plt.tight_layout()
plt.savefig('gedai_overlay_comparison.png', dpi=150, bbox_inches='tight')
print("✓ Saved: gedai_overlay_comparison.png")
plt.close()
