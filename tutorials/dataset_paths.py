"""
Dataset paths for GEDAI tutorials (do not remove – used to compare results).

- PhysioNet EEGBCI: current benchmark; keep for comparison.
- OpenNeuro ds006095: additional dataset; stored separately.
"""

import os

# -----------------------------------------------------------------------------
# PhysioNet EEG Motor Movement/Imagery (EEGMMIDB) – keep for comparison
# -----------------------------------------------------------------------------
PHYSIONET_EDF_FILE = os.environ.get(
    "GEDAI_PHYSIONET_EDF",
    "/Users/abhishekr/Documents/EEG/EEG oandf/eeg_mi_project/data/physionet_eegbci"
    "/MNE-eegbci-data/files/eegmmidb/1.0.0/S001/S001R04.edf",
)

# -----------------------------------------------------------------------------
# OpenNeuro ds006095 – stored in a separate directory (see download script)
# -----------------------------------------------------------------------------
# Default: data/ds006095-download/ next to the gedai package root (gedai/)
_gedai_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OPENNEURO_DS006095_DIR = os.environ.get(
    "GEDAI_DS006095_DIR",
    os.path.join(_gedai_root, "data", "ds006095-download"),
)

# Dataset identifiers for labelling results
DATASET_PHYSIONET = "physionet"
DATASET_OPENNEURO_DS006095 = "ds006095"


def get_physionet_edf():
    """Return path to PhysioNet EDF file. Raises if not set or missing."""
    path = PHYSIONET_EDF_FILE
    if not path or not os.path.isfile(path):
        raise FileNotFoundError(
            f"PhysioNet EDF not found: {path}. "
            "Set GEDAI_PHYSIONET_EDF or ensure the file exists."
        )
    return path


def get_ds006095_dir():
    """Return path to OpenNeuro ds006095 download directory."""
    return OPENNEURO_DS006095_DIR


def find_first_eeg_file(data_dir):
    """
    Find first EDF or EEG file under a BIDS-style OpenNeuro directory.
    Returns None if not found.
    """
    if not data_dir or not os.path.isdir(data_dir):
        return None
    for root, _dirs, files in os.walk(data_dir):
        for f in files:
            lower = f.lower()
            if lower.endswith(".edf") or lower.endswith(".bdf") or lower.endswith(".set"):
                return os.path.join(root, f)
    return None
