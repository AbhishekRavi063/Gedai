The Complete Pipeline: Broadband → Spectral

Yes. Spectral is applied after Broadband.

The recommended pipeline is a two-step process.


The complete flow

```
                    ORIGINAL SIGNAL
              (Noisy EEG with artifacts)
                 32.88 ± 11.41 µV
                            ↓
         STEP 1: BROADBAND GEDAI
         (Conservative - noise_multiplier=6.0)

 How it works:
   Processes ALL frequencies together
   Uses ONE threshold for entire signal
   Compares to leadfield template
   Removes large artifacts and general noise

 What it removes:
   Large amplitude artifacts (eye blinks, muscle)
   General noise
   Still leaves high-frequency noise

 Result: 19.2% noise reduction
 Output: 26.56 ± 6.25 µV
                            ↓
         STEP 2: SPECTRAL GEDAI
         (Applied to cleaned data from Step 1)

 How it works:
   1. Wavelet Decomposition:
      Break signal into 6 frequency bands

   2. Apply GEDAI to Each Band:
      Band 1 (0-5 Hz)    → Clean separately
      Band 2 (5-10 Hz)   → Clean separately
      Band 3 (10-20 Hz)  → Clean separately
      Band 4 (20-40 Hz)  → Clean separately
      Band 5 (40-80 Hz)  → Clean separately (High-freq!)
      Band 6 (80+ Hz)    → Clean separately

   3. Recombine:
      Put all cleaned bands back together

 What it removes:
   High-frequency noise (30-80 Hz)
   Frequency-specific artifacts
   Remaining noise in specific bands

 Result: +9.7% additional noise reduction
 Output: 23.99 ± 5.37 µV
                            ↓
                    FINAL RESULT
           27.0% Total Noise Reduction
           38.9% High-Frequency Noise Reduction
              (Much cleaner signal!)
```


Side-by-side comparison

Broadband GEDAI (Step 1)

  Input: Original noisy signal
  Method: Single GEDAI application
  Processing: All frequencies together
  Threshold: One threshold for all
  Noise multiplier: 6.0 (conservative)
  Removes: Large artifacts, general noise
  Result: 19.2% reduction
  Output: Pre-cleaned signal

Spectral GEDAI (Step 2)

  Input: Pre-cleaned signal (from broadband)
  Method: Wavelet + GEDAI per band
  Processing: Each frequency band separately
  Threshold: Separate threshold per band
  Noise multiplier: 3.0 (more aggressive, but safe on cleaned data)
  Removes: High-frequency noise, frequency-specific artifacts
  Result: +9.7% additional (27% total)
  Output: Final cleaned signal


Why this order?

Why broadband first?

1. Removes large artifacts that could interfere with spectral decomposition
2. Pre-cleans the data, making spectral more effective
3. Conservative approach preserves signals
4. Sets up the data for better spectral processing

Why spectral second?

1. Targets specific frequencies that broadband missed
2. Much better at high-frequency noise (38.9% vs 2.7%)
3. More aggressive (noise_multiplier=3.0) but safe because data is pre-cleaned
4. Finishes the job that broadband started


Results summary

Overall noise reduction:

| Stage | Noise Level | Reduction |
|-------|-------------|-----------|
| Original | 32.88 µV | - |
| After Broadband | 26.56 µV | 19.2% |
| After Spectral | 23.99 µV | 27.0% (total) |

Additional from Spectral: +9.7%

High-frequency noise (30-80 Hz):

| Stage | Power | Reduction |
|-------|-------|-----------|
| Original | 7.68 × 10⁻¹¹ | - |
| After Broadband | 7.47 × 10⁻¹¹ | 2.7% |
| After Spectral | 4.69 × 10⁻¹¹ | 38.9% |

Spectral is 14x better at removing high-frequency noise.


Key differences

| Aspect | Broadband | Spectral |
|--------|-----------|----------|
| When applied | First (Step 1) | Second (Step 2) |
| Input | Original signal | Pre-cleaned signal |
| Frequencies | All together | Separated into bands |
| Thresholds | One | Multiple (one per band) |
| Best for | Large artifacts | High-frequency noise |
| Noise multiplier | 6.0 (conservative) | 3.0 (aggressive, but safe) |
| Reduction | 19.2% | +9.7% additional |


Summary

Yes, Spectral is applied after Broadband.

The pipeline:
1. Broadband GEDAI → Removes large artifacts (19.2% reduction)
2. Spectral GEDAI → Removes frequency-specific noise (+9.7% additional)
3. Total: 27.0% noise reduction

Why two steps?
  Broadband removes big stuff first
  Spectral targets what broadband missed (especially high-frequency)
  Together = Best results

Results:
  Overall: 27% noise reduction
  High-frequency: 38.9% reduction (spectral is much better)
  Signal is significantly cleaner


Conclusion

The two-step approach works.

  Broadband first: Removes general noise and large artifacts
  Spectral second: Removes frequency-specific noise (especially high-frequency)
  Sequential application: Broadband → Spectral
  Much better results than either method alone

This is why spectral GEDAI was needed — it addresses the high-frequency noise that broadband couldn't handle.
