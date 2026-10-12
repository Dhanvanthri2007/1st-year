"""
Digital Signal Encoding Simulator - NRZ (Non-Return-to-Zero)
=============================================================
Run this file in IDLE:  Open -> Run -> Run Module (F5)

Needs:  pip install numpy matplotlib

What it does
  1. Encodes a binary stream using NRZ-L and NRZ-I
  2. Draws the waveforms
  3. Decodes them back and verifies the result (no data lost)
  4. Adds noise to the channel and measures the Bit Error Rate (BER)
  5. Compares a basic decoder vs an optimised decoder
  6. Shows the "long run of zeros/ones" synchronisation problem
"""

import random
import numpy as np
import matplotlib.pyplot as plt

SAMPLES_PER_BIT = 50      # how many points we draw for every bit
HIGH, LOW = +1, -1        # signal voltage levels (volts)


# ----------------------------------------------------------------------
# PART 1 : ENCODING  (bits -> voltage level for each bit)
# ----------------------------------------------------------------------
def nrz_l_encode(bits):
    """NRZ-L : level depends on the bit value. 1 -> +V, 0 -> -V."""
    return [HIGH if b == 1 else LOW for b in bits]


def nrz_i_encode(bits, start_level=LOW):
    """NRZ-I : a 1 makes the level FLIP, a 0 keeps the same level."""
    levels = []
    level = start_level
    for b in bits:
        if b == 1:
            level = -level          # transition on 1
        levels.append(level)
    return levels


def to_waveform(levels):
    """Stretch each level over SAMPLES_PER_BIT points so we can plot it."""
    return np.repeat(levels, SAMPLES_PER_BIT).astype(float)


# ----------------------------------------------------------------------
# PART 2 : DECODING  (waveform -> bits)
# ----------------------------------------------------------------------
def recover_levels_basic(wave):
    """BASIC decoder: look at ONE sample in the middle of each bit."""
    n = len(wave) // SAMPLES_PER_BIT
    mid = SAMPLES_PER_BIT // 2
    samples = [wave[i * SAMPLES_PER_BIT + mid] for i in range(n)]
    return [HIGH if s > 0 else LOW for s in samples]


def recover_levels_optimised(wave):
    """OPTIMISED decoder (integrate-and-dump): AVERAGE the whole bit period.
    Averaging cancels random noise, so it makes fewer mistakes."""
    n = len(wave) // SAMPLES_PER_BIT
    avg = wave[:n * SAMPLES_PER_BIT].reshape(n, SAMPLES_PER_BIT).mean(axis=1)
    return [HIGH if a > 0 else LOW for a in avg]


def nrz_l_decode(levels):
    return [1 if lv == HIGH else 0 for lv in levels]


def nrz_i_decode(levels, start_level=LOW):
    bits = []
    previous = start_level
    for lv in levels:
        bits.append(1 if lv != previous else 0)   # change = 1, same = 0
        previous = lv
    return bits


# ----------------------------------------------------------------------
# PART 3 : CHANNEL + MEASUREMENTS
# ----------------------------------------------------------------------
def add_noise(wave, sigma):
    """Simulate a noisy cable: add random Gaussian noise."""
    return wave + np.random.normal(0, sigma, len(wave))


def bit_error_rate(sent, received):
    errors = sum(1 for a, b in zip(sent, received) if a != b)
    return errors / len(sent)


def count_transitions(levels):
    return sum(1 for i in range(1, len(levels)) if levels[i] != levels[i - 1])


def dc_component(levels):
    return sum(levels) / len(levels)


# ----------------------------------------------------------------------
# PART 4 : PLOTTING HELPERS
# ----------------------------------------------------------------------
def draw_waveform(ax, wave, bits, title, color):
    t = np.arange(len(wave)) / SAMPLES_PER_BIT          # time in bit-periods
    ax.plot(t, wave, color=color, linewidth=2)
    for i in range(len(bits) + 1):                      # dashed bit boundaries
        ax.axvline(i, color="grey", linestyle="--", linewidth=0.5)
    for i, b in enumerate(bits):                        # label each bit
        ax.text(i + 0.5, 1.45, str(b), ha="center", fontsize=11, fontweight="bold")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylim(-1.8, 1.9)
    ax.set_yticks([-1, 0, 1])
    ax.set_ylabel("Voltage (V)")
    ax.set_title(title)


# ----------------------------------------------------------------------
# EXPERIMENT 1 : encode, plot, decode, verify
# ----------------------------------------------------------------------
def experiment_encoding(bits):
    lv_l = nrz_l_encode(bits)
    lv_i = nrz_i_encode(bits)
    wave_l = to_waveform(lv_l)
    wave_i = to_waveform(lv_i)

    # decode and verify (round trip must give the original data)
    ok_l = nrz_l_decode(recover_levels_basic(wave_l)) == bits
    ok_i = nrz_i_decode(recover_levels_basic(wave_i)) == bits

    print("\n=== EXPERIMENT 1 : Encoding & decoding ===")
    print("Input bits      :", "".join(map(str, bits)))
    print("NRZ-L levels    :", lv_l)
    print("NRZ-I levels    :", lv_i)
    print("NRZ-L decoded OK:", ok_l)
    print("NRZ-I decoded OK:", ok_i)
    print("Transitions     : NRZ-L =", count_transitions(lv_l),
          "| NRZ-I =", count_transitions(lv_i))

    fig, axes = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
    # top plot: the raw digital data
    raw = to_waveform([1 if b else 0 for b in bits])
    t = np.arange(len(raw)) / SAMPLES_PER_BIT
    axes[0].plot(t, raw, color="black", linewidth=2)
    axes[0].set_title("Input binary stream")
    axes[0].set_ylim(-0.3, 1.5)
    axes[0].set_yticks([0, 1])
    for i in range(len(bits) + 1):
        axes[0].axvline(i, color="grey", linestyle="--", linewidth=0.5)
    for i, b in enumerate(bits):
        axes[0].text(i + 0.5, 1.2, str(b), ha="center", fontweight="bold")
    draw_waveform(axes[1], wave_l, bits, "NRZ-L  (1 = +V, 0 = -V)", "tab:blue")
    draw_waveform(axes[2], wave_i, bits, "NRZ-I  (1 = transition, 0 = no change)", "tab:red")
    axes[2].set_xlabel("Time (bit periods)")
    plt.tight_layout()
    plt.savefig("fig1_encoding.png", dpi=150)


# ----------------------------------------------------------------------
# EXPERIMENT 2 : noisy channel, basic vs optimised decoder
# ----------------------------------------------------------------------
def experiment_noise_demo(bits):
    sigma = 0.8
    wave = to_waveform(nrz_l_encode(bits))
    noisy = add_noise(wave, sigma)
    rx_basic = nrz_l_decode(recover_levels_basic(noisy))
    rx_opt = nrz_l_decode(recover_levels_optimised(noisy))

    print("\n=== EXPERIMENT 2 : Noisy channel (sigma = %.1f) ===" % sigma)
    print("Sent            :", "".join(map(str, bits)))
    print("Basic decoder   :", "".join(map(str, rx_basic)),
          " BER = %.3f" % bit_error_rate(bits, rx_basic))
    print("Optimised decoder:", "".join(map(str, rx_opt)),
          " BER = %.3f" % bit_error_rate(bits, rx_opt))

    fig, axes = plt.subplots(2, 1, figsize=(11, 5), sharex=True)
    draw_waveform(axes[0], wave, bits, "Transmitted NRZ-L signal", "tab:blue")
    draw_waveform(axes[1], noisy, bits, "Received signal after noise (sigma = %.1f)" % sigma, "tab:orange")
    axes[1].set_ylim(-3, 3)
    axes[1].set_xlabel("Time (bit periods)")
    plt.tight_layout()
    plt.savefig("fig2_noisy_signal.png", dpi=150)


# ----------------------------------------------------------------------
# EXPERIMENT 3 : BER vs noise level (performance analysis)
# ----------------------------------------------------------------------
def experiment_ber_curve(num_bits=20000):
    sigmas = np.arange(0.2, 2.01, 0.2)
    bits = [random.randint(0, 1) for _ in range(num_bits)]
    wave_l = to_waveform(nrz_l_encode(bits))
    wave_i = to_waveform(nrz_i_encode(bits))

    ber_basic, ber_opt, ber_i = [], [], []
    for s in sigmas:
        nl = add_noise(wave_l, s)
        ni = add_noise(wave_i, s)
        ber_basic.append(bit_error_rate(bits, nrz_l_decode(recover_levels_basic(nl))))
        ber_opt.append(bit_error_rate(bits, nrz_l_decode(recover_levels_optimised(nl))))
        ber_i.append(bit_error_rate(bits, nrz_i_decode(recover_levels_optimised(ni))))

    print("\n=== EXPERIMENT 3 : BER vs noise (%d bits) ===" % num_bits)
    print("sigma | NRZ-L basic | NRZ-L optimised | NRZ-I optimised")
    for s, a, b, c in zip(sigmas, ber_basic, ber_opt, ber_i):
        print(" %.1f  |   %.4f    |     %.4f      |     %.4f" % (s, a, b, c))

    plt.figure(figsize=(8, 5))
    plt.plot(sigmas, ber_basic, "o-", label="NRZ-L, basic decoder (1 sample)")
    plt.plot(sigmas, ber_opt, "s-", label="NRZ-L, optimised decoder (average)")
    plt.plot(sigmas, ber_i, "^-", label="NRZ-I, optimised decoder")
    plt.xlabel("Noise standard deviation (sigma)")
    plt.ylabel("Bit Error Rate (BER)")
    plt.title("Performance: BER vs channel noise")
    plt.grid(True, alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig("fig3_ber_curve.png", dpi=150)


# ----------------------------------------------------------------------
# EXPERIMENT 4 : weakness of NRZ - long runs and no clock information
# ----------------------------------------------------------------------
def experiment_sync_problem():
    bits = [1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1]      # long run of 1s
    lv_l = nrz_l_encode(bits)
    lv_i = nrz_i_encode([0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0])  # long run of 0s in NRZ-I
    print("\n=== EXPERIMENT 4 : Synchronisation weakness ===")
    print("NRZ-L with eight 1s in a row has", count_transitions(lv_l),
          "transitions and DC component = %.2f" % dc_component(lv_l))
    print("NRZ-I with eight 0s in a row has", count_transitions(lv_i),
          "transition(s) -> receiver clock can drift!")

    fig, axes = plt.subplots(2, 1, figsize=(11, 5))
    draw_waveform(axes[0], to_waveform(lv_l), bits,
                  "NRZ-L: long run of 1s -> no transitions, receiver may lose sync", "tab:blue")
    bits2 = [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0]
    draw_waveform(axes[1], to_waveform(lv_i), bits2,
                  "NRZ-I: long run of 0s -> no transitions, receiver may lose sync", "tab:red")
    axes[1].set_xlabel("Time (bit periods)")
    plt.tight_layout()
    plt.savefig("fig4_sync_problem.png", dpi=150)


# ----------------------------------------------------------------------
# MAIN PROGRAM
# ----------------------------------------------------------------------
def main():
    random.seed(2); np.random.seed(2)
    print("=" * 55)
    print("   NRZ ENCODING SIMULATOR  (NRZ-L and NRZ-I)")
    print("=" * 55)
    text = input("Enter a binary stream (e.g. 10110010) or press Enter for default: ").strip()
    if text == "" or any(c not in "01" for c in text):
        if text != "":
            print("Invalid input - only 0 and 1 allowed. Using default.")
        text = "1011001110"
    bits = [int(c) for c in text]

    experiment_encoding(bits)
    longer = [random.randint(0, 1) for _ in range(20)]
    experiment_noise_demo(longer)
    experiment_ber_curve()
    experiment_sync_problem()

    print("\nAll figures saved as PNG files in the current folder.")
    plt.show()          # opens the four figure windows


if __name__ == "__main__":
    main()
