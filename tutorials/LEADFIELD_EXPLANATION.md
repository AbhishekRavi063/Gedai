Understanding GEDAI's Leadfield Matrix System

Overview

GEDAI uses a FreeSurfer leadfield matrix as a physics-based template to determine what "good" brain signals should look like. This is much better than using an identity matrix.


Leadfield files location

The leadfield matrices are stored in:

```
/gedai/gedai/data/
├── fsavLEADFIELD_4_GEDAI.mat                    # FreeSurfer leadfield
└── OPENMEEG_BEM_leadfield_4_GEDAI_343_electrodes.mat  # OpenMEEG BEM (343 electrodes, 10-5 system)
```

What's inside:
  343 electrode locations from the standard 10-5 system
  Channel labels (e.g., Fp1, Fp2, F3, F4, C3, C4, etc.)
  Gram matrix (covariance-like matrix) computed from the leadfield
  Average reference version (gram_matrix_avref)


How it works: step-by-step

Step 1: Load leadfield matrix

```python
# GEDAI loads the .mat file
leadfield_data = f["leadfield4GEDAI"]
leadfield_gain_matrix = leadfield_data["gram_matrix_avref"]  # 343 x 343 matrix
leadfield_ch_names = [...]  # List of 343 channel names
```

Step 2: Match your channels to leadfield

GEDAI matches your EEG channel names to the leadfield template.

Two-pass matching strategy:

1. Exact match (case-insensitive):
   Your channel: "Fp1" → Matches leadfield: "fp1"
   Your channel: "C3" → Matches leadfield: "c3"

2. Substring match (if exact fails):
   Your channel: "Fp1-AVE" → Matches leadfield: "fp1"
   Your channel: "EEG_F3" → Matches leadfield: "f3"

Step 3: Extract matching rows/columns

```python
# Get indices of matched channels
ch_indices = [0, 1, 5, 12, ...]  # Indices in leadfield matrix

# Extract the submatrix for your channels
refCOV = leadfield_gain_matrix[np.ix_(ch_indices, ch_indices)]
# Result: Your_channels x Your_channels covariance matrix
```

Step 4: Use as reference covariance

Instead of an identity matrix, GEDAI uses this theoretical covariance matrix that represents:
  How brain signals should relate to each other
  Based on physics (head geometry, electrode positions)
  Standard 10-5 system template


Why this is better than identity matrix

Identity matrix (not good):
  All channels independent
  No spatial relationships
  Doesn't reflect how brain signals actually propagate

Leadfield covariance matrix (much better):
  Physics-based: Reflects how signals propagate through head
  Spatial relationships: Accounts for electrode positions
  Realistic model: Based on actual head geometry
  Template-based: Works with standard 10-20/10-5 systems


What happens in your test

When you ran the test, GEDAI:

1. Loaded fsavLEADFIELD_4_GEDAI.mat
2. Matched your 64 channels to the leadfield template
   Found matches for most/all channels (standard 10-20 system)
3. Extracted a 64×64 covariance matrix from the 343×343 leadfield
4. Used this as the reference for what brain signals should look like
5. Compared your data to this reference to separate signal from noise


Code flow

```python
# In gedai.py, when you call fit_raw():
mat = "fsavLEADFIELD_4_GEDAI.mat"
reference_cov, ch_names = _compute_refcov(epochs, mat)

# _compute_refcov does:
# 1. Load leadfield matrix (343 x 343)
# 2. Match your channels to leadfield channels
# 3. Extract matching rows/columns
# 4. Return your_channels x your_channels covariance matrix

# Then GEDAI uses this in generalized eigenvalue decomposition:
eigenvalues, eigenvectors = eigh(data_covariance, reference_cov)
```


Visualization: overlay plot

The /viz/compare.py module provides plot_mne_style_overlay_interactive():

Features:
  Overlay mode: Shows original (red) and denoised (blue) signals
  Difference mode: Shows what was removed (noise/artifacts)
  Interactive: Scroll through time, zoom, switch modes
  MNE-style: Familiar to EEG researchers

Usage:

```python
from gedai.viz import plot_mne_style_overlay_interactive

# After denoising
plot_mne_style_overlay_interactive(raw_original, raw_denoised)
```

What you see:
  Red lines: Original noisy EEG
  Blue lines: GEDAI-denoised EEG
  Purple lines (difference mode): What was removed
  Multiple channels: All channels stacked vertically


Key insights

1. Template-based approach:
   Uses standard 10-5 system (343 electrodes)
   Works with any dataset using standard channel names
   No need for subject-specific head models

2. Automatic matching:
   Handles variations in naming (Fp1 vs FP1 vs fp1)
   Substring matching for complex names
   Warns if channels don't match

3. Physics-based reference:
   Not arbitrary — based on actual physics
   Reflects how signals propagate
   Better than identity matrix

4. Flexible:
   Works with different numbers of channels
   Extracts only what you need
   Handles missing channels gracefully


Practical example

When you ran your test:

```python
gedai.fit_raw(raw, reference_cov="leadfield")
```

Behind the scenes:
1. Loaded fsavLEADFIELD_4_GEDAI.mat
2. Matched your 64 channels (Fp1, Fp2, F3, F4, ...)
3. Extracted 64×64 covariance matrix
4. Used it to find optimal threshold (3.4)
5. Denoised your data (19.2% noise reduction)


Summary

The leadfield matrix:
  Located in /gedai/gedai/data/
  343 electrodes from 10-5 system
  Automatically matched to your channels
  Extracted as reference covariance
  Much better than identity matrix

Visualization:
  Code in /viz/compare.py
  plot_mne_style_overlay_interactive() function
  Shows before/after comparison
  Interactive exploration

This is the mechanism behind GEDAI — using physics-based templates to automatically clean your EEG.
