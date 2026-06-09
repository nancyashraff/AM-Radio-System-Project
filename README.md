# AM Radio System Project - Amplitude Modulation Analysis and Simulation

This repository contains the Python implementation, simulations, and analysis for various **Amplitude Modulation (AM)** techniques as part of the **Analysis of Continuous-Time Signals (EEC G225)** course at Cairo University, Faculty of Engineering (Fall 2025)[cite: 369, 370, 372, 383].

## Authors
**Maryam Refaat Abdulhamid**

**Nancy Ashraf George**


## Project Overview
Amplitude Modulation (AM) is a basic telecommunications technique where the amplitude of a high-frequency carrier signal is varied according to a low-frequency message signal (such as audio)[cite: 382].This project explores the balance between transmission power efficiency and receiver hardware requirements by evaluating two core AM modalities:
1. **Double Sideband Suppressed Carrier (DSB-SC)**
2. **Double Sideband Large Carrier (DSB-LC)** 

The behavior of these systems is investigated using real high-fidelity orchestra recordings (`.wav`) as well as synthesized multi-tone signals through extensive time-domain and frequency-domain numerical analyses[cite: 383, 388, 389, 401, 584].

## Core Objectives
**Modulation Analysis:** Model DSB-LC and DSB-SC mathematically in Python and investigate the influence of the modulation index ($\mu$) on signal purity.
**Power Efficiency Evaluation:** Quantify the "power penalty" associated with transmitting a large carrier component and track efficiency against modulation depth.
**Bandwidth Verification:** Verify the theoretical bandwidth relationship ($BW = 2f_m$) using spectral power thresholds and the 99% power bandwidth method.
**Demodulation Design:** Implement and critique the performance of non-coherent **Envelope Detection** versus synchronous **Coherent Detection** methods under ideal and non-ideal scenarios.


## Technical Specifications & Simulation Settings

### 1. Real Audio Message (Orchestra Recording)
**Source Material:** 5-second mono block from `Orchestra.wav`.
**Preprocessing:** Pre-normalized to range between $[-1, 1]$ by dividing by its maximum absolute value to eliminate arbitrary scale variations and prevent unintended overmodulation.
**Carrier Frequency ($f_c$):** $15\text{ kHz}$.
**Message Bandwidth Estimation:** Analyzed via Fast Fourier Transform (FFT) using a 5% threshold ($0.05$ of max spectral peak) to locate the maximum significant frequency component ($f_m \approx 1784.80\text{ Hz}$).

### 2. Multi-Tone Message Signal (Modulation Depth Study)
**Equation:** $m(t) = \sin(2\pi \times 1000 \times t) + \sin(2\pi \times 2000 \times t)$, subsequently normalized.
**Carrier Signal:** A cosine wave with an amplitude $A_c = 1$, carrier frequency $f_c = 10,000\text{ Hz}$, and sampling frequency $f_s = 44,100\text{ Hz}$.
**Tested Modulation Indices ($\mu$):** $0.3, 0.5, 0.8, 1.0, 1.2$.


## Mathematical Formulations

### Modulation
**DSB-SC:** $$S(t) = m(t) \cos(2\pi f_c t)$$ 
**DSB-LC:** $$S(t) = \left(\frac{1}{\mu} + m(t)\right) \cos(2\pi f_c t) \quad \text{or} \quad [1 + \mu m(t)] \cos(2\pi f_c t)$$

### Power Efficiency ($\eta$) Calculation
Total power ($P_t$) is calculated as the mean squared values of $s(t)$. The carrier power ($P_c$) equals $0.5$ for $A_c = 1$. Sideband power is $P_{sb} = P_t - P_c$.
$$\eta = \left(\frac{P_{sb}}{P_t}\right) \times 100\%$$ 

---

## Experimental Key Findings

### 1. Bandwidth Analysis (99% Power Method)
The theoretical full bandwidth for an AM signal is $2 \times BW_{\text{message}} = 2 \times 1784.80\text{ Hz} = 3569.60\text{ Hz}$[cite: 430, 431, 432]. The experimental results using the 99% cumulative power bandwidth metric yielded:

| Modulation Type | Transmitted Bandwidth (99% Power) | Lower Edge Frequency | Upper Edge Frequency |
| :--- | :---: | :---: | :---: |
| **DSB-SC** | $3539.20\text{ Hz}$ | $13229.40\text{ Hz}$ | $16768.60\text{ Hz}$ |
| **DSB-LC ($\mu = 0.5$)** | $441.20\text{ Hz}$ | $14779.40\text{ Hz}$ | $15220.60\text{ Hz}$ |
| **DSB-LC ($\mu = 0.8$)** | $889.60\text{ Hz}$ | $14555.20\text{ Hz}$ | $15444.80\text{ Hz}$ |
| **DSB-LC ($\mu = 1.0$)** | $1178.40\text{ Hz}$ | $14410.80\text{ Hz}$ | $15589.20\text{ Hz}$ |

**Crucial Observation:** As the carrier component ($A_c$) increases in the DSB-LC model, the 99% power bandwidth drops drastically below the theoretical spectrum limit. This occurs because the massive unmodulated carrier peak at $f_c$ occupies most of the transmission power, pulling the 99% boundary inward.

### 2. Efficiency vs. Modulation Index ($\mu$)
Using the multi-tone message signal, power efficiency increases as the modulation index grows, but enters a destructive region beyond unity:

**$\mu = 0.3$:** $\eta = 2.82\%$ — Poor efficiency; most energy is wasted in the carrier component.
**$\mu = 0.5$:** $\eta = 7.47\%$ — Clean envelope, moderate modulation depth.
**$\mu = 0.8$:** $\eta = 17.12\%$ — Balanced compromise.
**$\mu = 1.0$:** $\eta = 24.40\%$ — **Optimal Modulation Index.** Maximum efficiency achievable without experiencing distortion; envelope just touches zero.
**$\mu = 1.2$:** $\eta = 31.73\%$ — **Overmodulation.** The term $(1 + \mu m(t))$ dips below zero, causing a complete **phase reversal** in the RF signal. Standard non-coherent envelope detectors flip this negative voltage to its absolute positive value, outputting highly distorted sound.

---

## Demodulation Insights

### Envelope Detector Design
Consists of absolute value rectification followed by an 8th-order lowpass Butterworth filter (`scipy.signal.filtfilt`) and a DC offset removal stage.
* **Cutoff Frequency Configuration:**
  *Too Low ($1\text{ kHz}$):* Truncates significant message frequencies, destroying audio fidelity.
  *Too High ($50\text{ kHz}$):* Fails to attenuate the carrier ripple, leaving high-frequency noise in the output.
  *Just Right ($15\text{ kHz}$):* Cleanly eliminates carrier artifacts while leaving the message intact.
  **Limitations:** Completely fails when applied to **DSB-SC** because the missing carrier results in a rectified envelope equivalent to $|m(t)|$, making it impossible to reconstruct the true original waveform without coherent architectures.

### Coherent Detection
Multiplies the incoming signal by a locally generated synchronized carrier ($2\cos(2\pi f_c t)$) and filters out high-frequency mix products.
**Performance:** Provides exceptional, high-fidelity accuracy for both DSB-SC and DSB-LC. [cite_start]For DSB-LC, a DC blocker must be explicitly introduced post-filter to discard the constant offset.
**Trade-off:** Relies heavily on perfect synchronization between the transmitter and the receiver local oscillators. Any slight phase or frequency divergence introduces heavy signal degradation.


## Repository Structure & Python Scripts

The implementation details embedded in the markdown file reflect the three core scripts:
**`Part1_4.py`:** Loads the orchestra wave file, calculates empirical message bandwidth, visualizes zoomed spectra with suppressed carrier peaks, and executes synchronous coherent detection with pre/post DC-blocking.
**`Part2.py`:** Simulates the multi-tone signal across all five $\mu$ indices, checks the zero-crossing boundaries, calculates power efficiency percentages, and plots the definitive Efficiency vs. $\mu$ characteristic curve.
**`Part3.py`:** Re-runs simulations focused on tuning lowpass filter cutoff characteristics ($1\text{ kHz}$, $15\text{ kHz}$, $50\text{ kHz}$) and highlights the inherent failure mode of envelope detectors when tracking suppressed carriers.
