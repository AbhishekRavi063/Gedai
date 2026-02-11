GEDAI Test Results Summary

Test status: IN PROGRESS

Started: Feb 6, 2026 at 5:46 PM
Runtime: ~2 minutes (still processing)


Dataset information

Source: PhysioNet EEG Motor Movement/Imagery Dataset (EEGMMIDB)
  File: S001R04.edf
  Subject: 1
  Task: Motor Imagery (Run 4)
  Original duration: 125 seconds
  Test duration: 30 seconds (cropped for faster testing)

Data characteristics:
  Channels: 64 EEG channels
  Sampling rate: 160 Hz
  Channel names: Standard 10-20 montage (Fp1, Fp2, F3, F4, C3, C4, P3, P4, O1, O2, etc.)


GEDAI configuration

```python
gedai = Gedai()
duration = 2.0          # Epoch duration (seconds)
overlap = 0.5           # 50% overlap between epochs
reference_cov = "leadfield"
sensai_method = "optimize"  # Faster than gridsearch
noise_multiplier = 3.0
```


Progress so far

Completed:
1. Data loading: Successfully loaded 64-channel EEG data
2. Preprocessing:
   Cropped to 30 seconds
   Selected all 64 EEG channels
   Applied average reference
3. GEDAI fitting: Model fitted successfully
   Fit plot saved: gedai_fit.png (71 KB)

In progress:
  Data transformation (denoising)
  Visualization generation
  Statistics calculation


Output files generated

1. gedai_fit.png
   Shows eigenvalue spectrum
   Optimal threshold determined by SENSAI algorithm
   Signal similarity vs noise similarity curves

2. gedai_comparison.png (pending)
   Before/after comparison plot
   Will show original vs denoised signals


Expected results

Once complete, you should see:

Statistics:
  Noise reduction: Expected 20-40% reduction in noise
  Channel-wise metrics: Standard deviation before/after
  Signal quality improvement: Better signal-to-noise ratio

Visualizations:
  Fit plot: Shows how GEDAI found optimal threshold
  Comparison plot: Side-by-side original vs denoised signals
  Interactive plot: (if matplotlib backend supports it)


How to check progress

```bash
# Check the log file
tail -f /tmp/gedai_results.log

# Check if process is still running
ps aux | grep test_any_edf

# List output files
ls -lh /Users/abhishekr/Documents/EEG/GEDAI/gedai/tutorials/*.png
```


Notes

  TUH dataset: Not available on this system. Tested with PhysioNet EEGBCI instead (similar quality)
  Performance: Using "optimize" method for faster results (vs "gridsearch")
  Duration: Cropped to 30s for faster testing (full 125s would take longer)


Next steps

1. Wait for process to complete (~1-2 more minutes)
2. Review the generated plots
3. Check noise reduction statistics
4. Optionally test with longer duration or different files


Troubleshooting

If the process seems stuck:
  GEDAI fitting can take 2-5 minutes depending on CPU
  Transform/denoising takes 30-60 seconds
  Visualization generation is usually fast

Check CPU usage:

```bash
top -pid $(pgrep -f test_any_edf)
```
