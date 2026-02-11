Why the PSD Can Show Blue Above Red in the Alpha Band (8–10 Hz)

This note explains why the after-GEDAI (blue) curve can sit above the before (red) curve in the alpha band when plotting mean PSD across channels.


Simple version (with example)

What you see

  Red line = power at each frequency before GEDAI (averaged over all channels).
  Blue line = power at each frequency after GEDAI (averaged over all channels).
  In most frequencies: blue is below red (noise went down).
  Around 8–10 Hz (alpha): blue can be above red (looks like power went up).

Why doesn't "after" always go down?

Because we're not just "turning down the volume" of the whole signal. We're changing which mix of channels we look at. So the average over channels can behave differently in different frequency bands.

Simple example: 3 microphones and one singer

Imagine:

1. 3 microphones (like 3 EEG channels) recording the same singer (alpha) + background noise.

2. Before "cleaning":
   Mic 1: singer loud, noise loud.
   Mic 2: singer softer (different distance), noise loud.
   Mic 3: singer out of phase (waveform upside-down), noise loud.
   When you average the power of the 3 mics, the singer's power is diluted: one mic has him weak, one has him inverted, so the average power of the singer is not as high as it could be.

3. After GEDAI ("cleaning"):
   We keep the part that "looks like the singer" (one coherent source) and remove the rest (noise + wrong phase).
   So now all 3 mics mostly show the same singer, in phase. The average power of the singer across the 3 mics can go up — not because we made the singer louder, but because we stopped averaging in the weak and inverted copies.

So:

  Before: average power (e.g. in alpha) = mix of "good" + "weak" + "cancelling" copies → lower mean.
  After: average power = mostly the "good" aligned source → higher mean in that band.

That's why blue can sit above red in the alpha band: we're not adding gain; we're cleaning the mix so the brain rhythm we kept shows up more clearly when you average across channels.

One sentence

Before: alpha is mixed with noise and different phases across channels, so mean power in alpha is diluted. After: we keep only the "brain-like" part (alpha), so mean power in alpha can go up even though total noise went down.


The observation (same as your plot)

In the before/after PSD plot (Welch, mean across channels), the blue curve is higher than the red in a narrow band around 8–10 Hz (alpha). Elsewhere, red is higher (noise reduced).


Why this happens: spatial unmixing, not just "less noise"

GEDAI is a spatial operation, not a temporal bandpass. So the mean PSD after GEDAI is not simply "the same signal with less noise"; it is a different spatial projection of the same data.

1. Constructive summation (phase alignment)

  In the raw data, alpha may be spread over many channels with different phases.
  When you average PSD across channels, you average contributions that can partially cancel or be diluted by uncorrelated noise.
  GEDAI keeps the components that match the leadfield (brain-like). That effectively aligns the alpha topography. The cleaned data can then have a stronger coherent alpha across the array, so the mean PSD in that band can increase even though total variance often decreases.

2. Spatial gain of the decomposition

  GEDAI uses a generalized eigenvalue problem: it finds directions that maximize signal (relative to the leadfield) and treats the rest as noise.
  If the leadfield captures a strong alpha-like pattern, the signal subspace has high gain for that topography. The cleaned data is the projection onto that subspace (noise components are zeroed in decompose.py: epoch_data - artefact_data).
  So in the alpha band, you are viewing one coherent source that matches the template; elsewhere you removed noise. The relative power in alpha can go up, and the mean PSD across channels in that band can go up.

3. Removal of destructive interference

  Some noise can be spatially anti-correlated with the alpha source. In the raw data, that can suppress the measured alpha power.
  Removing that noise unmasks the alpha; the measured power in 8–10 Hz can increase in the cleaned data.

4. Mean across channels is sensitive to the spatial filter

  The plot uses mean PSD over channels. After GEDAI, the spatial pattern is different: some channels can have higher alpha amplitude (better-aligned to the source), others lower.
  A few channels with strong reconstructed alpha can pull the mean PSD up in that band, even if total variance overall went down.


How GEDAI actually reconstructs (code)

In gedai/gedai/gedai/decompose.py:

  Cleaned data = epoch_data - artefact_data.
  Artifact = projection onto components with eigenvalue below the threshold (noise subspace).
  So cleaned = projection onto the signal subspace (components above threshold).

So GEDAI does not add gain; it removes the noise subspace. The "boost" in alpha in the plot is not from explicit amplification, but from keeping the alpha-dominated components and removing others, which changes the spatial projection and can increase mean power in the alpha band when averaged across channels.


Role of Welch and mean averaging

| Aspect | Role in your plot |
|--------|-------------------|
| Welch | Standard, smooth PSD estimate. A stable "blue > red" in alpha is a systematic result of the spatial filter, not random estimation noise. |
| Mean across channels | Very sensitive to the new spatial pattern. Reconstructed alpha on a subset of channels can raise the mean PSD in 8–10 Hz. |
| Scaling | GEDAI here is subtractive (no explicit W^{-T} W^T). Any "increase" in alpha power is from which components are kept, not from a gain factor. |


Summary

  Blue above red in the alpha band is a reasonable and expected outcome of spatial unmixing:
    GEDAI treats 8–10 Hz activity that matches the leadfield as signal and keeps it.
    It removes other components (noise), so the projection of the data onto the sensor array changes.
    The mean PSD across channels in the alpha band can increase because of phase alignment, unmasking of alpha, and the sensitivity of the mean to the new spatial pattern.

  So the plot is consistent with GEDAI preserving and effectively "recovering" alpha, not with GEDAI adding artifact or gain in that band.


Reference: Interpretation above aligns with a spatial-unmixing view and with the actual GEDAI implementation (signal subspace kept, noise subspace removed).
