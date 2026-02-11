What is a 343×343 Leadfield Matrix?

Simple explanation

A 343×343 leadfield matrix is a table of numbers that describes how brain signals appear at 343 different electrode locations on the scalp.


The numbers explained

343 = Number of electrodes

The 343 comes from the 10-5 electrode system, which is a standard way to place electrodes on the head:

  10-20 system: ~21 electrodes (older, less dense)
  10-10 system: ~81 electrodes (more detailed)
  10-5 system: 343 electrodes (very detailed, high resolution)

343×343 = Matrix dimensions

  Rows (343): Each row represents one electrode location
  Columns (343): Each column also represents one electrode location
  Each cell: Shows how signals from one location relate to another


What each number means

Think of the leadfield matrix as a "relationship map":

```
        Electrode 1  Electrode 2  Electrode 3  ...  Electrode 343
Electrode 1    [value]    [value]    [value]   ...    [value]
Electrode 2    [value]    [value]    [value]   ...    [value]
Electrode 3    [value]    [value]    [value]   ...    [value]
...
Electrode 343  [value]    [value]    [value]   ...    [value]
```

Each value tells you:
  How signals at one electrode relate to signals at another
  Based on physics (head geometry, tissue conductivity, electrode positions)
  Computed from a forward model (how signals propagate)


What is a leadfield?

Forward model concept

A leadfield describes the forward problem:
  Input: Brain activity at a source location
  Output: What you'd measure at each electrode

Mathematical definition

The leadfield matrix L relates:
  Sources (brain activity locations) → Sensors (electrodes)

```
Measured Signal = Leadfield × Brain Activity
```

In GEDAI's case

GEDAI uses a gram matrix (covariance-like):
  L × L^T = How electrodes relate to each other
  343×343 = All pairwise relationships between 343 electrodes


The 10-5 system (343 electrodes)

Electrode placement

The 10-5 system places electrodes at:
  10% intervals along key lines
  5% intervals for finer resolution
  343 total locations covering the entire scalp

Example locations:
  Frontal: Fp1, Fpz, Fp2, AF9, AF7, AF5, AF3, AF1, AFz, AF2...
  Central: C1, C2, C3, C4, C5, C6, Cz...
  Parietal: P1, P2, P3, P4, P5, P6, Pz...
  Occipital: O1, O2, Oz...

Why so many?

More electrodes = Better spatial resolution:
  Can detect smaller brain regions
  Better source localization
  More detailed brain activity maps


What the matrix contains

In GEDAI's leadfield file

The fsavLEADFIELD_4_GEDAI.mat file contains:

1. gram_matrix_avref: 343×343 covariance-like matrix
   Computed from leadfield: L × L^T
   Average reference applied
   Shows how electrodes relate to each other

2. electrodes: Channel names
   List of 343 electrode labels
   Standard 10-5 system names

3. Physical properties:
   Head geometry (from FreeSurfer)
   Tissue conductivities
   Electrode positions


How GEDAI uses it

Step 1: Load full matrix

```python
leadfield_matrix = load("343×343 matrix")
# All 343 electrodes and their relationships
```

Step 2: Match your channels

```python
# Your EEG might have 64 channels
your_channels = ["Fp1", "Fp2", "F3", "F4", ..., "O2"]  # 64 channels

# Match to leadfield's 343 channels
matched_indices = [0, 2, 5, 7, ..., 342]  # Which of 343 match your 64
```

Step 3: Extract submatrix

```python
# Extract only the rows/columns you need
your_refcov = leadfield_matrix[matched_indices, matched_indices]
# Result: 64×64 matrix (not 343×343)
```

Step 4: Use as reference

```python
# Compare your data to this theoretical covariance
# Components matching this = Brain signals
# Components not matching = Noise
```


Why 343×343?

Template approach

GEDAI uses a "one-size-fits-all" template:

1. Pre-computed: The 343×343 matrix is computed once (expensive)
2. Reusable: Works with any dataset using standard channel names
3. Flexible: Extracts only what you need (e.g., 64×64 for your data)
4. Physics-based: Based on realistic head models

Advantages:

  No need to compute leadfield for each subject
  Works with different electrode setups
  Standard template = reproducible results
  Based on FreeSurfer (well-validated)


Real-world analogy

Think of it like a city map:

  343×343 matrix = Complete map of all 343 intersections
  Your 64 channels = You only need 64 specific intersections
  Extract submatrix = Zoom into your 64 intersections
  Use as reference = Compare your GPS data to the map

The full map (343×343) exists, but you only use the parts relevant to your journey (your channels).


Matrix structure example

Simplified 3×3 example

Imagine only 3 electrodes: Fp1, Cz, O1

```
Leadfield Gram Matrix (3×3):
           Fp1      Cz      O1
Fp1    [ 1.00    0.45    0.20 ]
Cz     [ 0.45    1.00    0.35 ]
O1     [ 0.20    0.35    1.00 ]
```

What this means:
  Diagonal (1.00): Each electrode perfectly correlates with itself
  Fp1-Cz (0.45): Moderate relationship (closer together)
  Fp1-O1 (0.20): Weak relationship (far apart)
  Cz-O1 (0.35): Moderate relationship

In reality (343×343):

  343×343 = 117,649 values
  Each value represents a relationship between two electrodes
  Based on physics (distance, head geometry, conductivity)


What makes it "leadfield"?

Forward model computation

The leadfield is computed by solving:

1. Head model: 3D mesh of head (skull, brain, scalp)
2. Source model: Where brain activity could be
3. Forward solution: How signals propagate to electrodes

Result: Matrix showing how each source affects each electrode

Gram matrix

GEDAI uses L × L^T (gram matrix):
  L: Leadfield (sources × electrodes)
  L^T: Transpose
  L × L^T: Electrodes × electrodes covariance

This gives: How electrodes relate to each other (what GEDAI needs)


Summary

343×343 leadfield matrix:

1. 343: Number of electrodes in 10-5 system
2. ×343: All pairwise relationships
3. Leadfield: Physics-based forward model
4. Gram matrix: Covariance-like (L × L^T)
5. Template: Pre-computed, reusable for any dataset
6. Usage: GEDAI extracts what it needs (e.g., 64×64)

In simple terms:
  A big table (343×343) showing how all 343 standard electrode locations relate to each other
  Based on physics (head geometry, signal propagation)
  GEDAI uses it as a template to know what "good" brain signals should look like
  You only use the parts relevant to your specific electrode setup


Key takeaway

The 343×343 matrix is a comprehensive template that covers all possible standard electrode locations. GEDAI intelligently extracts only the parts it needs for your specific dataset, making it work with any standard EEG setup.
