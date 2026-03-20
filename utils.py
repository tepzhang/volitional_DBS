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