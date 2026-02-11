"""
GEDAI Test with TUH EEG Corpus
===============================

This script tests GEDAI denoising on the Temple University Hospital (TUH) EEG Corpus,
which is one of the best real-world noisy EEG datasets for testing denoising methods.

TUH EEG Corpus characteristics:
- Clinical hospital EEG (patients moving, talking, electrodes loose)
- Huge artifacts: muscle, eye, movement, hardware drift
- Very long recordings (hours)
- Multi-channel clinical montages
- Extremely noisy (real-world level)

Note: TUH EEG Corpus requires registration and download from:
https://isip.piconepress.com/projects/nedc/html/tuh_eeg/

You can also use braindecode library to load TUH data:
    pip install braindecode
    from braindecode.datasets import TUH
"""

import os
import sys
import matplotlib.pyplot as plt
from mne.io import read_raw_edf
import numpy as np

from gedai import Gedai
from gedai.viz import plot_mne_style_overlay_interactive

# %% Configuration
# Path to TUH EEG data directory
# Update this to point to your TUH EEG Corpus directory
TUH_DATA_PATH = os.environ.get('TUH_DATA_PATH', None)

# Alternative: Try to find TUH data in common locations
if TUH_DATA_PATH is None:
    possible_paths = [
        os.path.expanduser('~/tuh_eeg'),
        os.path.expanduser('~/data/tuh_eeg'),
        os.path.expanduser('~/Downloads/tuh_eeg'),
        '/data/tuh_eeg',
    ]
    for path in possible_paths:
        if os.path.exists(path):
            TUH_DATA_PATH = path
            print(f"Found TUH data at: {TUH_DATA_PATH}")
            break

# Duration to process (in seconds) - TUH files can be hours long
PROCESS_DURATION = 60  # Process first 60 seconds for testing

# %% Try to load TUH data
def find_tuh_edf_files(data_path, max_files=1):
    """Find EDF files in TUH directory structure."""
    edf_files = []
    if data_path is None or not os.path.exists(data_path):
        return edf_files
    
    # TUH structure: tuh_eeg/v1.1.0/edf/{train|eval|dev}/{patient_id}/{session_id}/{file}.edf
    for root, dirs, files in os.walk(data_path):
        for file in files:
            if file.endswith('.edf') or file.endswith('.EDF'):
                edf_files.append(os.path.join(root, file))
                if len(edf_files) >= max_files:
                    return edf_files
    return edf_files

def load_tuh_with_braindecode():
    """Try to load TUH data using braindecode library."""
    try:
        from braindecode.datasets import TUH
        
        tuh_path = TUH_DATA_PATH or os.path.expanduser('~/tuh_eeg')
        print(f"Attempting to load TUH data from: {tuh_path}")
        
        # Load a small subset for testing
        tuh = TUH(
            path=tuh_path,
            recording_ids=None,  # Load all available
            target_name=None,
            preload=False,
            n_jobs=1
        )
        
        if len(tuh) > 0:
            # Get first recording
            dataset = tuh.datasets[0]
            raw = dataset.raw
            print(f"Loaded TUH recording: {len(raw.ch_names)} channels, {raw.times[-1]:.1f} seconds")
            return raw
        else:
            print("No TUH recordings found in the specified path")
            return None
            
    except ImportError:
        print("braindecode not installed. Install with: pip install braindecode")
        return None
    except Exception as e:
        print(f"Error loading TUH with braindecode: {e}")
        return None

# %% Load TUH EEG data
print("=" * 70)
print("GEDAI Test with TUH EEG Corpus")
print("=" * 70)

raw = None

# Method 1: Try braindecode (recommended)
print("\n[1] Attempting to load TUH data using braindecode...")
raw = load_tuh_with_braindecode()

# Method 2: Try direct EDF file loading
if raw is None:
    print("\n[2] Attempting to find and load TUH EDF files directly...")
    edf_files = find_tuh_edf_files(TUH_DATA_PATH, max_files=1)
    
    if edf_files:
        print(f"Found EDF file: {edf_files[0]}")
        try:
            raw = read_raw_edf(edf_files[0], preload=True, verbose=False)
            print(f"Loaded: {len(raw.ch_names)} channels, {raw.times[-1]:.1f} seconds")
        except Exception as e:
            print(f"Error loading EDF file: {e}")
            raw = None
    else:
        print("No EDF files found. Please:")
        print("  1. Download TUH EEG Corpus from: https://isip.piconepress.com/projects/nedc/html/tuh_eeg/")
        print("  2. Set TUH_DATA_PATH environment variable, or")
        print("  3. Place data in ~/tuh_eeg/ directory")
        print("\nAlternatively, install braindecode: pip install braindecode")

# Method 3: Use a sample file if available
if raw is None:
    print("\n[3] No TUH data found. Creating a test with instructions...")
    print("\n" + "=" * 70)
    print("INSTRUCTIONS TO USE TUH EEG CORPUS:")
    print("=" * 70)
    print("""
1. Register and download TUH EEG Corpus:
   https://isip.piconepress.com/projects/nedc/html/tuh_eeg/

2. Install braindecode (recommended):
   pip install braindecode

3. Set the data path:
   export TUH_DATA_PATH=/path/to/tuh_eeg
   
   OR place data in: ~/tuh_eeg/

4. Run this script again

Example with braindecode:
    from braindecode.datasets import TUH
    tuh = TUH(path='/path/to/tuh_eeg', preload=False)
    raw = tuh.datasets[0].raw
    """)
    sys.exit(0)

# %% Preprocess TUH data
print("\n" + "=" * 70)
print("Preprocessing TUH EEG data")
print("=" * 70)

# Crop to manageable duration for testing
if raw.times[-1] > PROCESS_DURATION:
    print(f"Cropping to first {PROCESS_DURATION} seconds (original: {raw.times[-1]:.1f}s)")
    raw.crop(0, PROCESS_DURATION)

# Select EEG channels only
print(f"Original channels: {len(raw.ch_names)}")
if 'eeg' in [ch_type.lower() for ch_type in raw.get_channel_types()]:
    raw.pick('eeg')
    print(f"EEG channels selected: {len(raw.ch_names)}")
else:
    # If no 'eeg' type, try to pick common EEG channel names
    eeg_chans = [ch for ch in raw.ch_names if any(x in ch.upper() for x in ['EEG', 'FP', 'F', 'C', 'P', 'O', 'T', 'A'])]
    if eeg_chans:
        raw.pick(eeg_chans)
        print(f"Selected {len(eeg_chans)} EEG-like channels")
    else:
        print("Warning: Could not identify EEG channels. Using all channels.")

# Load data into memory
raw.load_data()

# Apply average reference
print("Applying average reference...")
raw.set_eeg_reference("average", projection=False)

# Check channel names compatibility with GEDAI leadfield
print(f"\nChannel names: {raw.ch_names[:10]}{'...' if len(raw.ch_names) > 10 else ''}")
print(f"Sampling rate: {raw.info['sfreq']} Hz")
print(f"Duration: {raw.times[-1]:.1f} seconds")

# %% Apply GEDAI
print("\n" + "=" * 70)
print("Applying GEDAI Denoising")
print("=" * 70)

# Initialize GEDAI
gedai = Gedai()

# Configuration
duration = 2.0  # Epoch duration in seconds
overlap = 0.5   # Overlap between epochs
reference_cov = "leadfield"
sensai_method = "gridsearch"  # Use "optimize" for faster but similar results
noise_multiplier = 3.0

print(f"\nFitting GEDAI model...")
print(f"  - Epoch duration: {duration}s")
print(f"  - Overlap: {overlap*100}%")
print(f"  - SENSAI method: {sensai_method}")
print(f"  - Noise multiplier: {noise_multiplier}")

# Fit GEDAI model
try:
    gedai.fit_raw(
        raw,
        duration=duration,
        overlap=overlap,
        reject_by_annotation=False,
        reference_cov=reference_cov,
        sensai_method=sensai_method,
        noise_multiplier=noise_multiplier,
        verbose=True,
    )
    
    print("\n✓ GEDAI model fitted successfully!")
    
    # Plot the fit results
    print("\nPlotting fit results...")
    fig = gedai.plot_fit()
    plt.savefig('tuh_gedai_fit.png', dpi=150, bbox_inches='tight')
    print("Saved fit plot to: tuh_gedai_fit.png")
    plt.show()
    
except Exception as e:
    print(f"\n✗ Error during GEDAI fitting: {e}")
    print("\nThis might be due to:")
    print("  - Channel names not matching standard 10-20 montage")
    print("  - Too few channels")
    print("  - Data quality issues")
    print("\nTrying to continue with transform anyway...")
    
    # If fitting fails, we can't transform, so exit
    sys.exit(1)

# %% Transform (denoise) the data
print("\n" + "=" * 70)
print("Denoising TUH EEG data")
print("=" * 70)

try:
    raw_corrected = gedai.transform_raw(
        raw,
        duration=duration,
        overlap=overlap,
        verbose=True
    )
    
    print("\n✓ Denoising completed successfully!")
    
except Exception as e:
    print(f"\n✗ Error during denoising: {e}")
    sys.exit(1)

# %% Visualize results
print("\n" + "=" * 70)
print("Visualizing Results")
print("=" * 70)

print("\nCreating interactive comparison plot...")
print("(This will open in a new window)")

try:
    plot_mne_style_overlay_interactive(raw, raw_corrected)
    print("\n✓ Visualization complete!")
except Exception as e:
    print(f"\nNote: Interactive plot failed ({e})")
    print("Creating static comparison plots instead...")
    
    # Create static plots
    import matplotlib.pyplot as plt
    
    # Plot a few channels
    ch_names_to_plot = raw.ch_names[:min(6, len(raw.ch_names))]
    fig, axes = plt.subplots(len(ch_names_to_plot), 1, figsize=(12, 2*len(ch_names_to_plot)))
    if len(ch_names_to_plot) == 1:
        axes = [axes]
    
    time_slice = slice(0, min(10000, len(raw.times)))  # First 10 seconds or less
    
    for idx, ch_name in enumerate(ch_names_to_plot):
        ch_idx = raw.ch_names.index(ch_name)
        axes[idx].plot(
            raw.times[time_slice],
            raw.get_data()[ch_idx, time_slice] * 1e6,  # Convert to microvolts
            label='Original',
            alpha=0.7,
            linewidth=0.5
        )
        axes[idx].plot(
            raw_corrected.times[time_slice],
            raw_corrected.get_data()[ch_idx, time_slice] * 1e6,
            label='GEDAI Denoised',
            alpha=0.7,
            linewidth=0.5
        )
        axes[idx].set_ylabel(f'{ch_name}\n(µV)')
        axes[idx].legend()
        axes[idx].grid(True, alpha=0.3)
    
    axes[-1].set_xlabel('Time (s)')
    plt.suptitle('TUH EEG: Original vs GEDAI Denoised', fontsize=14, y=0.995)
    plt.tight_layout()
    plt.savefig('tuh_gedai_comparison.png', dpi=150, bbox_inches='tight')
    print("Saved comparison plot to: tuh_gedai_comparison.png")
    plt.show()

# %% Summary statistics
print("\n" + "=" * 70)
print("Summary Statistics")
print("=" * 70)

original_data = raw.get_data()
corrected_data = raw_corrected.get_data()

# Calculate some metrics
original_std = np.std(original_data, axis=1)
corrected_std = np.std(corrected_data, axis=1)

print(f"\nChannel-wise standard deviation (noise level indicator):")
print(f"  Original:  mean={np.mean(original_std)*1e6:.2f} µV, std={np.std(original_std)*1e6:.2f} µV")
print(f"  Denoised:  mean={np.mean(corrected_std)*1e6:.2f} µV, std={np.std(corrected_std)*1e6:.2f} µV")
print(f"  Reduction: {((np.mean(original_std) - np.mean(corrected_std)) / np.mean(original_std) * 100):.1f}%")

print("\n" + "=" * 70)
print("Test completed successfully!")
print("=" * 70)
