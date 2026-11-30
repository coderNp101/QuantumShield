# QuantumShield – Quantum Error Detection and Noise Analysis

QuantumShield is an educational Qiskit project that demonstrates how noise
affects Bell-state measurements and how readout calibration can mitigate
measurement errors.

## Features

- Creates a Bell state using Hadamard and CNOT gates.
- Simulates bit-flip, phase-flip and depolarizing gate noise.
- Measures the Bell state in both Z and X bases.
- Plots correlation reliability against increasing noise probability.
- Demonstrates readout-error mitigation using a calibrated assignment matrix.

## Requirements

- Python 3.10 or newer
- Qiskit
- Qiskit Aer
- NumPy
- Matplotlib

## Install on Ubuntu

```bash
mkdir QuantumShield
cd QuantumShield
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If virtual-environment creation fails, install the Ubuntu package first:

```bash
sudo apt update
sudo apt install python3-venv
```

## Run

```bash
python quantumshield.py
```

The program displays two graphs and saves:

- `noise_analysis.png`
- `readout_mitigation.png`

## Understanding the experiment

The circuit prepares:

\[
|\Phi^+\rangle = \frac{|00\rangle + |11\rangle}{\sqrt{2}}
\]

For this Bell state, ideal measurements in either the Z basis or the X basis
produce correlated outcomes (00 or 11).

The program attaches a selected quantum error channel after H and CX gates.
It sweeps the error probability from 0 to 0.20 and measures the fraction of
shots with equal bits. This is a correlation score, not a complete measure
of quantum-state fidelity.

### Why use two measurement bases?

- Bit-flip errors can damage Z-basis correlations.
- Phase-flip errors can damage X-basis correlations.
- Depolarizing noise can damage correlations in both bases.

The exact curves depend on where noise is inserted in the circuit and on
finite-shot sampling.

### Error mitigation

The readout experiment adds a known 8% readout-flip probability. It measures
four calibration states (00, 01, 10, 11) to estimate a 4×4 assignment matrix.
The inverse/pseudoinverse of this matrix is used to correct the observed
probability distribution.

**Important limitation:** this mitigation step corrects readout errors only.
It does not undo gate noise or guarantee fault-tolerant quantum computation.
The project is a simulator for learning and demonstration, not a security
or hardware certification tool.

## Suggested presentation flow

1. Problem: quantum states are fragile and operations are noisy.
2. Bell state: demonstrate entanglement using H and CX.
3. Noise: explain bit flip, phase flip and depolarizing channels.
4. Experiment: compare Z- and X-basis correlations.
5. Mitigation: show raw and calibrated readout distributions.
6. Limitation and future work: quantum error correction codes, surface codes,
   zero-noise extrapolation, and experiments on real quantum hardware.
