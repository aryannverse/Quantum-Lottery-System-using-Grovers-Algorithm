#!/usr/bin/env python3
"""Quantum Lottery System using Grover's Algorithm.

Workflow:
1) Generate a winning number with quantum randomness.
2) Search for that number using Grover's Algorithm.
3) Visualize the measured distribution.
"""

import argparse
import math
from typing import Any, Dict

from qiskit import QuantumCircuit, transpile
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator


def _bit_for_qubit(state_label: str, qubit_index: int) -> str:
    """Return bit value for a specific qubit index from a Qiskit state label.

    Qiskit count keys are ordered as q_{n-1}...q_0, so qubit index maps from the right.
    """
    return state_label[::-1][qubit_index]


def generate_quantum_winner(num_qubits: int) -> str:
    """Generate a random winning number via superposition and measurement."""
    qc = QuantumCircuit(num_qubits, num_qubits)
    qc.h(range(num_qubits))
    qc.measure(range(num_qubits), range(num_qubits))

    simulator = AerSimulator()
    compiled = transpile(qc, simulator)
    result = simulator.run(compiled, shots=1).result()
    counts = result.get_counts(compiled)
    return next(iter(counts.keys()))


def apply_oracle(qc: QuantumCircuit, target: str) -> None:
    """Mark target state by phase inversion (oracle)."""
    n = qc.num_qubits

    # Map target to |11...1> with X on 0-bit positions.
    for qubit in range(n):
        if _bit_for_qubit(target, qubit) == "0":
            qc.x(qubit)

    # Multi-controlled Z.
    if n == 1:
        qc.z(0)
    else:
        qc.h(n - 1)
        qc.mcx(list(range(n - 1)), n - 1)
        qc.h(n - 1)

    # Uncompute mapping.
    for qubit in range(n):
        if _bit_for_qubit(target, qubit) == "0":
            qc.x(qubit)


def apply_diffusion(qc: QuantumCircuit) -> None:
    """Apply Grover diffusion operator for amplitude amplification."""
    n = qc.num_qubits

    qc.h(range(n))
    qc.x(range(n))

    if n == 1:
        qc.z(0)
    else:
        qc.h(n - 1)
        qc.mcx(list(range(n - 1)), n - 1)
        qc.h(n - 1)

    qc.x(range(n))
    qc.h(range(n))


def build_grover_circuit(num_qubits: int, target: str, iterations: int) -> QuantumCircuit:
    """Build Grover search circuit for a given target."""
    qc = QuantumCircuit(num_qubits, num_qubits)
    qc.h(range(num_qubits))

    for _ in range(iterations):
        apply_oracle(qc, target)
        apply_diffusion(qc)

    qc.measure(range(num_qubits), range(num_qubits))
    return qc


def recommended_iterations(num_qubits: int) -> int:
    """Return near-optimal Grover iteration count for one marked element."""
    n_states = 2**num_qubits
    # floor(pi/4 * sqrt(N)) is standard for one marked item; keep minimum 1 for demos.
    return max(1, int(math.floor((math.pi / 4) * math.sqrt(n_states))))


def run_quantum_lottery_experiment(num_qubits: int, shots: int) -> Dict[str, Any]:
    """Execute Grover search flow and return raw experiment results."""
    winner = generate_quantum_winner(num_qubits)
    iterations = recommended_iterations(num_qubits)

    qc = build_grover_circuit(num_qubits, winner, iterations)
    simulator = AerSimulator()
    compiled = transpile(qc, simulator)
    result = simulator.run(compiled, shots=shots).result()
    counts = result.get_counts(compiled)

    measured_top = max(counts, key=counts.get)

    return {
        "winner": winner,
        "iterations": iterations,
        "top_result": measured_top,
        "match": winner == measured_top,
        "shots": shots,
        "counts": counts,
    }


def run_quantum_lottery(num_qubits: int, shots: int, output_path: str) -> Dict[str, Any]:
    """Execute full flow and save histogram image to output path."""
    experiment = run_quantum_lottery_experiment(num_qubits, shots)
    fig = plot_histogram(
        experiment["counts"],
        title="Quantum Lottery Result Distribution (Grover Search)",
    )
    fig.savefig(output_path, dpi=200, bbox_inches="tight")

    return {
        "winner": experiment["winner"],
        "iterations": experiment["iterations"],
        "top_result": experiment["top_result"],
        "match": experiment["match"],
        "histogram_path": output_path,
        "shots": experiment["shots"],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Quantum Lottery with Grover's Algorithm")
    parser.add_argument("--qubits", type=int, default=2, help="Number of qubits (>=1)")
    parser.add_argument("--shots", type=int, default=2048, help="Number of measurement shots")
    parser.add_argument(
        "--output",
        type=str,
        default="grover_lottery_histogram.png",
        help="Output histogram image path",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.qubits < 1:
        raise ValueError("--qubits must be >= 1")
    if args.shots < 1:
        raise ValueError("--shots must be >= 1")

    result = run_quantum_lottery(args.qubits, args.shots, args.output)

    print("=== Quantum Lottery System using Grover's Algorithm ===")
    print(f"Qubits: {args.qubits}")
    print(f"Search space size: {2**args.qubits}")
    print(f"Quantum-random winning number: {result['winner']}")
    print(f"Grover iterations used: {result['iterations']}")
    print(f"Most frequent measured result: {result['top_result']}")
    print(f"Top result matches winning number: {result['match']}")
    print(f"Shots: {result['shots']}")
    print(f"Histogram saved to: {result['histogram_path']}")


if __name__ == "__main__":
    main()
