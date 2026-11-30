"""
QuantumShield: Quantum Error Detection and Noise Analysis
Educational Qiskit Aer simulation.

Noise is applied after H and CX gates. Readout mitigation is demonstrated
separately and only corrects measurement/readout errors.
"""

import numpy as np
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (
    NoiseModel, pauli_error, depolarizing_error, ReadoutError
)

SHOTS = 8000
NOISE_LEVELS = np.linspace(0.0, 0.20, 9)
SIMULATOR = AerSimulator()


def make_noise_model(noise_type, probability):
    """Create a noise model and attach the selected error to H and CX."""
    model = NoiseModel()

    if noise_type == "bit_flip":
        one_qubit_error = pauli_error([
            ("X", probability),
            ("I", 1 - probability)
        ])
        two_qubit_error = one_qubit_error.tensor(one_qubit_error)

    elif noise_type == "phase_flip":
        one_qubit_error = pauli_error([
            ("Z", probability),
            ("I", 1 - probability)
        ])
        two_qubit_error = one_qubit_error.tensor(one_qubit_error)

    elif noise_type == "depolarizing":
        one_qubit_error = depolarizing_error(probability, 1)
        two_qubit_error = depolarizing_error(probability, 2)

    else:
        raise ValueError("Unknown noise type: " + noise_type)

    model.add_all_qubit_quantum_error(one_qubit_error, ["h"])
    model.add_all_qubit_quantum_error(two_qubit_error, ["cx"])
    return model


def make_bell_circuit(measurement_basis="Z"):
    """
    Prepare |Phi+> = (|00> + |11>)/sqrt(2).
    For X-basis measurement, apply H to both qubits before measuring.
    """
    circuit = QuantumCircuit(2, 2)
    circuit.h(0)
    circuit.cx(0, 1)

    if measurement_basis.upper() == "X":
        circuit.h(0)
        circuit.h(1)

    circuit.measure([0, 1], [0, 1])
    return circuit


def run_counts(circuit, noise_model=None, shots=SHOTS):
    """Run one circuit and return its measurement counts."""
    simulator = AerSimulator(noise_model=noise_model)
    compiled = transpile(circuit, simulator)
    result = simulator.run(compiled, shots=shots).result()
    return result.get_counts()


def correlation_score(counts):
    """
    Fraction of shots with equal measured bits.
    For |Phi+>, ideal Z-basis and X-basis measurements both give equal bits.
    """
    total = sum(counts.values())
    equal = sum(value for bitstring, value in counts.items()
                if bitstring.replace(" ", "") in ("00", "11"))
    return equal / total if total else 0.0


def run_noise_sweep():
    """Measure Bell-state correlations as noise probability increases."""
    noise_types = {
        "bit_flip": "Bit-flip",
        "phase_flip": "Phase-flip",
        "depolarizing": "Depolarizing"
    }

    results = {name: {"Z": [], "X": []} for name in noise_types}

    for noise_key in noise_types:
        for probability in NOISE_LEVELS:
            model = make_noise_model(noise_key, probability)

            for basis in ("Z", "X"):
                circuit = make_bell_circuit(basis)
                counts = run_counts(circuit, model)
                results[noise_key][basis].append(correlation_score(counts))

    return results


def plot_noise_sweep(results):
    """Plot Z- and X-basis correlation scores for each noise channel."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)

    labels = {
        "bit_flip": "Bit-flip",
        "phase_flip": "Phase-flip",
        "depolarizing": "Depolarizing"
    }

    for axis, basis in zip(axes, ("Z", "X")):
        for noise_key, label in labels.items():
            axis.plot(
                NOISE_LEVELS,
                results[noise_key][basis],
                marker="o",
                label=label
            )

        axis.axhline(1.0, linestyle="--", linewidth=1)
        axis.set_title(f"{basis}-basis correlation")
        axis.set_xlabel("Noise probability")
        axis.set_ylabel("Probability of equal outcomes")
        axis.set_ylim(0.45, 1.03)
        axis.grid(True, alpha=0.3)
        axis.legend()

    fig.suptitle("QuantumShield: Bell-state reliability under noise")
    fig.tight_layout()
    plt.savefig("noise_analysis.png", dpi=160)
    plt.show()


def build_readout_calibration(noise_model, shots=SHOTS):
    """
    Build a 4x4 readout assignment matrix.
    A[observed, prepared] = P(observed | prepared).
    Bitstrings use Qiskit's displayed order q1q0.
    """
    assignment = np.zeros((4, 4), dtype=float)

    for prepared in range(4):
        circuit = QuantumCircuit(2, 2)

        # Integer bit 0 corresponds to q0; bit 1 corresponds to q1.
        if prepared & 1:
            circuit.x(0)
        if prepared & 2:
            circuit.x(1)

        circuit.measure([0, 1], [0, 1])
        counts = run_counts(circuit, noise_model, shots)

        for bitstring, count in counts.items():
            observed = int(bitstring.replace(" ", ""), 2)
            assignment[observed, prepared] = count / shots

    return assignment


def mitigate_readout(observed_counts, assignment):
    """
    Estimate the ideal probability vector using matrix inversion.
    Negative estimates from statistical noise are clipped, then normalized.
    """
    observed = np.zeros(4, dtype=float)
    total = sum(observed_counts.values())

    for bitstring, count in observed_counts.items():
        index = int(bitstring.replace(" ", ""), 2)
        observed[index] += count / total

    estimated = np.linalg.pinv(assignment) @ observed
    estimated = np.clip(estimated, 0, None)

    if estimated.sum() > 0:
        estimated /= estimated.sum()

    return observed, estimated


def run_readout_mitigation_demo():
    """
    Add readout errors only, calibrate them, and compare raw vs corrected
    Bell-state measurement distributions.
    """
    readout_probability = 0.08
    readout_error = ReadoutError([
        [1 - readout_probability, readout_probability],
        [readout_probability, 1 - readout_probability]
    ])

    readout_model = NoiseModel()
    readout_model.add_all_qubit_readout_error(readout_error)

    calibration = build_readout_calibration(readout_model)
    bell_circuit = make_bell_circuit("Z")
    raw_counts = run_counts(bell_circuit, readout_model)

    raw, corrected = mitigate_readout(raw_counts, calibration)

    labels = ["00", "01", "10", "11"]
    x = np.arange(4)
    width = 0.26

    plt.figure(figsize=(9, 5))
    plt.bar(x - width, raw, width, label="Raw measured")
    plt.bar(x, corrected, width, label="After readout mitigation")
    plt.bar(x + width, [0.5, 0, 0, 0.5], width, label="Ideal Bell state")
    plt.xticks(x, labels)
    plt.ylabel("Probability")
    plt.xlabel("Measurement outcome (q1q0)")
    plt.title("Readout error mitigation")
    plt.legend()
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig("readout_mitigation.png", dpi=160)
    plt.show()

    print("\nREADOUT MITIGATION")
    print("Raw distribution:       ", np.round(raw, 3))
    print("Mitigated distribution: ", np.round(corrected, 3))
    print("Ideal distribution:      ", [0.5, 0.0, 0.0, 0.5])
    print("\nNote: this calibration corrects readout errors, not gate errors.")


def main():
    print("=" * 58)
    print("QUANTUMSHIELD: QUANTUM ERROR DETECTION & NOISE ANALYSIS")
    print("=" * 58)

    print("\n1. Ideal Bell state")
    ideal_z = run_counts(make_bell_circuit("Z"))
    ideal_x = run_counts(make_bell_circuit("X"))
    print("Z-basis counts:", ideal_z)
    print("X-basis counts:", ideal_x)
    print("Expected: mostly 00 and 11 in both bases.")

    print("\n2. Running bit-flip, phase-flip and depolarizing noise sweep...")
    sweep_results = run_noise_sweep()
    plot_noise_sweep(sweep_results)
    print("Saved graph: noise_analysis.png")

    print("\n3. Demonstrating readout error mitigation...")
    run_readout_mitigation_demo()
    print("Saved graph: readout_mitigation.png")

    print("\nExperiment complete.")


if __name__ == "__main__":
    main()
