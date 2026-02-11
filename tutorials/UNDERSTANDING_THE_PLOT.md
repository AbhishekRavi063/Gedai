Understanding the GEDAI Fit Plot

Overview

The figure shows two plots that help GEDAI find the best way to clean your EEG data. Think of it as GEDAI's "decision-making process."


Left plot: Eigenvalue histogram

What is this showing?

This plot shows how much "power" or "importance" each component has in your EEG data.

Simple explanation:
  Eigenvalues = A number that tells you how important each component is
  Small eigenvalues (near 0) = Mostly noise/unimportant stuff
  Large eigenvalues = Important brain signals

What you see:
  Grey bars: Show how many components have each eigenvalue value
  Tall bar near 0: Most components are noise (This is normal — EEG has lots of noise)
  Red dashed line: The threshold GEDAI chose to separate signal from noise
    Components below this line = Noise (will be removed)
    Components above this line = Signal (will be kept)

Key insight:

The fact that most eigenvalues are near zero means your EEG data has a lot of noise, which is exactly what GEDAI is designed to clean.


Right plot: Performance metrics

This plot shows how well GEDAI performs at different threshold settings.

The three lines:

1. Signal similarity (blue line)
   What it means: How well the cleaned signal matches what brain signals should look like
   Higher = Better: You want this high
   What you see:
     Starts around 65-70
     Peaks around threshold 4-5
     Then decreases
   Interpretation: At the optimal threshold, GEDAI keeps ~70% of the good brain signals

2. Noise similarity (red line)
   What it means: How much the removed "noise" actually looks like noise
   Lower = Better: You want this low (close to 0)
   What you see:
     Starts near 0 (good)
     Gradually increases as threshold increases
   Interpretation: At low thresholds, GEDAI removes mostly noise. As threshold increases, it might start removing some brain signals too.

3. SENSAI score (black line)
   What it means: Overall quality score combining signal and noise similarity
   Higher = Better: This is the "total score"
   What you see:
     Peaks around threshold 3.5
     Then drops sharply
   Interpretation: This is GEDAI's "sweet spot" — best overall performance

The green dashed line (optimal threshold)

  Location: Around threshold 3.4
  What it means: This is the best threshold GEDAI found
  Why here?:
    Signal similarity is high (~70)
    Noise similarity is low (~0)
    SENSAI score is maximum (~70)


What does this mean for your results?

The result:

GEDAI found an optimal threshold of ~3.4 that:
1. Keeps ~70% of your brain signals (good)
2. Removes noise effectively (noise similarity ~0)
3. Maximizes overall quality (SENSAI score ~70)

How this led to 19.2% noise reduction:

1. GEDAI analyzed your data → Found eigenvalues
2. Tested different thresholds → Found optimal at 3.4
3. Applied the threshold → Removed noise components
4. Result: 19.2% reduction in noise


Step-by-step: What GEDAI did

Step 1: Decomposition
  Broke your EEG into components
  Calculated eigenvalues for each component
  Left plot shows the distribution

Step 2: Testing thresholds
  Tried different thresholds (2.5 to 7.5)
  Measured performance at each threshold
  Right plot shows the results

Step 3: Finding optimal threshold
  Found threshold ~3.4 where:
    Signal similarity is high
    Noise similarity is low
    Overall score is maximum
  Green line marks this choice

Step 4: Applying denoising
  Used threshold 3.4 to separate signal from noise
  Removed noise components
  Kept signal components
  Result: Cleaner EEG with 19.2% less noise


Key takeaways

1. Most of your EEG is noise (left plot — tall bar near 0)
   This is normal. GEDAI handles this well.

2. There's a "sweet spot" (right plot — peak around 3.4)
   Too low threshold = keeps too much noise
   Too high threshold = removes brain signals
   Optimal = balances both

3. GEDAI is conservative (signal similarity ~70%)
   It prefers to keep signals rather than risk removing brain activity
   This is good. Better to have some noise than lose brain signals

4. The result is automatic
   You didn't need to choose the threshold
   GEDAI found it automatically using SENSAI algorithm


Real-world analogy

Think of cleaning a noisy audio recording:

  Left plot: Shows how much "noise" vs "voice" is in the recording
  Right plot: Tests different "volume levels" to find the best setting
  Green line: The perfect volume setting that removes noise but keeps voice
  Result: Cleaner audio (or in your case, cleaner EEG)


Your specific results

  Optimal threshold: ~3.4 (green line)
  Signal preservation: ~70% (blue line at threshold 3.4)
  Noise removal: Excellent (red line near 0 at threshold 3.4)
  Overall quality: Maximum (black line peaks at threshold 3.4)
  Final result: 19.2% noise reduction


Conclusion

The figure shows that GEDAI:
1. Analyzed your EEG data intelligently
2. Found the optimal denoising threshold automatically
3. Balanced signal preservation with noise removal
4. Achieved good results (19.2% noise reduction)

The green line is the "answer" — it's the threshold GEDAI will use to clean your data.
