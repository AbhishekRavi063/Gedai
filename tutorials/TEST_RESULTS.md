GEDAI Test Results

Test configuration

Dataset: PhysioNet EEG Motor Movement/Imagery Dataset (EEGMMIDB)
  File: S001R04.edf (Subject 1, Run 4 - Motor Imagery Task)
  Channels: 64 EEG channels
  Duration: 30 seconds (cropped from 125s for faster testing)
  Sampling rate: 160 Hz

GEDAI settings:
  Method: optimize (faster than gridsearch)
  Epoch duration: 2.0 seconds
  Overlap: 50%
  Reference covariance: leadfield
  Noise multiplier: 3.0


Expected results

The test will:
1. Load and preprocess the EEG data
2. Fit GEDAI model (finding optimal threshold) — IN PROGRESS
3. Transform/denoise the data
4. Generate visualizations
5. Calculate noise reduction statistics


Status

Current status: Running in background (PID: 38787)

Check progress:

```bash
tail -f /tmp/gedai_results.log
```

Or check the terminal output file:

```bash
cat ~/.cursor/projects/Users-abhishekr-Documents-EEG-GEDAI/terminals/961389.txt
```


What to expect

Output files:
  gedai_fit.png — Plot showing eigenvalue spectrum and optimal threshold
  gedai_comparison.png — Before/after comparison plot

Console output:
  Preprocessing steps
  GEDAI fitting progress
  Denoising progress
  Summary statistics (noise reduction %)

Expected runtime:
  Fitting: 2-5 minutes (optimize method)
  Transforming: 30-60 seconds
  Total: ~3-6 minutes


Next steps

Once complete, you'll see:
1. Fit plot: Shows how GEDAI found the optimal threshold
2. Comparison plot: Visual comparison of original vs denoised
3. Statistics: Noise reduction percentage and metrics


Notes

  The test uses optimize method instead of gridsearch for faster results
  Duration is cropped to 30 seconds for faster testing
  Full 125-second file would take longer but give more robust results
