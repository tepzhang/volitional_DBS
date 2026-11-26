import numpy as np
from scipy.ndimage import gaussian_filter1d

def uint_to_int(x, n):
    """
    x is the input integer of uint type
    n is the number of bits, e.g. n=32 for uint32 
    """
    if x >= 2**(n-1):
        return x - 2**n
    else:
        return x


def fixed_to_float(x,e):
    """
    x is the input fixed number which is of integer datatype
    e is the number of fractional bits for example in Q1.15 e = 15
    """
    return x / 2**e


def uint_to_float(x, n, e):
    return fixed_to_float(uint_to_int(x, n), e)


def correct_spikes(data, sfreq, smooth=True):
    pSTN = data[0]
    key2 = data[1]
    key3 = data[2]
    time = data[3]
    Fs = sfreq

    # Absolute value and square
    pSTN_abs = np.abs(pSTN)
    pSTN_abs = pSTN_abs**2

    # Gaussian smoothing (Fs ~ window length in MATLAB)
    pSTN_abs = gaussian_filter1d(pSTN_abs, sigma=Fs/10)
    pSTN_HT_median = np.median(pSTN_abs)

    # Clean spikes
    pSTN_spike_cleaned = pSTN.copy()
    spike_locs = pSTN_abs > 5 * pSTN_HT_median
    pSTN_spike_cleaned = pSTN_spike_cleaned[~spike_locs]
    key2_spike_cleaned = key2[~spike_locs]
    key3_spike_cleaned = key3[~spike_locs]
    time_spike_cleaned = time[~spike_locs]
    data_spike_cleaned = [pSTN_spike_cleaned, key2_spike_cleaned, key3_spike_cleaned]
    
    if smooth:
        data_corrected = []
        # Smooth the cleaned data
        for stream in data_spike_cleaned:
            stream_smoothed = gaussian_filter1d(stream, sigma=Fs/5)
            stream_corrected = stream - stream_smoothed
            data_corrected.append(stream_corrected)
    else:
        data_corrected = data_spike_cleaned
    data_corrected = np.array(data_corrected)
    data_corrected = np.row_stack((data_corrected, time_spike_cleaned))
    return data_corrected

def cohens_d(x, y):
    nx = len(x)
    ny = len(y)
    dof = nx + ny - 2
    pooled_std = np.sqrt(((nx - 1) * np.var(x, ddof=1) + (ny - 1) * np.var(y, ddof=1)) / dof)
    return (np.mean(x) - np.mean(y)) / pooled_std


# ---------------------------------------------------------------------------
# Block-level statistics (trial outcomes averaged within block and condition)
# ---------------------------------------------------------------------------
TRIALS_PER_BLOCK = 20  # 20 trials/block (alternating regulate/rest -> ~10 trials per condition)


def block_means(df, value, keys=("subj", "session", "dbs"), trials_per_block=TRIALS_PER_BLOCK):
    """Average a trial-level outcome to block level.

    df: pandas or polars dataframe with one row per trial (columns: keys, condition, trial, value).
    Returns a pandas dataframe with one row per keys x block x condition.
    """
    if hasattr(df, "to_pandas"):
        df = df.to_pandas()
    df = df.dropna(subset=[value, "trial"]).copy()
    df["block"] = (df["trial"].astype(int) - 1) // trials_per_block + 1
    return df.groupby([*keys, "block", "condition"], as_index=False)[value].mean()


def _paired_wide(df_block, value, unit_keys=("session", "block")):
    wide = df_block.pivot_table(index=list(unit_keys), columns="condition", values=value)
    if not {"regulate", "rest"} <= set(wide.columns):
        return wide.iloc[0:0].assign(regulate=[], rest=[])
    return wide.dropna(subset=["regulate", "rest"])


def paired_block_ttest(df_block, value, unit_keys=("session", "block")):
    """Paired t-test regulate vs rest across blocks. Returns dict or None if < 2 pairs."""
    from scipy.stats import ttest_rel

    wide = _paired_wide(df_block, value, unit_keys)
    n = len(wide)
    if n < 2:
        return None
    t, p = ttest_rel(wide["regulate"], wide["rest"])
    diff = (wide["regulate"] - wide["rest"]).to_numpy()
    dz = diff.mean() / diff.std(ddof=1) if diff.std(ddof=1) > 0 else float("nan")
    return dict(t=t, p=p, dz=dz, n=n, df=n - 1)


def print_block_paired(df_block, value, subjects=("patient1", "patient2"),
                       policies=("constant", "increase", "decrease"), unit_keys=("session", "block")):
    """Print paired t-test (regulate vs rest) on block means per subject (x DBS policy)."""
    print(f"Block-level paired t-test, regulate vs rest ({value}):")
    for subj in subjects:
        print(f"{subj}:")
        sub = df_block[df_block["subj"] == subj]
        groups = [(None, sub)] if policies is None else [(d, sub[sub["dbs"] == d]) for d in policies]
        for label, g in groups:
            if label is not None:
                print(f"  DBS: {label}")
            r = paired_block_ttest(g, value, unit_keys)
            pad = "  " if label is None else "    "
            if r is None:
                print(f"{pad}Not enough paired blocks for t-test")
            else:
                print(f"{pad}t({r['df']}) = {r['t']:.3f}, p = {r['p']:.3g}, Cohen's dz = {r['dz']:.3f}, n_blocks = {r['n']}")
    print()
