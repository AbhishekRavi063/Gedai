What the GEDAI Documentation Says: Leadfield and Template Mismatch

Answers taken from the official GEDAI repo (doc, tutorials, code). Use this when writing to Tomas Ros; you can still ask him for details or confirmation.


Creator's answer (Tomas Ros)

On how the leadfield was created and on head/anatomy differences:

For all analyses in the preprint we used the FreeSurfer average head model with BEM leadfield calculated with the OPENMEEG algorithm. GEDAI seems pretty robust to changes in head differences but individual modelling plus digitisation of electrode locations might give a slight edge.

Takeaways:
  Preprint pipeline: FreeSurfer average head model → BEM leadfield → OPENMEEG.
  Robustness: GEDAI is fairly robust to head/anatomy differences (template is usually sufficient).
  When to go further: Subject-specific head model + digitized electrode positions can give a small improvement when you need maximum accuracy.


1. How is the leadfield "brain" created?

Source (official docs/code)

  LEADFIELD_EXPLANATION.md, LEADFIELD_MATRIX_EXPLAINED.md, and gedai/gedai/gedai.py (path to .mat file).

What the docs say

Which file is used

  The code uses: fsavLEADFIELD_4_GEDAI.mat (FreeSurfer leadfield), under gedai/gedai/data/.
  The repo also mentions OPENMEEG_BEM_leadfield_4_GEDAI_343_electrodes.mat (OpenMEEG BEM, 343 electrodes, 10-5 system), but the current implementation loads only the FreeSurfer file.

What the leadfield is

  Forward model: A leadfield describes how brain sources map to electrodes (forward problem).
  Head model: 3D mesh of head (skull, brain, scalp).
  Source model: Where brain activity can be.
  Forward solution: How signals propagate to the 343 electrode positions.
  Gram matrix: GEDAI uses L × L^T (electrodes × electrodes), with average reference → gram_matrix_avref in the .mat file.

Electrode system

  343 electrodes from the standard 10-5 system (dense standard layout).
  Channel names and positions follow that standard; the 343×343 matrix is "all pairwise relationships" between these 343 locations.

What the docs do not say

  Whether the head model is from a specific atlas (e.g. MNI) or a single "average" subject.
  Exact pipeline (which FreeSurfer/OpenMEEG versions, which BEM solver, which mesh).
  Whether the same .mat is used for all users or if there are variants.

So: "How is this leadfield brain created?" → The docs say it's a FreeSurfer-based leadfield, 343 10-5 electrodes, used as a gram matrix with average reference. They do not give the full creation pipeline; that's a good question for Tomas.


2. Different humans, different brain structure – worst case (template mismatch)

Source (official docs)

  PROTECTING_BRAIN_SIGNALS.md ("Individual Differences" risk).
  LEADFIELD_MATRIX_EXPLAINED.md ("template", "one-size-fits-all").
  00_gedai.py (comment about non–10-20 data).

What the docs say

Template approach

  GEDAI uses a "one-size-fits-all" template: one precomputed 343×343 matrix; your channels are matched by name and a submatrix (e.g. 64×64) is extracted.
  No subject-specific head model in the default setup: "No need to compute leadfield for each subject", "Works with different electrode setups", "Standard template = reproducible results", "Based on FreeSurfer (well-validated)".

Individual differences (template mismatch)

  PROTECTING_BRAIN_SIGNALS.md explicitly states:
    Risk: "Leadfield template might not match everyone perfectly."
    Mitigation: "Template is based on standard 10-20/10-5 system", "Works for most people", "Conservative approach compensates."
  00_gedai.py says: if your data do not follow the standard 10-20 montage, you should project your data to a standard 10-20 montage before applying GEDAI.

What the docs do not say

  What happens in the worst case (e.g. large anatomy mismatch, or alpha-band noise very similar to alpha): no explicit statement that real alpha could be over-removed or that alpha-like noise could be under-removed.
  When a subject-specific leadfield (e.g. from MRI) would be recommended.
  Any quantitative criterion for "template doesn't match well enough".

So: "Brain doesn't match leadfield, worst case?" → The docs say the template may not match everyone perfectly and rely on 10-20/10-5 + conservative settings to compensate. They do not describe worst-case behavior or when to switch to a subject-specific leadfield; that's a good question for Tomas.


3. Summary for your email to Tomas

You can say something like:

  Leadfield creation: "From the repo I see the leadfield is FreeSurfer-based, 343 10-5 electrodes, gram matrix with average reference. Could you clarify how this template head/brain model is created (e.g. which atlas/subject, which forward solver), and whether a subject-specific leadfield is supported or planned?"

  Template mismatch: "The docs mention that the leadfield might not match everyone perfectly and that the conservative approach compensates. In the worst case—e.g. subject anatomy differs a lot from the template and there is alpha-band noise similar to alpha—could real alpha be over-removed or alpha-like noise under-removed? When would you recommend using a subject-specific leadfield?"

This way you're not asking for things the docs already state; you're asking for the details and worst-case behavior the docs don't cover.
