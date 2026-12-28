"""Reproduce the two saved states from Qiskit Aer issue 2556 on CPU."""
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

circuit = QuantumCircuit(3)
circuit.x(2)
circuit.initialize([0.8, 0, 0, 0.6j], [0, 1])
circuit.save_statevector()

for method in ("statevector", "matrix_product_state"):
    backend = AerSimulator(method=method, device="CPU")
    result = backend.run(circuit, shots=1, seed_simulator=77,
                         fusion_enable=False).result()
    if not result.success:
        raise RuntimeError(result.status)
    weights = [abs(z) ** 2 for z in result.get_statevector().data]
    print(f"{method}   |100⟩ {weights[4]:.2f}   |111⟩ {weights[7]:.2f}"
          f"   sum {sum(weights):.2f}")
