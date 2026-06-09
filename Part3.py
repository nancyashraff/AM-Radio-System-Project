import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

fs, signal = wavfile.read('Orchestra.wav')
if signal.ndim == 2:
    signal = signal[:, 0]

m_orig = signal.astype(float) / np.max(np.abs(signal))
start_idx = int(0.1 * fs)
end_idx = int(5.1 * fs)
m_orig = m_orig[start_idx:end_idx]

fs_sim = 400000 
duration = len(m_orig) / fs
t = np.linspace(0, duration, int(duration * fs_sim), endpoint=False)

m = np.interp(t, np.linspace(0, duration, len(m_orig)), m_orig)

fc = 25000
u = 0.8
s = (1 + u * m) * np.cos(2 * np.pi * fc * t)

def envelopeDetector(signal, cutoff, sample_rate):
    rect = np.abs(signal)
    b, a = butter(8, cutoff/(sample_rate/2), btype='low')
    f = filtfilt(b, a, rect)
    result = f - np.mean(f)
    result = result / np.max(np.abs(result))
    return result

freqs = [1000, 15000, 50000]
c = ['green', 'blue', 'orange']
sample = 4000 
t_ms = t[:sample] * 1000

for i in range(len(freqs)):
    if freqs[i] >= fs_sim / 2:
        print(f'skipping {freqs[i]} hz, exceeds simulation nyquist')
        continue
    
    demod = envelopeDetector(s, freqs[i], fs_sim)
    
    plt.figure()
    plt.plot(t_ms, m[:sample], color='black', label='original')
    plt.plot(t_ms, demod[:sample], color=c[i], label='demodulated')
    plt.title(f'Envelope Detector Cutoff = {freqs[i]} Hz')
    plt.xlabel('Time (ms)')
    plt.ylabel('Amplitude')
    plt.legend()
    plt.show()

#apply to DSB-SC
DSB_SC=m*np.cos(2*np.pi*fc*t)
demod=envelopeDetector(DSB_SC,15000,fs_sim)

plt.figure()
plt.plot(t_ms,m[:sample],color='black',linewidth=1.2,label='original')
plt.plot(t_ms,demod[:sample],color='purple',linewidth=1.2,label='envelope detector output')
plt.title('envelope detector applied to DSB-SC')
plt.xlabel('time')
plt.ylabel('amplitude')
plt.legend()
plt.show()