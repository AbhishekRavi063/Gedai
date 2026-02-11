"""
Run GEDAI on new data (ds006095 or fallback) and produce clear BEFORE / AFTER results.
Tutorials are left unchanged; this script is for testing and before/after comparison.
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
    get_physionet_edf,
    find_first_eeg_file,
)

# Output prefix for new-dataset results
OUTPUT_PREFIX = "ds006095_"


def get_input_file():
    """Use ds006095 if available, else PhysioNet (and report which)."""
    data_dir = get_ds006095_dir()
    if os.path.isdir(data_dir):
        edf = find_first_eeg_file(data_dir)
        if edf:
            return edf, "ds006095"
    try:
        return get_physionet_edf(), "physionet"
    except FileNotFoundError:
        return None, None


def main():
    print("=" * 70)
    print("GEDAI – Before / After results")
    print("=" * 70)

    edf_file, dataset_name = get_input_file()
    if not edf_file:
        print("\nNo data found. Download ds006095 or set GEDAI_PHYSIONET_EDF.")
        print("  ./download_ds006095.sh")
        raise SystemExit(1)

    if dataset_name == "physionet":
        print("\n(Using PhysioNet for run; set GEDAI_DS006095_DIR for ds006095)\n")

    print(f"[1] Loading: {os.path.basename(edf_file)}")
    raw = read_raw_edf(edf_file, preload=True, verbose=False)
    print(f"    Channels: {len(raw.ch_names)}, Duration: {raw.times[-1]:.1f}s, fs: {raw.info['sfreq']} Hz")

    raw.crop(0, min(30, raw.times[-1]))
    raw.pick("eeg", verbose=False)
    raw.load_data()
    raw.set_eeg_reference("average", projection=False)

    # BEFORE stats
    before_std = np.std(raw.get_data(), axis=1)
    before_mean_uv = np.mean(before_std) * 1e6
    print(f"\n    BEFORE (original): {before_mean_uv:.2f} µV (mean std across channels)")

    # GEDAI: broadband then spectral
    print("\n[2] Fitting and applying GEDAI (broadband + spectral)...")
    gedai_bc = Gedai()
    gedai_bc.fit_raw(
        raw,
        duration=2.0,
        overlap=0.5,
        reference_cov="leadfield",
        sensai_method="optimize",
        noise_multiplier=6.0,
        verbose=False,
    )
    raw_bc = gedai_bc.transform_raw(raw, duration=2.0, overlap=0.5, verbose=False)

    gedai_spectral = Gedai(wavelet_type='haar', wavelet_level=5, wavelet_low_cutoff=2.0)
    gedai_spectral.fit_raw(
        raw_bc,
        duration=2.0,
        overlap=0.5,
        reference_cov="leadfield",
        sensai_method="optimize",
        noise_multiplier=3.0,
        verbose=False,
    )
    raw_after = gedai_spectral.transform_raw(raw_bc, duration=2.0, overlap=0.5, verbose=False)

    # AFTER stats
    after_std = np.std(raw_after.get_data(), axis=1)
    after_mean_uv = np.mean(after_std) * 1e6
    reduction_pct = ((np.mean(before_std) - np.mean(after_std)) / np.mean(before_std)) * 100
    print(f"    AFTER (GEDAI):    {after_mean_uv:.2f} µV (mean std across channels)")
    print(f"    Noise reduction:  {reduction_pct:.1f}%")

    # --- BEFORE / AFTER summary ---
    print("\n" + "=" * 70)
    print("BEFORE AND AFTER RESULTS")
    print("=" * 70)
    print(f"  Dataset:     {dataset_name}")
    print(f"  BEFORE:      {before_mean_uv:.2f} µV  (original EEG)")
    print(f"  AFTER:       {after_mean_uv:.2f} µV  (GEDAI denoised)")
    print(f"  Reduction:   {reduction_pct:.1f}%")
    print("=" * 70)

    # Dedicated before/after plot (2 panels: before, after)
    n_chans = min(6, len(raw.ch_names))
    time_slice = slice(0, min(int(8 * raw.info['sfreq']), len(raw.times)))
    times = raw.times[time_slice]

    fig, axes = plt.subplots(2, 1, figsize=(14, 6))
    # Before
    ax_before = axes[0]
    for idx in range(n_chans):
        ax_before.plot(
            times,
            raw.get_data()[idx, time_slice] * 1e6,
            alpha=0.7,
            linewidth=0.8,
            label=raw.ch_names[idx],
        )
    ax_before.set_ylabel("Amplitude (µV)", fontsize=11)
    ax_before.set_title("BEFORE – Original EEG", fontsize=12)
    ax_before.legend(ncol=min(6, n_chans), fontsize=8)
    ax_before.grid(True, alpha=0.3)

    # After
    ax_after = axes[1]
    for idx in range(n_chans):
        ax_after.plot(
            times,
            raw_after.get_data()[idx, time_slice] * 1e6,
            alpha=0.7,
            linewidth=0.8,
            label=raw.ch_names[idx],
        )
    ax_after.set_ylabel("Amplitude (µV)", fontsize=11)
    ax_after.set_title("AFTER – GEDAI denoised", fontsize=12)
    ax_after.legend(ncol=min(6, n_chans), fontsize=8)
    ax_after.grid(True, alpha=0.3)
    ax_after.set_xlabel("Time (s)", fontsize=11)

    plt.suptitle(
        f"GEDAI before/after ({dataset_name}) – {reduction_pct:.1f}% noise reduction",
        fontsize=13,
        y=1.02,
    )
    plt.tight_layout()
    before_after_fig = f"{OUTPUT_PREFIX}gedai_before_after.png"
    plt.savefig(before_after_fig, dpi=150, bbox_inches='tight')
    print(f"\nSaved: {before_after_fig}")
    plt.close()

    # Overlay comparison (original vs denoised on same axes)
    fig2, axes2 = plt.subplots(n_chans, 1, figsize=(14, 2.0 * n_chans))
    if n_chans == 1:
        axes2 = [axes2]
    for idx in range(n_chans):
        axes2[idx].plot(times, raw.get_data()[idx, time_slice] * 1e6, color="red", alpha=0.6, label="Before", linewidth=0.8)
        axes2[idx].plot(times, raw_after.get_data()[idx, time_slice] * 1e6, color="blue", alpha=0.7, label="After", linewidth=0.8)
        axes2[idx].set_ylabel(f"{raw.ch_names[idx]} (µV)")
        axes2[idx].legend(loc="upper right", fontsize=8)
        axes2[idx].grid(True, alpha=0.3)
    axes2[-1].set_xlabel("Time (s)")
    plt.suptitle(f"Before vs After – {dataset_name} ({reduction_pct:.1f}% reduction)", fontsize=12, y=1.0)
    plt.tight_layout()
    overlay_fig = f"{OUTPUT_PREFIX}gedai_before_after_overlay.png"
    plt.savefig(overlay_fig, dpi=150, bbox_inches='tight')
    print(f"Saved: {overlay_fig}")
    plt.close()

    # PSD before/after
    freqs, psd_before = signal.welch(raw.get_data(), fs=raw.info['sfreq'], nperseg=2048, axis=1)
    _, psd_after = signal.welch(raw_after.get_data(), fs=raw.info['sfreq'], nperseg=2048, axis=1)
    fig3, ax3 = plt.subplots(figsize=(10, 5))
    ax3.semilogy(freqs, np.mean(psd_before, axis=0), 'r-', alpha=0.8, label='Before', linewidth=1.5)
    ax3.semilogy(freqs, np.mean(psd_after, axis=0), 'b-', alpha=0.8, label='After', linewidth=1.5)
    ax3.set_xlim(0, 80)
    ax3.set_xlabel("Frequency (Hz)")
    ax3.set_ylabel("Power Spectral Density (µV²/Hz)")
    ax3.set_title("Before vs After (PSD)")
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    plt.tight_layout()
    psd_fig = f"{OUTPUT_PREFIX}gedai_before_after_psd.png"
    plt.savefig(psd_fig, dpi=150, bbox_inches='tight')
    print(f"Saved: {psd_fig}")
    plt.close()

    print("\nDone. Before/after results above and in " + OUTPUT_PREFIX + "*.png")


if __name__ == "__main__":
    main()
