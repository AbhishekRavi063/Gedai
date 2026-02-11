Datasets for GEDAI Tutorials

Two datasets are used so you can compare results; neither replaces the other.

| Dataset | Purpose | Path / config |
|--------|---------|----------------|
| PhysioNet EEGBCI (EEGMMIDB) | Current benchmark | dataset_paths.py → PHYSIONET_EDF_FILE or GEDAI_PHYSIONET_EDF |
| OpenNeuro ds006095 | Additional comparison | dataset_paths.py → OPENNEURO_DS006095_DIR or GEDAI_DS006095_DIR |

  Do not remove the PhysioNet path; it is needed to compare with ds006095.
  ds006095 is stored in a separate directory so the two datasets stay independent.


OpenNeuro ds006095 – Download

Data goes to gedai/data/ds006095-download/ by default (or set GEDAI_DS006095_DIR).

Option 1 – AWS S3 (recommended for large/unstable connections):

```bash
cd gedai/tutorials
./download_ds006095.sh
# or: ./download_ds006095.sh /path/to/custom/dir
```

Option 2 – Deno:

```bash
deno run -A jsr:@openneuro/cli login
deno run -A jsr:@openneuro/cli download --version 1.0.0 ds006095 ds006095-download/
# Then move ds006095-download/ to gedai/data/ or set GEDAI_DS006095_DIR
```

Option 3 – DataLad:

```bash
METHOD=datalad ./download_ds006095.sh
# Get annexed files: cd data/ds006095-download && datalad get [PATH]
```


Running and comparing

  PhysioNet:
    python test_spectral_gedai.py
    Produces gedai_spectral_comparison.png, gedai_spectral_fit.png, etc.

  ds006095:
    python test_spectral_gedai_ds006095.py
    Produces ds006095_gedai_spectral_comparison.png, ds006095_gedai_spectral_fit.png, etc.

Compare the gedai_spectral_*.png (PhysioNet) and ds006095_gedai_spectral_*.png (ds006095) outputs.
