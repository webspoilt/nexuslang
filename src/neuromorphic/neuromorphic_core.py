#!/usr/bin/env python3
"""
NexusLang Neuromorphic Computing Module
Language-level neuromorphic programming constructs and chip interfaces
"""
from typing import List, Dict, Optional, Union, Tuple, Any, Callable
from enum import Enum, auto
import math
import random
import json
import time
from dataclasses import dataclass, field
import numpy as np

class NeuromorphicChip(Enum):
    """Supported neuromorphic chips"""
    LOIHI = "loihi"           # Intel Loihi
    TRUENORTH = "truenorth"   # IBM TrueNorth
    AKIDA = "akida"           # BrainChip Akida
    SPIKING = "spiking"       # Generic spiking neural network

class SpikeType(Enum):
    """Spike types in neuromorphic computation"""
    EXCITATORY = auto()       # Excitatory spike (+1)
    INHIBITORY = auto()       # Inhibitory spike (-1)
    NO_SPIKE = auto()         # No spike (0)

class NeuronType(Enum):
    """Neuron types"""
    LIF = auto()              # Leaky Integrate-and-Fire
    IZH = auto()              # Izhikevich
    LIF_EXC = auto()          # Excitatory LIF
    LIF_INH = auto()          # Inhibitory LIF

@dataclass
class NeuronState:
    """Neuromorphic neuron state"""
    membrane_potential: float = 0.0
    spike_history: List[float] = field(default_factory=list)
    refractory_time: int = 0
    firing_rate: float = 0.0

@dataclass
class Synapse:
    """Synaptic connection"""
    source_neuron: int
    target_neuron: int
    weight: float
    delay: float = 1.0  # Synaptic delay in time steps
    plasticity_enabled: bool = True
    last_update: float = 0.0

class NeuromorphicNeuron:
    """Individual neuromorphic neuron model"""
    
    def __init__(self, neuron_id: int, neuron_type: NeuronType, params: Optional[Dict] = None):
        self.neuron_id = neuron_id
        self.neuron_type = neuron_type
        self.params = params or {}
        self.state = NeuronState()
        
        # Default parameters
        self.threshold = self.params.get('threshold', 1.0)
        self.rest_potential = self.params.get('rest_potential', 0.0)
        self.reset_potential = self.params.get('reset_potential', 0.0)
        self.leak_rate = self.params.get('leak_rate', 0.1)
        self.refrac_period = self.params.get('refrac_period', 3)
        
    def update(self, input_current: float, dt: float = 1.0) -> SpikeType:
        """Update neuron state based on input"""
        self.state.refractory_time = max(0, self.state.refractory_time - 1)
        
        if self.state.refractory_time > 0:
            # In refractory period
            self.state.membrane_potential = self.reset_potential
            return SpikeType.NO_SPIKE
        
        if self.neuron_type == NeuronType.LIF:
            return self._update_lif(input_current, dt)
        elif self.neuron_type == NeuronType.IZH:
            return self._update_izh(input_current, dt)
        else:
            return self._update_lif(input_current, dt)
    
    def _update_lif(self, input_current: float, dt: float) -> SpikeType:
        """Update Leaky Integrate-and-Fire neuron"""
        # Leaky integration
        self.state.membrane_potential += (input_current * dt) - (self.state.membrane_potential - self.rest_potential) * self.leak_rate * dt
        
        # Check for spike
        if self.state.membrane_potential >= self.threshold:
            self.state.membrane_potential = self.reset_potential
            self.state.refractory_time = self.refrac_period
            self.state.spike_history.append(1.0)
            return SpikeType.EXCITATORY if self.neuron_type == NeuronType.LIF_EXC else SpikeType.INHIBITORY
        
        self.state.spike_history.append(0.0)
        return SpikeType.NO_SPIKE
    
    def _update_izh(self, input_current: float, dt: float) -> SpikeType:
        """Update Izhikevich neuron (simplified)"""
        a = self.params.get('a', 0.02)
        b = self.params.get('b', 0.2)
        c = self.params.get('c', -65)
        d = self.params.get('d', 8)
        
        v = self.state.membrane_potential
        u = getattr(self.state, 'recovery', -14.0)
        
        # Izhikevich equations (simplified)
        dv = 0.04 * v * v + 5 * v + 140 - u + input_current
        du = a * (b * v - u)
        
        v += dv * dt
        u += du * dt
        
        self.state.membrane_potential = v
        setattr(self.state, 'recovery', u)
        
        if v >= 30:
            self.state.spike_history.append(1.0)
            v = c
            u += d
            return SpikeType.EXCITATORY
        
        self.state.spike_history.append(0.0)
        return SpikeType.NO_SPIKE

class NeuromorphicNetwork:
    """Neuromorphic neural network"""
    
    def __init__(self, chip_type: NeuromorphicChip, num_neurons: int, topology: str = "random"):
        self.chip_type = chip_type
        self.num_neurons = num_neurons
        self.neurons: List[NeuromorphicNeuron] = []
        self.synapses: List[Synapse] = []
        self.topology = topology
        self.time_step = 0
        self.spike_patterns: Dict[int, List[SpikeType]] = {}
        
        # Initialize neurons
        self._initialize_neurons()
        
        # Initialize synaptic connections
        if topology == "random":
            self._create_random_connections()
        elif topology == "layered":
            self._create_layered_connections()
        elif topology == "small_world":
            self._create_small_world_connections()
        elif topology == "scale_free":
            self._create_scale_free_connections()
    
    def _initialize_neurons(self):
        """Initialize neurons based on chip type"""
        if self.chip_type == NeuromorphicChip.LOIHI:
            # Intel Loihi-like neuron parameters
            for i in range(self.num_neurons):
                neuron_type = NeuronType.LIF if i % 2 == 0 else NeuronType.LIF_EXC
                params = {
                    'threshold': 0.5,
                    'rest_potential': -0.065,
                    'reset_potential': -0.065,
                    'leak_rate': 0.1,
                    'refrac_period': 3
                }
                neuron = NeuromorphicNeuron(i, neuron_type, params)
                self.neurons.append(neuron)
        
        elif self.chip_type == NeuromorphicChip.TRUENORTH:
            # IBM TrueNorth-like neuron parameters
            for i in range(self.num_neurons):
                neuron_type = NeuronType.LIF_EXC if i < self.num_neurons * 0.8 else NeuronType.LIF_INH
                params = {
                    'threshold': 1.0,
                    'rest_potential': 0.0,
                    'reset_potential': 0.0,
                    'leak_rate': 0.05,
                    'refrac_period': 1
                }
                neuron = NeuromorphicNeuron(i, neuron_type, params)
                self.neurons.append(neuron)
        
        else:
            # Default LIF neurons
            for i in range(self.num_neurons):
                neuron_type = NeuronType.LIF_EXC if i < self.num_neurons * 0.7 else NeuronType.LIF_INH
                params = {
                    'threshold': 1.0,
                    'rest_potential': 0.0,
                    'reset_potential': 0.0,
                    'leak_rate': 0.1,
                    'refrac_period': 2
                }
                neuron = NeuromorphicNeuron(i, neuron_type, params)
                self.neurons.append(neuron)
    
    def _create_random_connections(self):
        """Create random synaptic connections"""
        connection_prob = 0.1
        for i in range(self.num_neurons):
            for j in range(self.num_neurons):
                if i != j and random.random() < connection_prob:
                    weight = random.uniform(-1.0, 1.0)
                    delay = random.uniform(1.0, 5.0)
                    synapse = Synapse(i, j, weight, delay)
                    self.synapses.append(synapse)
    
    def _create_layered_connections(self):
        """Create layered network connections"""
        layer_size = self.num_neurons // 3
        for layer in range(3):
            start = layer * layer_size
            end = start + layer_size
            
            if layer < 2:  # Not the last layer
                next_start = (layer + 1) * layer_size
                next_end = next_start + layer_size
                
                for i in range(start, end):
                    for j in range(next_start, next_end):
                        if random.random() < 0.3:  # 30% connection probability
                            weight = random.uniform(-0.5, 0.5)
                            synapse = Synapse(i, j, weight, 1.0)
                            self.synapses.append(synapse)
    
    def _create_small_world_connections(self):
        """Create small-world network connections"""
        # Start with regular ring lattice
        k = 4  # Each neuron connects to k nearest neighbors
        for i in range(self.num_neurons):
            for j in range(1, k + 1):
                target = (i + j) % self.num_neurons
                weight = random.uniform(-0.3, 0.3)
                synapse = Synapse(i, target, weight, 1.0)
                self.synapses.append(synapse)
        
        # Add random shortcuts
        for i in range(self.num_neurons):
            for j in range(self.num_neurons):
                if i != j and random.random() < 0.05:  # 5% shortcut probability
                    weight = random.uniform(-0.5, 0.5)
                    synapse = Synapse(i, j, weight, random.uniform(1.0, 3.0))
                    self.synapses.append(synapse)
    
    def _create_scale_free_connections(self):
        """Create scale-free network connections"""
        # Use preferential attachment
        targets = list(range(min(2, self.num_neurons)))
        
        for i in range(len(targets), self.num_neurons):
            # Preferential attachment based on existing connections
            connections = [0] * i
            for synapse in self.synapses:
                if synapse.target_neuron < i:
                    connections[synapse.target_neuron] += 1
            
            # Select target based on preferential attachment
            if sum(connections) > 0:
                probabilities = [c / sum(connections) for c in connections]
                target = np.random.choice(i, p=probabilities)
            else:
                target = random.randint(0, i - 1)
            
            targets.append(target)
            weight = random.uniform(-0.4, 0.4)
            synapse = Synapse(i, target, weight, 1.0)
            self.synapses.append(synapse)
    
    def step(self, external_input: List[float]) -> List[SpikeType]:
        """Execute one simulation step"""
        if len(external_input) != self.num_neurons:
            raise ValueError(f"External input size {len(external_input)} != {self.num_neurons} neurons")
        
        # Calculate synaptic inputs
        synaptic_input = [0.0] * self.num_neurons
        
        # Process previous spikes
        for synapse in self.synapses:
            if synapse.source_neuron < len(self.spike_patterns) and self.spike_patterns:
                if synapse.source_neuron in self.spike_patterns and len(self.spike_patterns[synapse.source_neuron]) > 0:
                    last_spike = self.spike_patterns[synapse.source_neuron][-1]
                    if last_spike != SpikeType.NO_SPIKE:
                        synaptic_input[synapse.target_neuron] += synapse.weight
        
        # Add external input
        total_input = [external_input[i] + synaptic_input[i] for i in range(self.num_neurons)]
        
        # Update all neurons
        spike_outputs = []
        for i, neuron in enumerate(self.neurons):
            spike = neuron.update(total_input[i])
            spike_outputs.append(spike)
        
        # Store spike pattern
        self.spike_patterns[self.time_step] = spike_outputs
        self.time_step += 1
        
        return spike_outputs
    
    def get_firing_rates(self, window: int = 100) -> List[float]:
        """Calculate firing rates for all neurons"""
        firing_rates = []
        for neuron in self.neurons:
            if len(neuron.state.spike_history) >= window:
                recent_spikes = neuron.state.spike_history[-window:]
                firing_rate = sum(recent_spikes) / window
                firing_rates.append(firing_rate)
            else:
                firing_rates.append(0.0)
        return firing_rates
    
    def get_network_activity(self) -> float:
        """Get overall network activity level"""
        firing_rates = self.get_firing_rates()
        return sum(firing_rates) / len(firing_rates) if firing_rates else 0.0

class NeuromorphicRuntime:
    """Main neuromorphic computing runtime"""
    
    def __init__(self, chip_type: NeuromorphicChip = NeuromorphicChip.LOIHI):
        self.chip_type = chip_type
        self.networks: Dict[str, NeuromorphicNetwork] = {}
        self.chip_specs = self._get_chip_specifications()
    
    def _get_chip_specifications(self) -> Dict[NeuromorphicChip, Dict]:
        """Get chip-specific specifications"""
        return {
            NeuromorphicChip.LOIHI: {
                "neurons": 131072,
                "synapses": 130000000,
                "power": "low power (~100mW)",
                "supports_learn": True,
                "supports_online": True,
                "max_firing_rate": 1000
            },
            NeuromorphicChip.TRUENORTH: {
                "neurons": 1000000,
                "synapses": 256000000,
                "power": "very low power (~70mW)",
                "supports_learn": False,
                "supports_online": False,
                "max_firing_rate": 200
            },
            NeuromorphicChip.AKIDA: {
                "neurons": 1000000,
                "synapses": 40000000,
                "power": "ultra low power (~10mW)",
                "supports_learn": True,
                "supports_online": True,
                "max_firing_rate": 10000
            },
            NeuromorphicChip.SPIKING: {
                "neurons": 10000,
                "synapses": 1000000,
                "power": "software simulated",
                "supports_learn": True,
                "supports_online": True,
                "max_firing_rate": 1000
            }
        }
    
    def create_network(self, network_name: str, num_neurons: int, topology: str = "random") -> NeuromorphicNetwork:
        """Create a new neuromorphic network"""
        network = NeuromorphicNetwork(self.chip_type, num_neurons, topology)
        self.networks[network_name] = network
        return network
    
    def simulate_input(self, network_name: str, input_pattern: List[float], 
                      steps: int = 100, external_input: Optional[List[float]] = None) -> Dict:
        """Simulate input pattern through network"""
        if network_name not in self.networks:
            raise ValueError(f"Network '{network_name}' not found")
        
        network = self.networks[network_name]
        results = {
            "network": network_name,
            "chip_type": self.chip_type.value,
            "num_neurons": network.num_neurons,
            "spike_patterns": {},
            "firing_rates": [],
            "activity_levels": []
        }
        
        for step in range(steps):
            # Use input pattern as input
            spike_output = network.step(input_pattern)
            results["spike_patterns"][step] = [spike.value for spike in spike_output]
            
            # Record firing rates periodically
            if step % 10 == 0:
                firing_rates = network.get_firing_rates()
                activity = network.get_network_activity()
                results["firing_rates"].append(firing_rates)
                results["activity_levels"].append(activity)
        
        return results
    
    def benchmark_chip(self) -> Dict:
        """Benchmark neuromorphic chip performance"""
        print(f"🧠 Benchmarking {self.chip_type.value} chip...")
        
        specs = self.chip_specs[self.chip_type]
        start_time = time.time()
        
        # Create test network
        test_network = self.create_network("benchmark", min(1000, specs["neurons"] // 10))
        
        # Generate random input pattern
        input_pattern = [random.uniform(-1.0, 1.0) for _ in range(test_network.num_neurons)]
        
        # Run simulation
        results = self.simulate_input("benchmark", input_pattern, steps=100)
        
        end_time = time.time()
        simulation_time = end_time - start_time
        
        # Calculate performance metrics
        total_spikes = sum(len(spikes) for spikes in results["spike_patterns"].values() if spikes)
        avg_activity = np.mean(results["activity_levels"]) if results["activity_levels"] else 0.0
        max_activity = max(results["activity_levels"]) if results["activity_levels"] else 0.0
        
        return {
            "chip": self.chip_type.value,
            "simulation_time": simulation_time,
            "total_neurons": test_network.num_neurons,
            "total_spikes": total_spikes,
            "avg_activity": avg_activity,
            "max_activity": max_activity,
            "spikes_per_second": total_spikes / simulation_time if simulation_time > 0 else 0,
            "specs": specs
        }

# Neuromorphic Algorithm Library
class NeuromorphicAlgorithms:
    """Pre-built neuromorphic algorithms"""
    
    @staticmethod
    def pattern_generator(network: NeuromorphicNetwork, pattern: List[float], 
                         steps: int = 50) -> Dict:
        """Generate stable spiking pattern"""
        spike_sequence = []
        activity_levels = []
        
        for step in range(steps):
            spikes = network.step(pattern)
            spike_sequence.append([spike.value for spike in spikes])
            
            if step % 10 == 0:
                activity = network.get_network_activity()
                activity_levels.append(activity)
        
        return {
            "pattern": pattern,
            "spike_sequence": spike_sequence,
            "activity_levels": activity_levels,
            "stabilized": len(set(str(seq) for seq in spike_sequence[-10:])) <= 2
        }
    
    @staticmethod
    def signal_processor(network: NeuromorphicNetwork, signal: List[float]) -> Dict:
        """Process input signal through neuromorphic network"""
        processed_signal = []
        spike_patterns = []
        
        for i in range(0, len(signal), network.num_neurons):
            # Process signal chunk
            chunk = signal[i:i + network.num_neurons]
            if len(chunk) < network.num_neurons:
                chunk.extend([0.0] * (network.num_neurons - len(chunk)))
            
            spikes = network.step(chunk)
            spike_patterns.append([spike.value for spike in spikes])
            
            # Convert spikes back to signal (simplified)
            avg_activity = sum(1 for spike in spikes if spike != SpikeType.NO_SPIKE) / len(spikes)
            processed_signal.append(avg_activity)
        
        return {
            "input_length": len(signal),
            "processed_signal": processed_signal,
            "spike_patterns": spike_patterns,
            "compression_ratio": len(processed_signal) / len(signal) if signal else 1.0
        }
    
    @staticmethod
    def classifier(network: NeuromorphicNetwork, patterns: List[List[float]], 
                  labels: List[int], test_pattern: List[float]) -> Dict:
        """Classify pattern using spike-based pattern matching"""
        # Generate training patterns
        training_responses = []
        for pattern in patterns:
            response = NeuromorphicAlgorithms.pattern_generator(network, pattern, steps=20)
            training_responses.append(response["spike_sequence"][-5:])  # Last 5 steps
        
        # Generate test response
        test_response = NeuromorphicAlgorithms.pattern_generator(network, test_pattern, steps=20)
        test_sequence = test_response["spike_sequence"][-5:]
        
        # Simple pattern matching (Euclidean distance in spike space)
        distances = []
        for i, response in enumerate(training_responses):
            distance = 0
            for j in range(min(len(response), len(test_sequence))):
                for k in range(len(response[j])):
                    distance += (response[j][k] - test_sequence[j][k]) ** 2
            distances.append(math.sqrt(distance))
        
        # Find best match
        best_match_idx = distances.index(min(distances))
        predicted_label = labels[best_match_idx] if best_match_idx < len(labels) else 0
        
        return {
            "predicted_label": predicted_label,
            "confidence": 1.0 / (1.0 + distances[best_match_idx]),
            "distances": distances,
            "all_labels": labels,
            "best_match_idx": best_match_idx
        }

# Example usage and testing
def demo_neuromorphic_computing():
    """Demonstrate neuromorphic computing capabilities"""
    print("=== NexusLang Neuromorphic Computing Demo ===")
    
    # Test different chip types
    chip_types = [NeuromorphicChip.LOIHI, NeuromorphicChip.TRUENORTH, NeuromorphicChip.AKIDA]
    
    for chip_type in chip_types:
        print(f"\n🧠 Testing {chip_type.value} neuromorphic chip...")
        
        # Create neuromorphic runtime
        runtime = NeuromorphicRuntime(chip_type)
        
        # Benchmark the chip
        benchmark = runtime.benchmark_chip()
        
        print(f"  Simulation time: {benchmark['simulation_time']:.3f}s")
        print(f"  Neurons: {benchmark['total_neurons']}")
        print(f"  Total spikes: {benchmark['total_spikes']}")
        print(f"  Avg activity: {benchmark['avg_activity']:.3f}")
        print(f"  Spikes/sec: {benchmark['spikes_per_second']:.1f}")
        
        # Test pattern generation
        network = runtime.create_network("test_network", 100, "layered")
        pattern = [0.5 if i < 50 else -0.3 for i in range(100)]
        
        pattern_result = NeuromorphicAlgorithms.pattern_generator(network, pattern, steps=30)
        print(f"  Pattern stabilized: {pattern_result['stabilized']}")
        print(f"  Final activity level: {pattern_result['activity_levels'][-1]:.3f}")
    
    # Test classification
    print(f"\n🔍 Testing Pattern Classification...")
    runtime = NeuromorphicRuntime(NeuromorphicChip.SPIKING)
    network = runtime.create_network("classifier", 50, "small_world")
    
    # Create training patterns
    patterns = [
        [1.0 if i < 25 else 0.0 for i in range(50)],  # Pattern A
        [0.0 if i < 25 else 1.0 for i in range(50)],  # Pattern B
        [1.0 if i % 2 == 0 else 0.0 for i in range(50)]  # Pattern C
    ]
    labels = [0, 1, 2]  # Pattern A, B, C
    
    # Test with noisy pattern
    test_pattern = [0.9 if i < 25 else 0.1 for i in range(50)]
    
    classification = NeuromorphicAlgorithms.classifier(network, patterns, labels, test_pattern)
    print(f"  Predicted label: {classification['predicted_label']}")
    print(f"  Confidence: {classification['confidence']:.3f}")
    
    print("\n✅ Neuromorphic computing demo completed successfully!")

if __name__ == "__main__":
    demo_neuromorphic_computing()