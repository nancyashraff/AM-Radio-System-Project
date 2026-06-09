import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.fft import fft, fftfreq
import os
from scipy.signal import butter, filtfilt

fs,m_t=wavfile.read("Orchestra.wav")
m_t=np.mean(m_t,axis=1) if len(m_t.shape)>1 else m_t
m_norm = m_t[:5 * fs].astype(np.float64) / np.max(np.abs(m_t)) #normalization
t = np.arange(len(m_norm)) / fs

def message_BW(signal, fs, threshold=0.05):

    N =len(signal)
    yf= fft(signal)

    yf_shifted=np.fft.fftshift(yf)
    xf =fftfreq(N, 1/fs)
    xf_shifted=np.fft.fftshift(xf)

    magnitude=np.abs(yf_shifted) / N
    magnitude=magnitude/ np.max(magnitude)
    positive_mask=xf_shifted>0

    xf_positive=xf_shifted[positive_mask]
    magnitude_positive = magnitude[positive_mask]

    significant=magnitude_positive>threshold
    significant_freqs=xf_positive[significant]
    Bm =np.max(significant_freqs)

    return Bm

Bm=message_BW(m_norm, fs)

BW_AM =2*Bm
print(f"Message Bandwidth of threshold 0.05 = {Bm:.2f} Hz")
print(f"Theoretical AM Bandwidth= 2 Message BW= {BW_AM:.2f} Hz")

fc=15000
carrier=np.cos(2*np.pi*fc*t) 
mod = {"DSB-SC":m_norm*carrier}
for u in [0.5,0.8,1.0]:
    mod[f"DSB-LC (μ={u})"]= ((1/u) +m_norm)*carrier


def measure_BW(sig, fs, fc):

    N=len(sig)
    xf=fftfreq(N,1/fs)
    yf=fft(sig)
    power=np.abs(yf)**2
    pos_mask=xf>0
    xf_p=xf[pos_mask]
    power_p=power[pos_mask]
    total_power=np.sum(power_p)
    cumulative_power=np.cumsum(power_p)/total_power
    lower_idx=np.searchsorted(cumulative_power,0.005)
    upper_idx=np.searchsorted(cumulative_power,0.995)
    f_low= xf_p[lower_idx]
    f_high =xf_p[upper_idx]
    bw =f_high-f_low
    return xf,np.abs(yf)/N,bw,f_low,f_high


def suppress_highest_peak(values):

    clipped = values.copy()
    max_idx = np.argmax(clipped)
    second_highest = np.partition(clipped,-2)[-2]
    clipped[max_idx] = second_highest
    return clipped

show_pts =int(0.005 * fs)
fig_msg,(ax_msg1, ax_msg2) = plt.subplots(2, 1, figsize=(12, 8))

ax_msg1.plot(t[:show_pts],m_norm[:show_pts])
ax_msg1.set_title("Modulating Message Signal")
ax_msg1.set_xlabel("Time (s)")
ax_msg1.set_ylabel("Amplitude")
ax_msg1.grid(True)

N_msg=len(m_norm)
xf_msg=fftfreq(N_msg, 1/fs)
yf_msg=np.abs(fft(m_norm)) / N_msg
xf_msg_shift=np.fft.fftshift(xf_msg)
yf_msg_shift=np.fft.fftshift(yf_msg)
msg_mask=(xf_msg_shift > -10000) & (xf_msg_shift < 10000)

ax_msg2.plot(xf_msg_shift[msg_mask],yf_msg_shift[msg_mask])

ax_msg2.set_xlabel("Frequency (Hz)")
ax_msg2.set_ylabel("Magnitude")
ax_msg2.grid(True)
ax_msg2.legend()


fig_time, axes_t = plt.subplots(4, 1, figsize=(12, 10), sharex=True)
fig_freq, axes_f = plt.subplots(2, 2, figsize=(14, 10))
axes_f = axes_f.flatten()
plt.subplots_adjust(hspace=0.4)

results = []

for i, (name, sig) in enumerate(mod.items()):
    xf, yf, bw, f_low, f_high = measure_BW(sig, fs, fc)
    results.append([name, bw, f_low, f_high])
    
    axes_t[i].plot(t[:show_pts], sig[:show_pts])
    axes_t[i].set_title(f"Time Domain: {name}")
    axes_t[i].grid(True)
    
    f_mask = (xf > fc - 10000) & (xf < fc + 10000)
    yf_plot = yf[f_mask]


    if "DSB-LC" in name:

        carrier_peak =np.max(yf_plot)
        yf_plot=suppress_highest_peak(yf_plot)
        axes_f[i].annotate(f"Carrier peak = {carrier_peak:.4f}",xy=(fc, np.max(yf_plot)),xytext=(fc + 1500, np.max(yf_plot) * 0.8),)

    axes_f[i].plot(xf[f_mask],yf_plot)
    axes_f[i].set_title(f"Spectrum: {name}")
    axes_f[i].axvline(f_low, color='r', linestyle='--', label='BW Edge')
    axes_f[i].grid(True)

print(f"\n{'Modulation Type':<20} | {'BW (Hz)':<10} | {'Lower Edge':<10} | {'Upper Edge':<10}")
print("-" * 60)
for r in results:
    print(f"{r[0]:<20} | {r[1]:<10.2f} | {r[2]:<10.2f} | {r[3]:<10.2f}")

plt.show()

def LP_filter(signal, cutoff, fs, order=5):

    nyquist = fs/2
    normal_cutoff=cutoff /nyquist
    b,a=butter(order,normal_cutoff, btype='low')
    return filtfilt(b, a,signal)


def DC_block(signal):
    return signal - np.mean(signal)

def coherent_detector(received_signal, carrier, cutoff, fs):

    mixed = 2 * received_signal * carrier
    recovered_before_DC = LP_filter(mixed,cutoff,fs)
    recovered_after_DC = DC_block(recovered_before_DC)
    return recovered_before_DC,recovered_after_DC


cutoff_freq = Bm + 1000
demodulated = {}
before_dc_signals = {}
after_dc_signals = {}

for name, sig in mod.items():

    before_dc, after_dc = coherent_detector(sig,carrier,cutoff_freq,fs)

    before_dc_signals[name] = before_dc
    after_dc_signals[name] = after_dc
    demodulated[name] = after_dc

fig_dc, axes_dc = plt.subplots(3, 2, figsize=(16,10))
plt.subplots_adjust(hspace=0.6, wspace=0.3)
start_idx = int(0.002 * fs)
lc_index = 0

for name in mod.keys():

    if "DSB-LC" in name:
        axes_dc[lc_index, 0].plot(t[start_idx:show_pts],m_norm[start_idx:show_pts],label='Original Message',alpha=0.7)

        axes_dc[lc_index, 0].plot(t[start_idx:show_pts],before_dc_signals[name][start_idx:show_pts],label='Recovered Before DC Block')

        axes_dc[lc_index, 0].set_title(f"{name}: Before DC Block")

        axes_dc[lc_index, 0].set_xlabel("Time (s)")
        axes_dc[lc_index, 0].set_ylabel("Amplitude")
        axes_dc[lc_index, 0].grid(True)
        axes_dc[lc_index, 0].legend()

        axes_dc[lc_index, 1].plot(t[start_idx:show_pts],m_norm[start_idx:show_pts],label='Original Message',alpha=0.7)

        axes_dc[lc_index, 1].plot(t[start_idx:show_pts],after_dc_signals[name][start_idx:show_pts],label='Recovered After DC Block')

        axes_dc[lc_index, 1].set_title(f"{name}: After DC Block")
        axes_dc[lc_index, 1].set_xlabel("Time (s)")
        axes_dc[lc_index, 1].set_ylabel("Amplitude")
        axes_dc[lc_index, 1].grid(True)
        axes_dc[lc_index, 1].legend()
        lc_index += 1

plt.show()

fig, ax = plt.subplots(figsize=(14,5))

ax.plot(t[start_idx:show_pts],m_norm[start_idx:show_pts],label='Original Message',alpha=0.7)
ax.plot(t[start_idx:show_pts],demodulated["DSB-SC"][start_idx:show_pts],label='Recovered Signal')
ax.set_title("Coherent Detection: DSB-SC")
ax.set_xlabel("Time(s)")
ax.set_ylabel("Amplitude")
ax.grid(True)
ax.legend()
plt.show()