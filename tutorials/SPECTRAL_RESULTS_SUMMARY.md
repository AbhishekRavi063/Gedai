Spectral GEDAI Results Summary

Quick answer: Did it improve? Yes.

Spectral GEDAI significantly improved the results.


The numbers

Overall noise reduction:
  Broadband GEDAI: 19.2% reduction
  Spectral GEDAI: 27.0% reduction
  Improvement: +9.7% additional noise reduction

High-frequency noise (30-80 Hz) — the main problem:
  Broadband GEDAI: 2.7% reduction (not much help)
  Spectral GEDAI: 38.9% reduction (huge improvement)
  Improvement: +36.2% better at removing high-frequency noise


Detailed results

Noise levels (standard deviation):

| Method | Mean (µV) | Std (µV) | Reduction |
|--------|-----------|----------|-----------|
| Original | 32.88 | ± 11.41 | - |
| Broadband | 26.56 | ± 6.25 | 19.2% |
| Spectral | 23.99 | ± 5.37 | 27.0% |

High-frequency power (30-80 Hz):

| Method | Power (µV²/Hz) | Reduction |
|--------|----------------|-----------|
| Original | 7.68 × 10⁻¹¹ | - |
| Broadband | 7.47 × 10⁻¹¹ | 2.7% |
| Spectral | 4.69 × 10⁻¹¹ | 38.9% |


What improved?

1. Total noise: 27% reduction (vs 19% before)
2. High-frequency noise: 38.9% reduction (vs 2.7% before)
3. Signal smoothness: Much smoother appearance
4. Signal quality: Better for downstream analysis


Key takeaway

Spectral GEDAI solved the high-frequency noise problem.

  Broadband: Only 2.7% high-frequency reduction
  Spectral: 38.9% high-frequency reduction
  14x better at removing high-frequency noise


Generated files

All results saved in /gedai/tutorials/:

1. gedai_spectral_comparison.png
   Time domain: Original vs Broadband vs Spectral
   Shows spectral is smoothest

2. gedai_spectral_fit.png
   Fit plots for each frequency band
   Shows optimal thresholds per band

3. gedai_frequency_comparison.png
   Frequency domain (power spectral density)
   Shows spectral removes high-frequency power


Conclusion

Spectral GEDAI is a significant improvement.

  27% total noise reduction (vs 19% broadband)
  38.9% high-frequency noise reduction (vs 2.7% broadband)
  Much cleaner signal, especially in high frequencies
  Successfully addressed the high-frequency noise issue

Spectral GEDAI was needed for the high-frequency noise.
