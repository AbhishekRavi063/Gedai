Quick Start: Testing GEDAI with TUH EEG Corpus

Why TUH EEG Corpus?

Best real-world noisy EEG dataset for testing denoising methods:
  Clinical hospital EEG (patients moving, talking, electrodes loose)
  Huge artifacts: muscle, eye, movement, hardware drift
  Very long recordings (hours)
  Multi-channel clinical montages
  Extremely noisy (real-world level)
  Massive dataset (thousands of subjects)


Step 1: Get TUH EEG data

Option A: Download from official source (recommended)

1. Register at: https://isip.piconepress.com/projects/nedc/html/tuh_eeg/
2. Download the dataset (requires registration, free for research)
3. Extract to a directory (e.g., ~/tuh_eeg/)

Option B: Use sample data

If you have any EDF files (not necessarily TUH), you can test GEDAI:

```python
from mne.io import read_raw_edf
raw = read_raw_edf('your_file.edf', preload=True)
```


Step 2: Install dependencies

```bash
pip install braindecode mne matplotlib numpy
```


Step 3: Run the test script

```bash
cd /Users/abhishekr/Documents/EEG/GEDAI/gedai/tutorials
python3 test_tuh_gedai.py
```

Or set the data path:

```bash
export TUH_DATA_PATH=/path/to/tuh_eeg
python3 test_tuh_gedai.py
```


Step 4: Using braindecode (recommended)

```python
from braindecode.datasets import TUH

# Load TUH data
tuh = TUH(
    path='/path/to/tuh_eeg',
    preload=False,
    n_jobs=1
)

# Get first recording
raw = tuh.datasets[0].raw

# Apply GEDAI (see test_tuh_gedai.py for full example)
from gedai import Gedai
gedai = Gedai()
gedai.fit_raw(raw, duration=2.0, overlap=0.5)
raw_denoised = gedai.transform_raw(raw)
```


What the script does

1. Loads TUH EEG data (or any EDF file)
2. Preprocesses the data (crops, selects EEG channels, applies average reference)
3. Fits GEDAI model to find optimal denoising threshold
4. Transforms the data to remove noise/artifacts
5. Visualizes before/after comparison
6. Reports statistics (noise reduction metrics)


Expected output

  Fit plot: Shows eigenvalue spectrum and optimal threshold
  Comparison plot: Interactive visualization of original vs denoised
  Statistics: Noise reduction percentage, channel-wise metrics


Troubleshooting

Channel name issues

If GEDAI fails due to channel names not matching 10-20 montage:
  The script will show which channels were matched
  You may need to rename channels to standard 10-20 names

Memory issues

TUH files can be very large. The script automatically crops to 60 seconds for testing.
Adjust PROCESS_DURATION in the script if needed.

No data found

  Check that TUH_DATA_PATH points to the correct directory
  Verify EDF files exist in the directory
  Try installing braindecode: pip install braindecode


Next steps

  Test on multiple TUH recordings
  Compare denoising quality metrics
  Use spectral GEDAI for frequency-specific denoising
  Test on different artifact types (muscle, eye, movement)
