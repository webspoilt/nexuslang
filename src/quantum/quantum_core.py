#!/usr/bin/env python3
"""
NexusLang Quantum Computing Core
Language-level quantum programming constructs and circuit simulation
"""
from typing import List, Dict, Optional, Union, Tuple, Any
from enum import Enum, auto
import math
import random
import json
from dataclasses import dataclass, field

class QuantumGate(Enum):
    """Quantum gate types"""
    I = auto()        # Identity
    X = auto()        # Pauli-X (NOT)
    Y = auto()        # Pauli-Y  
    Z = auto()        # Pauli-Z
    H = auto()        # Hadamard
    S = auto()        # Phase
    T = auto()        # π/8 phase
    RX = auto()       # Rotation around X-axis
    RY = auto()       # Rotation around Y-axis
    RZ = auto()       # Rotation around Z-axis
    CX = auto()       # Controlled-NOT
    CY = auto()       # Controlled-Y
    CZ = auto()       # Controlled-Z
    SWAP = auto()     # Swap
    CSWAP = auto()    # Controlled-SWAP
    CCNOT = auto()    # Toffoli (CCX)
    MEASURE = auto()  # Measurement

@dataclass
class QuantumState:
    """Quantum state representation"""
    amplitudes: Dict[int, complex] = field(default_factory=dict)
    num_qubits: int = 0
    
    def __post_init__(self):
        if not self.amplitudes and self.num_qubits > 0:
            # Initialize to |00...0⟩ state
            self.amplitudes[0] = 1.0 + 0j
    
    def normalize(self):
        """Normalize the quantum state"""
        norm = sum(abs(amp) ** 2 for amp in self.amplitudes.values())
        if norm > 0:
            norm = math.sqrt(norm)
            for key in self.amplitudes:
                self.amplitudes[key] /= norm
    
    def get_probability(self, basis_state: int) -> float:
        """Get measurement probability of a basis state"""
        return abs(self.amplitudes.get(basis_state, 0.0 + 0j)) ** 2

class QuantumCircuit:
    """Quantum circuit representation"""
    
    def __init__(self, num_qubits: int, name: str = "circuit"):
        self.num_qubits = num_qubits
        self.name = name
        self.gates: List[Tuple[QuantumGate, List[int], Optional[Dict]]] = []
        self.measurement_map: Dict[int, int] = {}  # qubit -> classical bit
        
    def add_gate(self, gate: QuantumGate, qubits: List[int], params: Optional[Dict] = None):
        """Add a quantum gate to the circuit"""
        self.gates.append((gate, qubits, params or {}))
    
    def h(self, qubit: int):
        """Add Hadamard gate"""
        self.add_gate(QuantumGate.H, [qubit])
    
    def x(self, qubit: int):
        """Add Pauli-X gate"""
        self.add_gate(QuantumGate.X, [qubit])
    
    def y(self, qubit: int):
        """Add Pauli-Y gate"""
        self.add_gate(QuantumGate.Y, [qubit])
    
    def z(self, qubit: int):
        """Add Pauli-Z gate"""
        self.add_gate(QuantumGate.Z, [qubit])
    
    def cx(self, control: int, target: int):
        """Add Controlled-NOT gate"""
        self.add_gate(QuantumGate.CX, [control, target])
    
    def cz(self, control: int, target: int):
        """Add Controlled-Z gate"""
        self.add_gate(QuantumGate.CZ, [control, target])
    
    def swap(self, qubit1: int, qubit2: int):
        """Add SWAP gate"""
        self.add_gate(QuantumGate.SWAP, [qubit1, qubit2])
    
    def measure(self, qubit: int, classical_bit: int):
        """Add measurement"""
        self.measurement_map[qubit] = classical_bit
        self.add_gate(QuantumGate.MEASURE, [qubit, classical_bit])
    
    def to_qasm(self) -> str:
        """Convert circuit to QASM format"""
        qasm = f"OPENQASM 2.0;\ninclude 'qelib1.inc';\n\n"
        qasm += f"qreg q[{self.num_qubits}];\n"
        qasm += f"creg c[{self.num_qubits}];\n\n"
        
        for gate, qubits, params in self.gates:
            if gate == QuantumGate.H:
                qasm += f"h q[{qubits[0]}];\n"
            elif gate == QuantumGate.X:
                qasm += f"x q[{qubits[0]}];\n"
            elif gate == QuantumGate.Y:
                qasm += f"y q[{qubits[0]}];\n"
            elif gate == QuantumGate.Z:
                qasm += f"z q[{qubits[0]}];\n"
            elif gate == QuantumGate.CX:
                qasm += f"cx q[{qubits[0]}], q[{qubits[1]}];\n"
            elif gate == QuantumGate.CZ:
                qasm += f"cz q[{qubits[0]}], q[{qubits[1]}];\n"
            elif gate == QuantumGate.SWAP:
                qasm += f"swap q[{qubits[0]}], q[{qubits[1]}];\n"
            elif gate == QuantumGate.MEASURE:
                qasm += f"measure q[{qubits[0]}] -> c[{qubits[1]}];\n"
        
        return qasm

class QuantumSimulator:
    """Quantum circuit simulator"""
    
    def __init__(self, num_qubits: int):
        self.num_qubits = num_qubits
        self.state = QuantumState(num_qubits=num_qubits)
        
    def apply_gate(self, gate: QuantumGate, qubits: List[int], params: Optional[Dict] = None):
        """Apply a quantum gate to the state"""
        params = params or {}
        
        if gate == QuantumGate.H:
            self._apply_hadamard(qubits[0])
        elif gate == QuantumGate.X:
            self._apply_pauli_x(qubits[0])
        elif gate == QuantumGate.Y:
            self._apply_pauli_y(qubits[0])
        elif gate == QuantumGate.Z:
            self._apply_pauli_z(qubits[0])
        elif gate == QuantumGate.CX:
            self._apply_cnot(qubits[0], qubits[1])
        elif gate == QuantumGate.CZ:
            self._apply_cz(qubits[0], qubits[1])
        elif gate == QuantumGate.SWAP:
            self._apply_swap(qubits[0], qubits[1])
    
    def _apply_hadamard(self, qubit: int):
        """Apply Hadamard gate"""
        new_amplitudes = {}
        for state, amplitude in self.state.amplitudes.items():
            if (state >> qubit) & 1:  # |1⟩ state
                new_state = state & ~(1 << qubit)  # Flip to |0⟩
                new_amplitudes[new_state] = new_amplitudes.get(new_state, 0.0 + 0j) + amplitude / math.sqrt(2)
                new_amplitudes[state] = new_amplitudes.get(state, 0.0 + 0j) - amplitude / math.sqrt(2)
            else:  # |0⟩ state
                new_state = state | (1 << qubit)  # Flip to |1⟩
                new_amplitudes[new_state] = new_amplitudes.get(new_state, 0.0 + 0j) + amplitude / math.sqrt(2)
                new_amplitudes[state] = new_amplitudes.get(state, 0.0 + 0j) + amplitude / math.sqrt(2)
        
        self.state.amplitudes = new_amplitudes
        self.state.normalize()
    
    def _apply_pauli_x(self, qubit: int):
        """Apply Pauli-X gate (NOT gate)"""
        new_amplitudes = {}
        for state, amplitude in self.state.amplitudes.items():
            new_state = state ^ (1 << qubit)  # Flip qubit
            new_amplitudes[new_state] = amplitude
        
        self.state.amplitudes = new_amplitudes
        self.state.normalize()
    
    def _apply_pauli_y(self, qubit: int):
        """Apply Pauli-Y gate"""
        new_amplitudes = {}
        for state, amplitude in self.state.amplitudes.items():
            if (state >> qubit) & 1:  # |1⟩ state
                new_state = state & ~(1 << qubit)  # Flip to |0⟩
                new_amplitudes[new_state] = -1j * amplitude
            else:  # |0⟩ state
                new_state = state | (1 << qubit)  # Flip to |1⟩
                new_amplitudes[new_state] = 1j * amplitude
        
        self.state.amplitudes = new_amplitudes
        self.state.normalize()
    
    def _apply_pauli_z(self, qubit: int):
        """Apply Pauli-Z gate"""
        new_amplitudes = {}
        for state, amplitude in self.state.amplitudes.items():
            if (state >> qubit) & 1:  # |1⟩ state
                new_amplitudes[state] = -amplitude
            else:  # |0⟩ state
                new_amplitudes[state] = amplitude
        
        self.state.amplitudes = new_amplitudes
        self.state.normalize()
    
    def _apply_cnot(self, control: int, target: int):
        """Apply Controlled-NOT gate"""
        new_amplitudes = {}
        for state, amplitude in self.state.amplitudes.items():
            if (state >> control) & 1:  # Control is |1⟩
                new_state = state ^ (1 << target)  # Flip target
                new_amplitudes[new_state] = amplitude
            else:  # Control is |0⟩
                new_amplitudes[state] = amplitude
        
        self.state.amplitudes = new_amplitudes
        self.state.normalize()
    
    def _apply_cz(self, control: int, target: int):
        """Apply Controlled-Z gate"""
        new_amplitudes = {}
        for state, amplitude in self.state.amplitudes.items():
            if (state >> control) & 1 and (state >> target) & 1:  # Both are |1⟩
                new_amplitudes[state] = -amplitude
            else:
                new_amplitudes[state] = amplitude
        
        self.state.amplitudes = new_amplitudes
        self.state.normalize()
    
    def _apply_swap(self, qubit1: int, qubit2: int):
        """Apply SWAP gate"""
        new_amplitudes = {}
        for state, amplitude in self.state.amplitudes.items():
            # Check if qubits are different
            bit1 = (state >> qubit1) & 1
            bit2 = (state >> qubit2) & 1
            
            if bit1 != bit2:
                new_state = state ^ ((1 << qubit1) | (1 << qubit2))  # Swap bits
                new_amplitudes[new_state] = amplitude
            else:
                new_amplitudes[state] = amplitude
        
        self.state.amplitudes = new_amplitudes
        self.state.normalize()
    
    def execute_circuit(self, circuit: QuantumCircuit) -> QuantumState:
        """Execute a quantum circuit"""
        for gate, qubits, params in circuit.gates:
            self.apply_gate(gate, qubits, params)
        
        return self.state
    
    def measure_all(self, shots: int = 1000) -> Dict[int, int]:
        """Measure all qubits"""
        results = {}
        for _ in range(shots):
            # Generate random measurement based on probabilities
            rand_val = random.random()
            cumulative = 0.0
            
            for state in range(1 << self.num_qubits):
                prob = self.state.get_probability(state)
                cumulative += prob
                if rand_val < cumulative:
                    results[state] = results.get(state, 0) + 1
                    break
        
        return results

# Quantum Algorithm Implementations
class QuantumAlgorithms:
    """Pre-built quantum algorithms"""
    
    @staticmethod
    def deutsch_jozsa(f_type: str, num_qubits: int) -> QuantumCircuit:
        """Deutsch-Jozsa algorithm for determining if a function is constant or balanced"""
        circuit = QuantumCircuit(num_qubits + 1, "deutsch_jozsa")
        
        # Initialize qubits
        circuit.x(num_qubits)  # Set last qubit to |1⟩
        
        # Apply Hadamard to all qubits
        for i in range(num_qubits + 1):
            circuit.h(i)
        
        # Apply oracle (simplified for demo)
        if f_type == "balanced":
            # For balanced function, apply balanced oracle
            for i in range(num_qubits):
                circuit.cx(i, num_qubits)
        # For constant function, oracle is identity (do nothing)
        
        # Apply Hadamard to first n qubits
        for i in range(num_qubits):
            circuit.h(i)
        
        return circuit
    
    @staticmethod
    def grover_search(num_qubits: int, target_state: int) -> QuantumCircuit:
        """Grover's search algorithm"""
        circuit = QuantumCircuit(num_qubits, "grover")
        
        # Initialize superposition
        for i in range(num_qubits):
            circuit.h(i)
        
        # Grover iterations
        iterations = int(math.pi * math.sqrt(2 ** num_qubits) / 4)
        for _ in range(iterations):
            # Oracle: mark target state
            circuit.x(target_state)
            for i in range(num_qubits):
                circuit.cx(i, target_state)
            circuit.x(target_state)
            
            # Diffusion operator
            for i in range(num_qubits):
                circuit.h(i)
                circuit.x(i)
            
            # Phase kickback
            for i in range(1, num_qubits):
                circuit.cx(0, i)
            circuit.h(0)
            circuit.x(0)
            circuit.h(0)
            
            # Reverse diffusion
            for i in range(1, num_qubits):
                circuit.cx(0, i)
            circuit.h(0)
            circuit.x(0)
            circuit.h(0)
            
            for i in range(num_qubits):
                circuit.x(i)
                circuit.h(i)
        
        return circuit
    
    @staticmethod
    def quantum_fourier_transform(num_qubits: int) -> QuantumCircuit:
        """Quantum Fourier Transform implementation"""
        circuit = QuantumCircuit(num_qubits, "qft")
        
        def qft_recursive(qubits: List[int]):
            if len(qubits) == 1:
                circuit.h(qubits[0])
            else:
                # Swap to reverse output order
                n = len(qubits)
                for i in range(n // 2):
                    circuit.swap(qubits[i], qubits[n - i - 1])
                
                circuit.h(qubits[0])
                # Apply controlled rotations
                for j in range(1, n):
                    angle = 2 * math.pi / (2 ** j)
                    circuit.cp(angle, qubits[0], qubits[j])
                
                # Recursive call on remaining qubits
                qft_recursive(qubits[1:])
        
        qft_recursive(list(range(num_qubits)))
        return circuit

# NexusLang Quantum Language Extensions
class QuantumLanguage:
    """Language-level quantum programming constructs"""
    
    def __init__(self):
        self.quantum_circuits: Dict[str, QuantumCircuit] = {}
        self.simulators: Dict[str, QuantumSimulator] = {}
    
    def create_circuit(self, name: str, num_qubits: int) -> QuantumCircuit:
        """Create a new quantum circuit"""
        circuit = QuantumCircuit(num_qubits, name)
        self.quantum_circuits[name] = circuit
        return circuit
    
    def execute_circuit(self, name: str, simulator_type: str = "statevector") -> Dict:
        """Execute a quantum circuit"""
        if name not in self.quantum_circuits:
            raise ValueError(f"Circuit '{name}' not found")
        
        circuit = self.quantum_circuits[name]
        simulator = QuantumSimulator(circuit.num_qubits)
        
        # Execute the circuit
        final_state = simulator.execute_circuit(circuit)
        
        # Get measurement results
        measurements = simulator.measure_all(shots=1000)
        
        return {
            "circuit": name,
            "num_qubits": circuit.num_qubits,
            "state_vector": dict(final_state.amplitudes),
            "measurements": measurements,
            "qasm": circuit.to_qasm()
        }
    
    def run_algorithm(self, algorithm: str, **params) -> Dict:
        """Run a pre-built quantum algorithm"""
        if algorithm == "deutsch_jozsa":
            circuit = QuantumAlgorithms.deutsch_jozsa(
                params.get("f_type", "balanced"),
                params.get("num_qubits", 2)
            )
        elif algorithm == "grover":
            circuit = QuantumAlgorithms.grover_search(
                params.get("num_qubits", 2),
                params.get("target_state", 3)
            )
        elif algorithm == "qft":
            circuit = QuantumAlgorithms.quantum_fourier_transform(
                params.get("num_qubits", 3)
            )
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")
        
        simulator = QuantumSimulator(circuit.num_qubits)
        final_state = simulator.execute_circuit(circuit)
        measurements = simulator.measure_all(shots=1000)
        
        return {
            "algorithm": algorithm,
            "circuit": circuit.name,
            "num_qubits": circuit.num_qubits,
            "state_vector": dict(final_state.amplitudes),
            "measurements": measurements,
            "qasm": circuit.to_qasm()
        }

# Example usage and testing
def demo_quantum_programming():
    """Demonstrate quantum programming capabilities"""
    print("=== NexusLang Quantum Programming Demo ===")
    
    # Create quantum language instance
    qlang = QuantumLanguage()
    
    # Create a simple Bell state circuit
    print("\n🔬 Creating Bell State Circuit...")
    bell_circuit = qlang.create_circuit("bell_state", 2)
    bell_circuit.h(0)  # Hadamard on first qubit
    bell_circuit.cx(0, 1)  # CNOT with control=0, target=1
    
    # Execute the circuit
    print("⚡ Executing Bell State Circuit...")
    result = qlang.execute_circuit("bell_state")
    
    print(f"  Circuit: {result['circuit']}")
    print(f"  Qubits: {result['num_qubits']}")
    print(f"  Measurements: {result['measurements']}")
    print(f"  QASM:\n{result['qasm']}")
    
    # Run Deutsch-Jozsa algorithm
    print("\n🔍 Running Deutsch-Jozsa Algorithm...")
    dj_result = qlang.run_algorithm("deutsch_jozsa", f_type="balanced", num_qubits=2)
    
    print(f"  Algorithm: {dj_result['algorithm']}")
    print(f"  Circuit: {dj_result['circuit']}")
    print(f"  Qubits: {dj_result['num_qubits']}")
    print(f"  Measurements: {dj_result['measurements']}")
    
    # Run Grover's search
    print("\n🔎 Running Grover's Search Algorithm...")
    grover_result = qlang.run_algorithm("grover", num_qubits=3, target_state=5)
    
    print(f"  Algorithm: {grover_result['algorithm']}")
    print(f"  Circuit: {grover_result['circuit']}")
    print(f"  Qubits: {grover_result['num_qubits']}")
    print(f"  Measurements: {grover_result['measurements']}")
    
    print("\n✅ Quantum programming demo completed successfully!")

if __name__ == "__main__":
    demo_quantum_programming()