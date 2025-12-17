#!/usr/bin/env python3
"""
NexusLang Auto-Documentation Generator
Transform NexusLang source code with annotations into comprehensive developer documentation

Author: zeroday
Date: November 7, 2025
"""

import os
import re
import json
import inspect
import ast
from pathlib import Path
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import markdown
from datetime import datetime
import jinja2
import shutil


class AnnotationType(Enum):
    """Types of documentation annotations"""
    FUNCTION = "function"
    CLASS = "class"
    PARAMETER = "parameter"
    RETURN = "return"
    EXAMPLE = "example"
    SEE_ALSO = "see_also"
    TODO = "todo"
    NOTE = "note"
    WARNING = "warning"
    DEPRECATED = "deprecated"
    COMPLEXITY = "complexity"
    PERFORMANCE = "performance"
    QUANTUM = "quantum"
    NEUROMORPHIC = "neuromorphic"


@dataclass
class DocAnnotation:
    """Documentation annotation"""
    type: AnnotationType
    content: str
    line_number: int
    start_pos: int
    end_pos: int
    metadata: Dict[str, Any] = None


@dataclass
class FunctionDoc:
    """Function documentation"""
    name: str
    description: str
    parameters: List[Dict[str, str]]
    returns: str
    examples: List[str]
    complexity: str = ""
    performance: str = ""
    notes: List[str] = []
    warnings: List[str] = []
    deprecated: bool = False
    deprecation_reason: str = ""
    see_also: List[str] = []
    line_number: int = 0
    quantum_info: Dict[str, Any] = None
    neuromorphic_info: Dict[str, Any] = None


@dataclass
class ClassDoc:
    """Class documentation"""
    name: str
    description: str
    methods: List[FunctionDoc]
    attributes: List[Dict[str, str]]
    inheritance: List[str]
    examples: List[str]
    notes: List[str] = []
    line_number: int = 0


@dataclass
class ModuleDoc:
    """Module documentation"""
    name: str
    description: str
    functions: List[FunctionDoc]
    classes: List[ClassDoc]
    constants: List[Dict[str, str]]
    imports: List[str]
    examples: List[str]
    quantum_features: List[str] = []
    neuromorphic_features: List[str] = []
    ai_features: List[str] = []


@dataclass
class DocProject:
    """Documentation project structure"""
    modules: List[ModuleDoc]
    main_module: str
    output_dir: str
    config: Dict[str, Any]


class AnnotationParser:
    """Parse NexusLang source code for documentation annotations"""
    
    def __init__(self):
        self.annotation_patterns = {
            AnnotationType.FUNCTION: r'//\s*@function\s+(.+?)(?=\n|$)',
            AnnotationType.CLASS: r'//\s*@class\s+(.+?)(?=\n|$)',
            AnnotationType.PARAMETER: r'//\s*@param\s+(\w+)\s+(.+?)(?=\n|$)',
            AnnotationType.RETURN: r'//\s*@return\s+(.+?)(?=\n|$)',
            AnnotationType.EXAMPLE: r'//\s*@example\s*(.+?)(?=\n|$)',
            AnnotationType.SEE_ALSO: r'//\s*@see\s+(.+?)(?=\n|$)',
            AnnotationType.TODO: r'//\s*@todo\s+(.+?)(?=\n|$)',
            AnnotationType.NOTE: r'//\s*@note\s+(.+?)(?=\n|$)',
            AnnotationType.WARNING: r'//\s*@warning\s+(.+?)(?=\n|$)',
            AnnotationType.DEPRECATED: r'//\s*@deprecated\s*(.+?)(?=\n|$)',
            AnnotationType.COMPLEXITY: r'//\s*@complexity\s+(.+?)(?=\n|$)',
            AnnotationType.PERFORMANCE: r'//\s*@performance\s+(.+?)(?=\n|$)',
            AnnotationType.QUANTUM: r'//\s*@quantum\s*(.+?)(?=\n|$)',
            AnnotationType.NEUROMORPHIC: r'//\s*@neuromorphic\s*(.+?)(?=\n|$)',
        }
    
    def parse_file(self, file_path: str) -> List[DocAnnotation]:
        """Parse a NexusLang file for annotations"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return self.parse_content(content, file_path)
        except Exception as e:
            print(f"Error parsing file {file_path}: {e}")
            return []
    
    def parse_content(self, content: str, file_path: str = "") -> List[DocAnnotation]:
        """Parse NexusLang content for annotations"""
        annotations = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for ann_type, pattern in self.annotation_patterns.items():
                matches = re.finditer(pattern, line, re.MULTILINE | re.DOTALL)
                for match in matches:
                    annotation = DocAnnotation(
                        type=ann_type,
                        content=match.group(1).strip(),
                        line_number=line_num,
                        start_pos=match.start(),
                        end_pos=match.end(),
                        metadata={"file": file_path, "match": match.group(0)}
                    )
                    annotations.append(annotation)
        
        return annotations
    
    def extract_code_elements(self, content: str) -> Dict[str, List[Dict[str, Any]]]:
        """Extract functions, classes, and other code elements"""
        elements = {
            "functions": [],
            "classes": [],
            "variables": [],
            "constants": []
        }
        
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Function definitions
            if re.match(r'function\s+\w+\s*\(', line_stripped):
                match = re.search(r'function\s+(\w+)', line_stripped)
                if match:
                    elements["functions"].append({
                        "name": match.group(1),
                        "line_number": line_num,
                        "content": line_stripped
                    })
            
            # Class definitions
            elif re.match(r'class\s+\w+', line_stripped):
                match = re.search(r'class\s+(\w+)', line_stripped)
                if match:
                    elements["classes"].append({
                        "name": match.group(1),
                        "line_number": line_num,
                        "content": line_stripped
                    })
            
            # Variable declarations
            elif re.match(r'(var|let|const)\s+\w+', line_stripped):
                match = re.search(r'(var|let|const)\s+(\w+)', line_stripped)
                if match:
                    elements["variables"].append({
                        "name": match.group(2),
                        "type": match.group(1),
                        "line_number": line_num,
                        "content": line_stripped
                    })


class DocumentationGenerator:
    """Generate comprehensive documentation from parsed code"""
    
    def __init__(self, output_dir: str = "docs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.annotation_parser = AnnotationParser()
        
        # Initialize Jinja2 environment for templates
        self.jinja_env = jinja2.Environment(
            loader=jinja2.DictLoader({
                'index.html': self._get_index_template(),
                'module.html': self._get_module_template(),
                'function.html': self._get_function_template(),
                'class.html': self._get_class_template(),
                'api.html': self._get_api_template(),
                'tutorial.html': self._get_tutorial_template(),
                'guide.html': self._get_guide_template(),
            }),
            autoescape=jinja2.select_autoescape(['html', 'xml'])
        )
    
    def generate_project_docs(self, source_files: List[str], 
                            project_name: str = "NexusLang Project",
                            main_module: str = "main") -> DocProject:
        """Generate complete documentation for a project"""
        
        # Parse all source files
        modules = []
        all_annotations = []
        
        for file_path in source_files:
            annotations = self.annotation_parser.parse_file(file_path)
            all_annotations.extend(annotations)
            
            module_doc = self._generate_module_doc(file_path, annotations)
            modules.append(module_doc)
        
        # Create project structure
        project = DocProject(
            modules=modules,
            main_module=main_module,
            output_dir=str(self.output_dir),
            config={
                "project_name": project_name,
                "version": "1.0.0",
                "generated_at": datetime.now().isoformat()
            }
        )
        
        # Generate documentation files
        self._generate_index_page(project)
        self._generate_module_pages(project)
        self._generate_api_reference(project)
        self._generate_tutorials(project)
        self._generate_guides(project)
        self._generate_readme(project)
        
        return project
    
    def _generate_module_doc(self, file_path: str, annotations: List[DocAnnotation]) -> ModuleDoc:
        """Generate documentation for a single module"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except:
            content = ""
        
        # Extract code elements
        elements = self.annotation_parser.extract_code_elements(content)
        
        # Generate function docs
        functions = []
        for func_elem in elements["functions"]:
            func_annotations = self._get_annotations_for_element(annotations, func_elem["line_number"])
            func_doc = self._generate_function_doc(func_elem, func_annotations)
            functions.append(func_doc)
        
        # Generate class docs
        classes = []
        for class_elem in elements["classes"]:
            class_annotations = self._get_annotations_for_element(annotations, class_elem["line_number"])
            class_doc = self._generate_class_doc(class_elem, class_annotations)
            classes.append(class_doc)
        
        # Get quantum and neuromorphic features
        quantum_features = self._extract_features(annotations, AnnotationType.QUANTUM)
        neuromorphic_features = self._extract_features(annotations, AnnotationType.NEUROMORPHIC)
        
        return ModuleDoc(
            name=Path(file_path).stem,
            description=self._get_module_description(annotations),
            functions=functions,
            classes=classes,
            constants=[],
            imports=[],
            examples=self._extract_examples(annotations),
            quantum_features=quantum_features,
            neuromorphic_features=neuromorphic_features
        )
    
    def _generate_function_doc(self, func_elem: Dict[str, Any], 
                              annotations: List[DocAnnotation]) -> FunctionDoc:
        """Generate function documentation"""
        
        # Extract documentation from annotations
        description = self._get_annotation_content(annotations, AnnotationType.FUNCTION, "")
        parameters = []
        returns = self._get_annotation_content(annotations, AnnotationType.RETURN, "")
        examples = self._extract_examples(annotations)
        complexity = self._get_annotation_content(annotations, AnnotationType.COMPLEXITY, "")
        performance = self._get_annotation_content(annotations, AnnotationType.PERFORMANCE, "")
        notes = self._extract_by_type(annotations, AnnotationType.NOTE)
        warnings = self._extract_by_type(annotations, AnnotationType.WARNING)
        deprecated = any(a.type == AnnotationType.DEPRECATED for a in annotations)
        deprecation_reason = self._get_annotation_content(annotations, AnnotationType.DEPRECATED, "")
        see_also = self._extract_by_type(annotations, AnnotationType.SEE_ALSO)
        
        # Extract parameters from @param annotations
        for ann in annotations:
            if ann.type == AnnotationType.PARAMETER:
                param_match = re.match(r'(\w+)\s+(.+)', ann.content)
                if param_match:
                    parameters.append({
                        "name": param_match.group(1),
                        "description": param_match.group(2)
                    })
        
        # Extract quantum info
        quantum_info = None
        quantum_ann = self._get_annotation_content(annotations, AnnotationType.QUANTUM, "")
        if quantum_ann:
            quantum_info = {"description": quantum_ann}
        
        # Extract neuromorphic info
        neuromorphic_info = None
        neuromorphic_ann = self._get_annotation_content(annotations, AnnotationType.NEUROMORPHIC, "")
        if neuromorphic_ann:
            neuromorphic_info = {"description": neuromorphic_ann}
        
        return FunctionDoc(
            name=func_elem["name"],
            description=description,
            parameters=parameters,
            returns=returns,
            examples=examples,
            complexity=complexity,
            performance=performance,
            notes=notes,
            warnings=warnings,
            deprecated=deprecated,
            deprecation_reason=deprecation_reason,
            see_also=see_also,
            line_number=func_elem["line_number"],
            quantum_info=quantum_info,
            neuromorphic_info=neuromorphic_info
        )
    
    def _generate_class_doc(self, class_elem: Dict[str, Any], 
                          annotations: List[DocAnnotation]) -> ClassDoc:
        """Generate class documentation"""
        
        description = self._get_annotation_content(annotations, AnnotationType.CLASS, "")
        examples = self._extract_examples(annotations)
        notes = self._extract_by_type(annotations, AnnotationType.NOTE)
        
        return ClassDoc(
            name=class_elem["name"],
            description=description,
            methods=[],  # Would be populated with method documentation
            attributes=[],  # Would be populated with attribute documentation
            inheritance=[],  # Would be populated with inheritance info
            examples=examples,
            notes=notes,
            line_number=class_elem["line_number"]
        )
    
    def _get_annotations_for_element(self, annotations: List[DocAnnotation], 
                                   element_line: int) -> List[DocAnnotation]:
        """Get annotations for a specific code element"""
        # Get annotations before or at the element line
        relevant_annotations = []
        for ann in annotations:
            if ann.line_number <= element_line:
                relevant_annotations.append(ann)
        
        return relevant_annotations
    
    def _extract_features(self, annotations: List[DocAnnotation], 
                        feature_type: AnnotationType) -> List[str]:
        """Extract features of a specific type"""
        return [ann.content for ann in annotations if ann.type == feature_type]
    
    def _get_module_description(self, annotations: List[DocAnnotation]) -> str:
        """Get module description from annotations"""
        # Look for a function or class annotation that could serve as module description
        for ann in annotations:
            if ann.type in [AnnotationType.FUNCTION, AnnotationType.CLASS]:
                return ann.content
        return f"Module documentation for {self.name}"
    
    def _extract_examples(self, annotations: List[DocAnnotation]) -> List[str]:
        """Extract code examples from annotations"""
        examples = []
        for ann in annotations:
            if ann.type == AnnotationType.EXAMPLE:
                examples.append(ann.content)
        return examples
    
    def _get_annotation_content(self, annotations: List[DocAnnotation], 
                               ann_type: AnnotationType, default: str = "") -> str:
        """Get content of first annotation of specified type"""
        for ann in annotations:
            if ann.type == ann_type:
                return ann.content
        return default
    
    def _extract_by_type(self, annotations: List[DocAnnotation], 
                        ann_type: AnnotationType) -> List[str]:
        """Extract all content of annotations of specified type"""
        return [ann.content for ann in annotations if ann.type == ann_type]
    
    def _generate_index_page(self, project: DocProject):
        """Generate main index page"""
        template = self.jinja_env.get_template('index.html')
        
        # Count features
        total_functions = sum(len(m.functions) for m in project.modules)
        total_classes = sum(len(m.classes) for m in project.modules)
        quantum_features = sum(len(m.quantum_features) for m in project.modules)
        neuromorphic_features = sum(len(m.neuromorphic_features) for m in project.modules)
        
        content = template.render(
            project_name=project.config["project_name"],
            project=project,
            stats={
                "total_modules": len(project.modules),
                "total_functions": total_functions,
                "total_classes": total_classes,
                "quantum_features": quantum_features,
                "neuromorphic_features": neuromorphic_features
            },
            generated_at=project.config["generated_at"]
        )
        
        with open(self.output_dir / "index.html", 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _generate_module_pages(self, project: DocProject):
        """Generate individual module pages"""
        module_dir = self.output_dir / "modules"
        module_dir.mkdir(exist_ok=True)
        
        for module in project.modules:
            template = self.jinja_env.get_template('module.html')
            content = template.render(
                project=project,
                module=module
            )
            
            with open(module_dir / f"{module.name}.html", 'w', encoding='utf-8') as f:
                f.write(content)
    
    def _generate_api_reference(self, project: DocProject):
        """Generate API reference documentation"""
        template = self.jinja_env.get_template('api.html')
        
        # Flatten all functions and classes
        all_functions = []
        all_classes = []
        
        for module in project.modules:
            for func in module.functions:
                func.module = module.name
                all_functions.append(func)
            
            for cls in module.classes:
                cls.module = module.name
                all_classes.append(cls)
        
        content = template.render(
            project=project,
            functions=all_functions,
            classes=all_classes
        )
        
        with open(self.output_dir / "api.html", 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _generate_tutorials(self, project: DocProject):
        """Generate tutorial pages"""
        tutorials_dir = self.output_dir / "tutorials"
        tutorials_dir.mkdir(exist_ok=True)
        
        # Generate basic tutorials
        tutorials = [
            {
                "title": "Getting Started with NexusLang",
                "filename": "getting-started.html",
                "content": self._generate_getting_started_tutorial()
            },
            {
                "title": "Quantum Computing Fundamentals",
                "filename": "quantum-basics.html", 
                "content": self._generate_quantum_tutorial()
            },
            {
                "title": "Neuromorphic Computing Guide",
                "filename": "neuromorphic-basics.html",
                "content": self._generate_neuromorphic_tutorial()
            }
        ]
        
        for tutorial in tutorials:
            template = self.jinja_env.get_template('tutorial.html')
            content = template.render(
                project=project,
                title=tutorial["title"],
                content=tutorial["content"]
            )
            
            with open(tutorials_dir / tutorial["filename"], 'w', encoding='utf-8') as f:
                f.write(content)
    
    def _generate_guides(self, project: DocProject):
        """Generate development guides"""
        guides_dir = self.output_dir / "guides"
        guides_dir.mkdir(exist_ok=True)
        
        # Generate development guides
        guides = [
            {
                "title": "Code Style and Conventions",
                "filename": "style-guide.html",
                "content": self._generate_style_guide()
            },
            {
                "title": "Testing Guidelines",
                "filename": "testing-guide.html",
                "content": self._generate_testing_guide()
            },
            {
                "title": "Performance Optimization",
                "filename": "performance-guide.html",
                "content": self._generate_performance_guide()
            }
        ]
        
        for guide in guides:
            template = self.jinja_env.get_template('guide.html')
            content = template.render(
                project=project,
                title=guide["title"],
                content=guide["content"]
            )
            
            with open(guides_dir / guide["filename"], 'w', encoding='utf-8') as f:
                f.write(content)
    
    def _generate_readme(self, project: DocProject):
        """Generate README.md for the project"""
        readme_content = f"""# {project.config['project_name']}

## Overview

This project uses NexusLang, a programming language designed for quantum computing and neuromorphic applications.

## Quick Start

1. Install NexusLang dependencies:
   ```bash
   nexuspm install
   ```

2. Run your application:
   ```bash
   nexuslang run main.nexus
   ```

3. Test your code:
   ```bash
   nexuslang test
   ```

## Documentation

- [API Reference]({self.output_dir.name}/api.html)
- [Getting Started]({self.output_dir.name}/tutorials/getting-started.html)
- [Quantum Computing Guide]({self.output_dir.name}/tutorials/quantum-basics.html)
- [Neuromorphic Computing Guide]({self.output_dir.name}/tutorials/neuromorphic-basics.html)

## Project Structure

```
project/
├── src/                    # Source code
├── tests/                  # Test files
├── docs/                   # Generated documentation
├── package.json            # Project configuration
└── README.md              # This file
```

## Features

This project showcases:
- Quantum computing capabilities
- Neuromorphic computing integration
- Hybrid AI applications
- Cross-platform compatibility

## Development

### Running Tests
```bash
npm test
```

### Building Documentation
```bash
nexuslang docs
```

### Code Quality
- Use meaningful variable names
- Add documentation annotations
- Write comprehensive tests
- Follow the coding style guide

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Update documentation
6. Submit a pull request

## License

This project is licensed under the MIT License.

---
Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        with open(self.output_dir / "README.md", 'w', encoding='utf-8') as f:
            f.write(readme_content)
    
    def _generate_getting_started_tutorial(self) -> str:
        """Generate getting started tutorial content"""
        return """
# Getting Started with NexusLang

Welcome to NexusLang! This tutorial will help you get started with developing quantum and neuromorphic applications.

## Installation

First, make sure you have NexusLang installed:

```bash
# Install NexusLang
pip install nexuslang

# Install development tools
nexuspm install
```

## Your First Quantum Program

Let's start with a simple quantum circuit:

```nexuslang
// @function Create a simple Bell state quantum circuit
// @param qubits The number of qubits in the circuit
// @return QuantumCircuit object with Bell state
function create_bell_state(qubits) {
    // Create quantum circuit
    quantum_create_circuit("bell_state", qubits)
    
    // Apply Hadamard gate to first qubit
    quantum_add_gate("bell_state", "H", 0)
    
    // Apply CNOT gate
    quantum_add_gate("bell_state", "CNOT", 1, [0])
    
    print("Bell state created with", qubits, "qubits")
    return "bell_state"
}

// Run the function
var circuit = create_bell_state(2)
```

## Your First Neuromorphic Network

Now let's create a simple neuromorphic network:

```nexuslang
// @function Create a simple neuromorphic network
// @param neurons Number of neurons in the network
// @return Network object
function create_simple_network(neurons) {
    // Create neuromorphic network
    neuromorphic_create_network(neurons, "random")
    
    // Add some synapses
    neuromorphic_add_synapse(0, 1, 0.5)
    neuromorphic_add_synapse(1, 2, 0.3)
    
    print("Network created with", neurons, "neurons")
    return "network"
}

// Run the function
var network = create_simple_network(10)
```

## Running Your Code

Save your code in a file with `.nexus` extension and run it:

```bash
nexuslang run my_program.nexus
```

## Next Steps

1. Explore the [Quantum Computing Guide](quantum-basics.html)
2. Learn about [Neuromorphic Computing](neuromorphic-basics.html)
3. Check out the [API Reference](../api.html)
"""
    
    def _generate_quantum_tutorial(self) -> str:
        """Generate quantum computing tutorial content"""
        return """
# Quantum Computing Fundamentals

NexusLang provides native support for quantum computing operations. This guide covers the basics of quantum programming in NexusLang.

## Quantum Circuits

Quantum circuits are the building blocks of quantum programs in NexusLang.

```nexuslang
// @function Demonstrate quantum circuit creation
// @example Basic quantum circuit with 3 qubits
function quantum_circuit_example() {
    // Create a 3-qubit circuit
    quantum_create_circuit("demo_circuit", 3)
    
    // Apply gates
    quantum_add_gate("demo_circuit", "H", 0)     // Hadamard gate
    quantum_add_gate("demo_circuit", "X", 1)     // Pauli-X gate
    quantum_add_gate("demo_circuit", "CNOT", 2, [0, 1])  // CNOT gate
    
    print("Quantum circuit created")
    return "demo_circuit"
}
```

## Available Quantum Gates

NexusLang supports the following quantum gates:

- **H**: Hadamard gate (creates superposition)
- **X, Y, Z**: Pauli gates (bit, bit-phase, phase flips)
- **S, T**: Phase gates
- **CNOT, CZ**: Two-qubit controlled gates
- **SWAP**: Swap two qubits
- **RX, RY, RZ**: Rotation gates
- **Toffoli, Fredkin**: Multi-qubit gates

## Quantum Algorithms

```nexuslang
// @function Run Grover's search algorithm
// @param qubits Number of qubits
// @param target_state Target state to find
// @return Search result
function grovers_search(qubits, target_state) {
    // Create circuit for Grover's algorithm
    var circuit = quantum_create_grovers_circuit(qubits, target_state)
    
    // Execute the algorithm
    var result = quantum_execute_algorithm("grover", circuit)
    
    print("Found target state:", result)
    return result;
}
```

## Quantum State Measurement

```nexuslang
// @function Measure quantum circuit
// @param circuit_name Name of the circuit
// @return Measurement results
function measure_quantum_circuit(circuit_name) {
    // Measure all qubits
    var measurements = quantum_measure_all(circuit_name)
    
    // Print results
    for (var i = 0; i < measurements.length; i++) {
        print("Qubit", i, "measured:", measurements[i])
    }
    
    return measurements;
}
```

## Quantum Error Handling

Always handle potential quantum errors:

```nexuslang
// @function Safely create quantum circuit
// @param name Circuit name
// @param qubits Number of qubits
// @return Circuit object or null on error
function safe_quantum_create(name, qubits) {
    try {
        if (qubits <= 0) {
            warning("Invalid number of qubits:", qubits)
            return null
        }
        
        var circuit = quantum_create_circuit(name, qubits)
        print("Successfully created circuit with", qubits, "qubits")
        return circuit
        
    } catch (error) {
        error("Failed to create quantum circuit:", error)
        return null
    }
}
```

## Performance Considerations

- Keep circuits small for better performance
- Use efficient gate sequences
- Consider quantum decoherence time
- Optimize for the target quantum hardware

```nexuslang
// @performance O(n²) for n-qubit circuits
// @complexity Linear in number of gates
function optimized_circuit(qubits) {
    // Use efficient implementation
    quantum_create_circuit("optimized", qubits)
    
    // Apply gates efficiently
    for (var i = 0; i < qubits - 1; i++) {
        quantum_add_gate("optimized", "CNOT", i + 1, [i])
    }
    
    return "optimized"
}
```
"""
    
    def _generate_neuromorphic_tutorial(self) -> str:
        """Generate neuromorphic computing tutorial content"""
        return """
# Neuromorphic Computing Guide

NexusLang provides comprehensive support for neuromorphic computing, allowing you to simulate and work with brain-inspired computing systems.

## Neuromorphic Networks

Neuromorphic networks mimic the structure and function of biological neural networks.

```nexuslang
// @function Create a neuromorphic network
// @param neurons Number of neurons
// @param topology Network topology (random, layered, small_world, scale_free)
// @return Network object
function create_neuromorphic_network(neurons, topology) {
    // Create network with specified topology
    neuromorphic_create_network(neurons, topology)
    
    // Configure neuron parameters
    neuromorphic_set_neuron_model("LIF")  // Leaky Integrate-and-Fire
    neuromorphic_set_refractory_period(2.0)
    neuromorphic_set_leak_rate(0.1)
    
    print("Created", topology, "network with", neurons, "neurons")
    return "network"
}
```

## Neuron Models

NexusLang supports different neuron models:

### Leaky Integrate-and-Fire (LIF)

```nexuslang
// @function Configure LIF neurons
// @param threshold Membrane potential threshold
// @param leak_rate Leak rate
// @param refractory_period Refractory period
function configure_lif_neurons(threshold, leak_rate, refractory_period) {
    neuromorphic_set_neuron_model("LIF")
    neuromorphic_set_threshold(threshold)
    neuromorphic_set_leak_rate(leak_rate)
    neuromorphic_set_refractory_period(refractory_period)
    
    print("LIF neurons configured")
}
```

### Izhikevich Model

```nexuslang
// @function Configure Izhikevich neurons
// @param a,b,c,d Izhikevich parameters
function configure_izhikevich_neurons(a, b, c, d) {
    neuromorphic_set_neuron_model("Izhikevich")
    neuromorphic_set_param("a", a)
    neuromorphic_set_param("b", b)
    neuromorphic_set_param("c", c)
    neuromorphic_set_param("d", d)
    
    print("Izhikevich neurons configured")
}
```

## Network Topologies

### Small-World Networks

```nexuslang
// @function Create small-world network
// @param neurons Number of neurons
// @param rewire_prob Rewiring probability
function create_small_world(neurons, rewire_prob) {
    var network = neuromorphic_create_network(neurons, "small_world")
    neuromorphic_set_rewiring_probability(rewire_prob)
    
    print("Small-world network created with", rewire_prob, "rewiring probability")
    return network
}
```

### Scale-Free Networks

```nexuslang
// @function Create scale-free network
// @param neurons Number of neurons
// @param m Edges per new node
function create_scale_free(neurons, m) {
    var network = neuromorphic_create_network(neurons, "scale_free")
    neuromorphic_set_edges_per_node(m)
    
    print("Scale-free network created with", m, "edges per new node")
    return network
}
```

## Spike Processing

```nexuslang
// @function Process input spikes
// @param input_spikes Array of input spike times
// @return Output spike train
function process_spikes(input_spikes) {
    // Set up network
    var network = create_neuromorphic_network(100, "small_world")
    
    // Process input spikes
    var output = neuromorphic_simulate(network, input_spikes)
    
    // Analyze spike patterns
    var firing_rate = neuromorphic_calculate_firing_rate(output)
    print("Firing rate:", firing_rate, "Hz")
    
    return output;
}
```

## Synapse Learning

NexusLang supports spike-timing-dependent plasticity (STDP):

```nexuslang
// @function Apply STDP learning
// @param network Network object
// @param learning_rate STDP learning rate
function apply_stdp_learning(network, learning_rate) {
    // Enable STDP
    neuromorphic_enable_stdp(network, true)
    neuromorphic_set_learning_rate(learning_rate)
    
    // Run learning simulation
    var results = neuromorphic_run_learning(network, 1000)
    
    print("STDP learning completed")
    return results;
}
```

## Performance Monitoring

```nexuslang
// @function Monitor network performance
// @param network Network to monitor
function monitor_performance(network) {
    // Get network statistics
    var stats = neuromorphic_get_statistics(network)
    
    print("Network statistics:")
    print("  Active neurons:", stats.active_neurons)
    print("  Total spikes:", stats.total_spikes)
    print("  Average firing rate:", stats.avg_firing_rate, "Hz")
    print("  Network efficiency:", stats.efficiency)
    
    return stats;
}
```

## Hardware Integration

NexusLang supports integration with real neuromorphic hardware:

```nexuslang
// @function Connect to Loihi hardware
// @param chip_id Loihi chip identifier
// @return Hardware interface
function connect_loihi(chip_id) {
    try {
        var hardware = neuromorphic_connect_hardware("Loihi", chip_id)
        print("Connected to Loihi chip:", chip_id)
        return hardware
    } catch (error) {
        error("Failed to connect to Loihi:", error)
        return null
    }
}
```

## Best Practices

1. **Start Small**: Begin with small networks to understand behavior
2. **Monitor Activity**: Keep track of firing rates and network health
3. **Optimize Parameters**: Tune neuron and synapse parameters carefully
4. **Use Appropriate Topologies**: Choose topology based on problem requirements
5. **Consider Hardware Constraints**: Be aware of physical hardware limitations
"""
    
    def _generate_style_guide(self) -> str:
        """Generate code style and conventions guide"""
        return """
# Code Style and Conventions

This guide outlines the recommended style and conventions for NexusLang development.

## Naming Conventions

### Variables and Functions
- Use camelCase for variables and functions
- Use descriptive, meaningful names
- Start with lowercase letter

```nexuslang
// Good
var quantumCircuit = "bell_state"
var neuromorphicNetwork = create_small_world_network()

// Avoid
var qc = "bell_state"
var nn = create_swn()
```

### Constants
- Use UPPER_CASE for constants
- Use meaningful constant names

```nexuslang
const MAX_QUBITS = 20
const DEFAULT_LEARNING_RATE = 0.01
const NEUROMORPHIC_TIMEOUT = 1000
```

### Classes and Types
- Use PascalCase for classes and types
- Use singular names for classes

```nexuslang
class QuantumCircuit
class NeuromorphicNetwork
class HybridProcessor
```

## Code Structure

### Function Documentation
Always document functions with NexusLang annotations:

```nexuslang
// @function Calculate quantum entanglement
// @param qubits Array of qubit states
// @param target Entanglement target
// @return Entanglement value between 0 and 1
// @example entangle_qubits([1, 0, 1, 1], 0.5)
// @complexity O(n) where n is number of qubits
// @performance < 1ms for typical circuits
function calculate_entanglement(qubits, target) {
    // Implementation here
    return 0.85
}
```

### Class Documentation
Document classes with their purpose and key methods:

```nexuslang
// @class QuantumProcessor
// Handles quantum circuit creation and execution
// @note Requires quantum backend to be available
// @see QuantumCircuit, QuantumGate
class QuantumProcessor {
    // @method Create new quantum circuit
    // @param name Circuit identifier
    // @param qubits Number of qubits
    // @return QuantumCircuit object
    function create_circuit(name, qubits) {
        // Implementation
    }
}
```

## Quantum Code Conventions

### Circuit Naming
- Use descriptive circuit names
- Include purpose in name when possible

```nexuslang
// Good
quantum_create_circuit("grover_search_8_qubits", 8)
quantum_create_circuit("bell_state_measurement", 2)

// Avoid
quantum_create_circuit("circuit1", 8)
quantum_create_circuit("q", 2)
```

### Gate Sequences
- Use consistent gate ordering
- Comment complex gate sequences

```nexuslang
// Create Bell state: |00⟩ + |11⟩
// H on qubit 0, CNOT(0->1)
quantum_add_gate("bell_state", "H", 0)
quantum_add_gate("bell_state", "CNOT", 1, [0])
```

## Neuromorphic Code Conventions

### Network Configuration
- Set neuron models explicitly
- Document parameter choices

```nexuslang
// Configure LIF neurons for spiking behavior
neuromorphic_set_neuron_model("LIF")
neuromorphic_set_threshold(1.0)      // Spike threshold
neuromorphic_set_leak_rate(0.1)      // Membrane leak rate
neuromorphic_set_refractory_period(2.0)  // Refractory period
```

### Topology Selection
- Choose topology based on problem requirements
- Document topology choice

```nexuslang
// Small-world for balanced connectivity
var network = neuromorphic_create_network(100, "small_world")
neuromorphic_set_rewiring_probability(0.1)  // 10% rewiring
```

## Error Handling

### Use Try-Catch for Critical Operations

```nexuslang
function safe_quantum_operation(operation, qubits) {
    try {
        // Validate parameters
        if (qubits <= 0 || qubits > MAX_QUBITS) {
            throw new Error("Invalid qubit count: " + qubits)
        }
        
        // Perform operation
        var result = quantum_execute(operation, qubits)
        return result
        
    } catch (error) {
        error("Quantum operation failed:", error)
        return null
    }
}
```

### Provide Meaningful Error Messages

```nexuslang
// Good
throw new Error("Quantum circuit 'invalid_name' already exists")

// Avoid
throw new Error("Error")
```

## Performance Guidelines

### Optimize Quantum Circuits
- Minimize circuit depth
- Use efficient gate sequences
- Consider hardware constraints

```nexuslang
// @performance Optimized for 5+ qubit systems
function optimized_quantum_gates(qubits) {
    // Use efficient gate implementations
    for (var i = 0; i < qubits; i++) {
        quantum_add_gate("optimized", "H", i)  // Parallel H gates
    }
}
```

### Monitor Neuromorphic Performance
- Track firing rates
- Monitor network activity
- Use appropriate simulation time

```nexuslang
function monitor_neuromorphic_activity(network, duration) {
    var start_time = get_current_time()
    neuromorphic_simulate(network, duration)
    var stats = neuromorphic_get_statistics(network)
    
    print("Simulation time:", get_current_time() - start_time, "ms")
    print("Average firing rate:", stats.avg_firing_rate, "Hz")
    
    return stats
}
```

## Testing Conventions

### Test Function Documentation
```nexuslang
// @test Test quantum circuit creation
// @assert quantum_circuit != null
// @assert quantum_circuit.num_qubits == 2
function test_quantum_circuit_creation() {
    var circuit = quantum_create_circuit("test", 2)
    assert(circuit != null)
    assert(circuit.num_qubits == 2)
}
```

## Code Comments

### Use Meaningful Comments
```nexuslang
// Apply Hadamard gate to create superposition
quantum_add_gate("circuit", "H", 0)

// Create entanglement between qubits 1 and 2
quantum_add_gate("circuit", "CNOT", 2, [1])
```

### Avoid Redundant Comments
```nexuslang
// Bad
var x = 5  // Set x to 5

// Good
var circuit_depth = 5  // Track circuit depth for optimization
```
"""
    
    def _generate_testing_guide(self) -> str:
        """Generate testing guidelines"""
        return """
# Testing Guidelines

Learn how to write effective tests for NexusLang applications.

## Test Structure

### Basic Test Function
```nexuslang
// @test Test basic quantum circuit creation
// @assert circuit != null
// @assert circuit.num_qubits == 2
// @example test_quantum_circuit()
function test_quantum_circuit() {
    var circuit = quantum_create_circuit("test", 2)
    assert(circuit != null)
    assert(circuit.num_qubits == 2)
}
```

### Test with Setup and Teardown
```nexuslang
var test_network = null

// @test Setup function
function setup_neuromorphic_test() {
    test_network = neuromorphic_create_network(10, "random")
}

// @test Teardown function
function teardown_neuromorphic_test() {
    if (test_network != null) {
        neuromorphic_destroy_network(test_network)
    }
}

// @test Test network creation
function test_network_creation() {
    assert(test_network != null)
    assert(test_network.num_neurons == 10)
}
```

## Quantum Testing

### Circuit Validation
```nexuslang
// @test Test quantum circuit gates
// @param qubits Number of qubits to test
function test_quantum_gates(qubits) {
    var circuit = quantum_create_circuit("gate_test", qubits)
    
    // Test H gate
    quantum_add_gate("gate_test", "H", 0)
    assert(circuit.gates.length == 1)
    
    // Test CNOT gate
    quantum_add_gate("gate_test", "CNOT", 1, [0])
    assert(circuit.gates.length == 2)
}
```

### Algorithm Testing
```nexuslang
// @test Test Grover's search algorithm
// @assert result >= 0
// @assert result < 2^qubits
function test_grovers_algorithm(qubits) {
    var result = grovers_search(qubits, 5)
    assert(result >= 0)
    assert(result < Math.pow(2, qubits))
}

// @test Test Deutsch-Jozsa algorithm
function test_deutsch_jozsa() {
    var circuit = deutsch_jozsa(4)
    assert(circuit != null)
    assert(circuit.num_qubits == 4)
}
```

## Neuromorphic Testing

### Network Creation Tests
```nexuslang
// @test Test different network topologies
function test_network_topologies() {
    // Test small-world network
    var sw_network = neuromorphic_create_network(20, "small_world")
    assert(sw_network != null)
    assert(sw_network.topology == "small_world")
    
    // Test scale-free network
    var sf_network = neuromorphic_create_network(20, "scale_free")
    assert(sf_network != null)
    assert(sf_network.topology == "scale_free")
}
```

### Spike Processing Tests
```nexuslang
// @test Test spike input processing
// @param spikes Input spike train
// @assert output != null
// @assert output.length > 0
function test_spike_processing(spikes) {
    var network = neuromorphic_create_network(10, "random")
    var output = neuromorphic_simulate(network, spikes)
    
    assert(output != null)
    assert(output.length > 0)
    
    // Check for reasonable firing rate
    var firing_rate = neuromorphic_calculate_firing_rate(output)
    assert(firing_rate >= 0)
    assert(firing_rate <= 100)  // Reasonable max firing rate
}
```

## Performance Testing

### Benchmark Tests
```nexuslang
// @performance-test Test quantum circuit performance
// @max_time 10ms
// @iterations 100
function test_quantum_performance() {
    var start_time = get_current_time()
    
    for (var i = 0; i < 100; i++) {
        var circuit = quantum_create_circuit("perf_test", 5)
        quantum_add_gate("perf_test", "H", 0)
        quantum_add_gate("perf_test", "CNOT", 1, [0])
    }
    
    var end_time = get_current_time()
    var total_time = end_time - start_time
    
    assert(total_time <= 10)  // Should complete in 10ms
}
```

### Memory Usage Tests
```nexuslang
// @memory-test Test neuromorphic memory usage
// @max_memory 50MB
function test_neuromorphic_memory() {
    var initial_memory = get_memory_usage()
    
    // Create large network
    var large_network = neuromorphic_create_network(1000, "scale_free")
    
    // Simulate for extended period
    neuromorphic_simulate(large_network, 1000)
    
    var final_memory = get_memory_usage()
    var memory_increase = final_memory - initial_memory
    
    assert(memory_increase <= 50 * 1024 * 1024)  // 50MB max
}
```

## Property-Based Testing

### Quantum Properties
```nexuslang
// @property-test Quantum circuit properties
// @for qubits in [1..10]
// @assert gate_count >= 0
function test_quantum_circuit_properties(qubits) {
    var circuit = quantum_create_circuit("prop_test", qubits)
    quantum_add_gate("prop_test", "H", 0)
    
    assert(circuit.gates.length >= 0)
    assert(circuit.num_qubits == qubits)
    assert(circuit.name == "prop_test")
}
```

### Neuromorphic Properties
```nexuslang
// @property-test Network connectivity properties
// @for neurons in [10, 50, 100]
// @assert synapses >= neurons - 1  // At least a connected graph
function test_network_connectivity(neurons) {
    var network = neuromorphic_create_network(neurons, "random")
    var synapse_count = neuromorphic_get_synapse_count(network)
    
    assert(synapse_count >= neurons - 1)
    assert(synapse_count <= neurons * neurons)
}
```

## Integration Testing

### Hybrid System Tests
```nexuslang
// @test Test quantum-neuromorphic integration
function test_quantum_neuromorphic_integration() {
    // Create quantum circuit
    var quantum_circuit = quantum_create_circuit("hybrid", 2)
    quantum_add_gate("hybrid", "H", 0)
    quantum_add_gate("hybrid", "CNOT", 1, [0])
    
    // Create neuromorphic network
    var neuromorphic_network = neuromorphic_create_network(10, "small_world")
    
    // Test data conversion
    var quantum_data = quantum_measure_all("hybrid")
    var neuromorphic_data = quantum_to_neuromorphic(quantum_data)
    
    assert(neuromorphic_data != null)
    assert(neuromorphic_data.length == 10)
}
```

## Test Utilities

### Custom Assertions
```nexuslang
// Custom assertion for quantum states
function assert_quantum_state(circuit, expected_state) {
    var actual_state = quantum_get_state(circuit)
    
    for (var i = 0; i < expected_state.length; i++) {
        var diff = Math.abs(actual_state[i] - expected_state[i])
        assert(diff < 0.001)  // Allow small numerical differences
    }
}

// Custom assertion for neuromorphic firing patterns
function assert_firing_pattern(output, min_spikes, max_spikes) {
    var spike_count = output.length
    assert(spike_count >= min_spikes)
    assert(spike_count <= max_spikes)
}
```

### Test Data Generators
```nexuslang
// Generate random quantum circuit
function generate_random_quantum_circuit(qubits, gate_count) {
    var circuit = quantum_create_circuit("random", qubits)
    
    var gate_types = ["H", "X", "Y", "Z", "CNOT"]
    
    for (var i = 0; i < gate_count; i++) {
        var gate_type = gate_types[Math.floor(Math.random() * gate_types.length)]
        var target = Math.floor(Math.random() * qubits)
        
        if (gate_type == "CNOT") {
            var control = Math.floor(Math.random() * qubits)
            if (control != target) {
                quantum_add_gate("random", gate_type, target, [control])
            }
        } else {
            quantum_add_gate("random", gate_type, target)
        }
    }
    
    return circuit
}
```

## Running Tests

### Command Line
```bash
# Run all tests
nexuslang test

# Run specific test file
nexuslang test test_quantum.nexus

# Run tests with verbose output
nexuslang test --verbose

# Run tests and generate coverage report
nexuslang test --coverage
```

### Test Configuration
```nexuslang
// nexuslang-test.config
{
    "test_directory": "tests",
    "output_directory": "test-results",
    "coverage_threshold": 80,
    "timeout": 30000,
    "parallel_execution": true
}
```

## Best Practices

1. **Test Small Units**: Test individual functions and methods
2. **Use Descriptive Names**: Test names should clearly describe what's being tested
3. **Test Edge Cases**: Include boundary conditions and error cases
4. **Mock External Dependencies**: Use mock objects for hardware interfaces
5. **Maintain Test Independence**: Tests should not depend on each other
6. **Test Performance**: Include performance tests for critical operations
7. **Document Test Intentions**: Use @test and @assert annotations
"""
    
    def _generate_performance_guide(self) -> str:
        """Generate performance optimization guide"""
        return """
# Performance Optimization Guide

Maximize the performance of your NexusLang applications with these optimization techniques.

## Quantum Performance

### Circuit Optimization
```nexuslang
// @performance Optimized circuit for 5+ qubits
// @complexity O(n log n) where n is number of qubits
function optimized_quantum_circuit(qubits) {
    // Use efficient gate sequence
    quantum_create_circuit("optimized", qubits)
    
    // Apply gates in parallel where possible
    for (var i = 0; i < Math.floor(qubits / 2); i++) {
        quantum_add_gate("optimized", "H", i)
        quantum_add_gate("optimized", "CNOT", qubits - 1 - i, [i])
    }
    
    return "optimized"
}
```

### Quantum State Management
```nexuslang
// @performance Efficient state vector operations
// @complexity O(2^n) for n-qubit systems
function efficient_state_management(qubits) {
    // Pre-allocate state vector
    var state_size = Math.pow(2, qubits)
    var state_vector = new Array(state_size)
    
    // Initialize efficiently
    for (var i = 0; i < state_size; i++) {
        state_vector[i] = (i == 0) ? 1.0 : 0.0  // |00...0⟩ state
    }
    
    return state_vector
}
```

### Quantum Gate Optimization
```nexuslang
// @function Optimize gate sequence
// @param gates Array of gate operations
// @return Optimized gate sequence
function optimize_gate_sequence(gates) {
    // Remove redundant gates
    var optimized = []
    
    for (var i = 0; i < gates.length; i++) {
        var current_gate = gates[i]
        var prev_gate = optimized.length > 0 ? optimized[optimized.length - 1] : null
        
        // Skip identical adjacent gates
        if (prev_gate && 
            prev_gate.type == current_gate.type && 
            prev_gate.target == current_gate.target) {
            continue
        }
        
        // Combine compatible gates
        if (prev_gate && can_combine_gates(prev_gate, current_gate)) {
            optimized[optimized.length - 1] = combine_gates(prev_gate, current_gate)
        } else {
            optimized.push(current_gate)
        }
    }
    
    return optimized
}
```

## Neuromorphic Performance

### Network Optimization
```nexuslang
// @performance Optimized for large networks
// @complexity O(n + m) where n=neurons, m=synapses
function optimized_neuromorphic_network(neurons, topology) {
    // Choose optimal topology for size
    var optimal_topology = select_optimal_topology(neurons)
    
    // Create network with sparse connectivity
    var network = neuromorphic_create_network(neurons, optimal_topology)
    
    // Use efficient synapse storage
    var synapse_density = Math.min(0.1, 1000 / neurons)  // Adaptive density
    neuromorphic_set_synapse_density(synapse_density)
    
    // Configure for performance
    neuromorphic_set_simulation_mode("vectorized")
    neuromorphic_set_batch_size(32)
    
    return network
}
```

### Spike Processing Optimization
```nexuslang
// @function Efficient spike processing
// @param input_spikes Input spike train
// @param batch_size Processing batch size
// @return Processed spike output
function efficient_spike_processing(input_spikes, batch_size) {
    // Sort spikes for efficient processing
    var sorted_spikes = input_spikes.sort()
    
    // Process in batches
    var output = []
    var batch_count = Math.ceil(sorted_spikes.length / batch_size)
    
    for (var i = 0; i < batch_count; i++) {
        var start_idx = i * batch_size
        var end_idx = Math.min((i + 1) * batch_size, sorted_spikes.length)
        var batch = sorted_spikes.slice(start_idx, end_idx)
        
        // Process batch
        var batch_output = process_spike_batch(batch)
        output = output.concat(batch_output)
    }
    
    return output
}
```

### Memory Management
```nexuslang
// @memory-optimized Efficient memory usage for large networks
function memory_efficient_neuromorphic_simulation(network, duration) {
    // Use sparse data structures
    var sparse_connectivity = neuromorphic_get_sparse_connectivity(network)
    var sparse_weights = neuromorphic_get_sparse_weights(network)
    
    // Process in chunks to manage memory
    var chunk_size = 100  // Process 100ms at a time
    var total_output = []
    
    for (var t = 0; t < duration; t += chunk_size) {
        var current_duration = Math.min(chunk_size, duration - t)
        var chunk_output = simulate_network_chunk(network, sparse_connectivity, sparse_weights, current_duration)
        total_output = total_output.concat(chunk_output)
        
        // Force garbage collection between chunks
        if (t % 1000 == 0) {
            garbage_collect()
        }
    }
    
    return total_output
}
```

## Algorithm Optimization

### Parallel Processing
```nexuslang
// @performance Multi-threaded circuit simulation
// @param circuits Array of quantum circuits
// @return Array of simulation results
function parallel_quantum_simulation(circuits) {
    var num_threads = Math.min(circuits.length, get_cpu_cores())
    var results = new Array(circuits.length)
    
    // Distribute circuits across threads
    var circuits_per_thread = Math.ceil(circuits.length / num_threads)
    
    for (var thread = 0; thread < num_threads; thread++) {
        var start_idx = thread * circuits_per_thread
        var end_idx = Math.min((thread + 1) * circuits_per_thread, circuits.length)
        
        // Simulate circuits in parallel
        spawn_thread(() => {
            for (var i = start_idx; i < end_idx; i++) {
                results[i] = quantum_simulate_circuit(circuits[i])
            }
        })
    }
    
    // Wait for all threads to complete
    wait_for_all_threads()
    
    return results
}
```

### Caching and Memoization
```nexuslang
// Cache for frequently computed quantum states
var quantum_state_cache = {}

// @function Get cached quantum state or compute if not cached
// @param circuit_name Identifier for the circuit
// @param qubits Array of qubit states
// @return Quantum state
function get_cached_quantum_state(circuit_name, qubits) {
    var cache_key = circuit_name + "_" + JSON.stringify(qubits)
    
    if (quantum_state_cache[cache_key]) {
        return quantum_state_cache[cache_key]
    }
    
    // Compute state and cache it
    var state = compute_quantum_state(circuit_name, qubits)
    quantum_state_cache[cache_key] = state
    
    // Limit cache size
    if (Object.keys(quantum_state_cache).length > 1000) {
        quantum_state_cache = {}  // Clear cache
    }
    
    return state
}
```

## Hardware-Specific Optimizations

### Quantum Hardware
```nexuslang
// @hardware-IBMQ Optimized for IBM Quantum systems
// @param circuit Quantum circuit to optimize
// @return Optimized circuit
function optimize_for_ibm_quantum(circuit) {
    // Map to physical qubits
    var physical_mapping = map_to_physical_qubits(circuit)
    
    // Optimize for hardware constraints
    var optimized = optimize_gate_layout(circuit, physical_mapping)
    
    // Apply hardware-specific optimizations
    optimized = apply_ibm_specific_optimizations(optimized)
    
    return optimized
}
```

### Neuromorphic Hardware
```nexuslang
// @hardware-Loihi Optimized for Intel Loihi
// @param network Neuromorphic network
// @return Hardware-optimized network
function optimize_for_loihi(network) {
    // Scale to Loihi neuron limits
    var max_neurons = 131072
    var max_synapses = 130000000
    
    if (network.num_neurons > max_neurons) {
        warning("Network too large for Loihi, scaling down")
        network = scale_network(network, max_neurons)
    }
    
    // Optimize synapse connectivity
    var optimized_synapses = optimize_synapse_pattern(network.synapses)
    
    return {
        neurons: network.neurons,
        synapses: optimized_synapses,
        hardware: "Loihi"
    }
}
```

## Profiling and Monitoring

### Performance Profiling
```nexuslang
// @function Profile quantum circuit performance
// @param circuit_name Circuit to profile
// @return Performance profile
function profile_quantum_performance(circuit_name) {
    var profile = {
        circuit_name: circuit_name,
        total_time: 0,
        gate_times: {},
        memory_usage: 0,
        optimization_suggestions: []
    }
    
    var start_time = get_current_time()
    var initial_memory = get_memory_usage()
    
    // Profile gate operations
    var gates = quantum_get_circuit_gates(circuit_name)
    for (var i = 0; i < gates.length; i++) {
        var gate_start = get_current_time()
        quantum_execute_gate(circuit_name, gates[i])
        var gate_time = get_current_time() - gate_start
        
        profile.gate_times[gates[i].type] = gate_time
        profile.total_time += gate_time
    }
    
    var final_memory = get_memory_usage()
    profile.memory_usage = final_memory - initial_memory
    
    // Generate suggestions
    profile.optimization_suggestions = generate_optimization_suggestions(profile)
    
    return profile
}
```

### Real-time Monitoring
```nexuslang
// @function Monitor neuromorphic network performance
// @param network Network to monitor
// @param duration Monitoring duration in ms
// @return Performance metrics
function monitor_neuromorphic_performance(network, duration) {
    var metrics = {
        firing_rates: [],
        memory_usage: [],
        cpu_usage: [],
        network_efficiency: []
    }
    
    var monitor_interval = 100  // Sample every 100ms
    var sample_count = Math.floor(duration / monitor_interval)
    
    for (var i = 0; i < sample_count; i++) {
        // Sample metrics
        var firing_rate = neuromorphic_get_firing_rate(network)
        var memory = get_memory_usage()
        var cpu = get_cpu_usage()
        var efficiency = neuromorphic_calculate_efficiency(network)
        
        metrics.firing_rates.push(firing_rate)
        metrics.memory_usage.push(memory)
        metrics.cpu_usage.push(cpu)
        metrics.network_efficiency.push(efficiency)
        
        // Wait for next sample
        sleep(monitor_interval)
    }
    
    return metrics
}
```

## Best Practices

### General Guidelines
1. **Profile First**: Always profile before optimizing
2. **Measure Impact**: Quantify the effect of optimizations
3. **Consider Trade-offs**: Balance performance with code clarity
4. **Use Appropriate Data Structures**: Choose data structures based on usage patterns
5. **Leverage Hardware Features**: Use hardware-specific optimizations when available

### Quantum-Specific
1. **Minimize Circuit Depth**: Shorter circuits execute faster
2. **Optimize Gate Sequences**: Remove redundant operations
3. **Use Appropriate Backend**: Match algorithm to quantum hardware
4. **Cache Quantum States**: Reuse computed states when possible

### Neuromorphic-Specific
1. **Optimize Connectivity**: Use sparse networks when appropriate
2. **Batch Processing**: Process spikes in batches for efficiency
3. **Memory Management**: Use sparse data structures for large networks
4. **Hardware Mapping**: Map software neurons to physical hardware efficiently

### Monitoring and Debugging
1. **Set Performance Targets**: Define acceptable performance bounds
2. **Use Profiling Tools**: Leverage built-in profiling capabilities
3. **Monitor Resource Usage**: Track memory, CPU, and network usage
4. **Implement Alerts**: Set up alerts for performance degradation
"""
    
    def _get_index_template(self) -> str:
        """Get index page template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ project_name }} - Documentation</title>
    <style>
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
            margin: 0; 
            background: #f8f9fa; 
            color: #333; 
        }
        .header { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
            color: white; 
            padding: 3rem 0; 
            text-align: center; 
        }
        .container { 
            max-width: 1200px; 
            margin: 0 auto; 
            padding: 0 2rem; 
        }
        .stats { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); 
            gap: 2rem; 
            margin: 3rem 0; 
        }
        .stat-card { 
            background: white; 
            padding: 2rem; 
            border-radius: 8px; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
            text-align: center; 
        }
        .stat-number { 
            font-size: 2.5rem; 
            font-weight: bold; 
            color: #667eea; 
        }
        .features { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
            gap: 2rem; 
            margin: 3rem 0; 
        }
        .feature-card { 
            background: white; 
            padding: 2rem; 
            border-radius: 8px; 
            box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
        }
        .module-grid { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); 
            gap: 1rem; 
            margin: 2rem 0; 
        }
        .module-card { 
            background: white; 
            padding: 1.5rem; 
            border-radius: 8px; 
            box-shadow: 0 2px 5px rgba(0,0,0,0.1); 
            border-left: 4px solid #667eea; 
        }
        .nav { 
            background: white; 
            box-shadow: 0 2px 5px rgba(0,0,0,0.1); 
            position: sticky; 
            top: 0; 
            z-index: 100; 
        }
        .nav ul { 
            list-style: none; 
            margin: 0; 
            padding: 0; 
            display: flex; 
            justify-content: center; 
        }
        .nav li { 
            margin: 0 1rem; 
        }
        .nav a { 
            display: block; 
            padding: 1rem; 
            text-decoration: none; 
            color: #333; 
            font-weight: 500; 
        }
        .nav a:hover { 
            color: #667eea; 
        }
    </style>
</head>
<body>
    <nav class="nav">
        <ul>
            <li><a href="index.html">Home</a></li>
            <li><a href="api.html">API Reference</a></li>
            <li><a href="tutorials/getting-started.html">Tutorials</a></li>
            <li><a href="guides/style-guide.html">Guides</a></li>
        </ul>
    </nav>

    <div class="header">
        <div class="container">
            <h1>{{ project_name }}</h1>
            <p>Comprehensive documentation for quantum computing and neuromorphic applications</p>
            <p><small>Generated on {{ generated_at }}</small></p>
        </div>
    </div>

    <div class="container">
        <section class="stats">
            <div class="stat-card">
                <div class="stat-number">{{ stats.total_modules }}</div>
                <h3>Modules</h3>
                <p>Core functionality modules</p>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.total_functions }}</div>
                <h3>Functions</h3>
                <p>Available API functions</p>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.total_classes }}</div>
                <h3>Classes</h3>
                <p>Available classes and types</p>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.quantum_features + stats.neuromorphic_features }}</div>
                <h3>Specialized Features</h3>
                <p>Quantum & Neuromorphic capabilities</p>
            </div>
        </section>

        <section class="features">
            <div class="feature-card">
                <h3>🚀 Quantum Computing</h3>
                <p>Native support for quantum circuits, gates, and algorithms. Create and execute quantum programs with {{ stats.quantum_features }} quantum features.</p>
                <a href="tutorials/quantum-basics.html" style="color: #667eea; text-decoration: none;">→ Learn more</a>
            </div>
            <div class="feature-card">
                <h3>🧠 Neuromorphic Computing</h3>
                <p>Simulate brain-inspired computing systems with {{ stats.neuromorphic_features }} neuromorphic features. Support for multiple neuron models and network topologies.</p>
                <a href="tutorials/neuromorphic-basics.html" style="color: #667eea; text-decoration: none;">→ Learn more</a>
            </div>
            <div class="feature-card">
                <h3>🔗 Hybrid Systems</h3>
                <p>Combine quantum and neuromorphic computing in unified applications. Seamlessly bridge classical, quantum, and neuromorphic computation.</p>
                <a href="api.html" style="color: #667eea; text-decoration: none;">→ Explore API</a>
            </div>
        </section>

        <section>
            <h2>📚 Documentation</h2>
            <div class="module-grid">
                <div class="module-card">
                    <h4>Getting Started</h4>
                    <p>Learn the basics of NexusLang development</p>
                    <a href="tutorials/getting-started.html" style="color: #667eea;">Start learning →</a>
                </div>
                <div class="module-card">
                    <h4>API Reference</h4>
                    <p>Complete API documentation</p>
                    <a href="api.html" style="color: #667eea;">View API →</a>
                </div>
                <div class="module-card">
                    <h4>Code Style Guide</h4>
                    <p>Best practices and conventions</p>
                    <a href="guides/style-guide.html" style="color: #667eea;">Read guide →</a>
                </div>
                <div class="module-card">
                    <h4>Testing Guidelines</h4>
                    <p>How to write effective tests</p>
                    <a href="guides/testing-guide.html" style="color: #667eea;">Learn testing →</a>
                </div>
            </div>
        </section>

        <section>
            <h2>📦 Modules</h2>
            <div class="module-grid">
                {% for module in project.modules %}
                <div class="module-card">
                    <h4>{{ module.name }}</h4>
                    <p>{{ module.description[:100] }}{% if module.description.length > 100 %}...{% endif %}</p>
                    <p><small>{{ module.functions|length }} functions, {{ module.classes|length }} classes</small></p>
                    <a href="modules/{{ module.name }}.html" style="color: #667eea;">View module →</a>
                </div>
                {% endfor %}
            </div>
        </section>
    </div>
</body>
</html>
        """
    
    def _get_module_template(self) -> str:
        """Get module page template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ module.name }} - NexusLang Documentation</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #f8f9fa; }
        .header { background: #667eea; color: white; padding: 2rem; }
        .container { max-width: 1200px; margin: 0 auto; padding: 0 2rem; }
        .nav { background: white; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .nav ul { list-style: none; margin: 0; padding: 0; display: flex; }
        .nav a { display: block; padding: 1rem; text-decoration: none; color: #333; }
        .content { display: grid; grid-template-columns: 1fr 300px; gap: 2rem; margin: 2rem 0; }
        .main { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .sidebar { background: white; padding: 1.5rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); height: fit-content; }
        .function { margin: 2rem 0; padding: 1.5rem; border: 1px solid #e1e5e9; border-radius: 6px; }
        .function h4 { margin-top: 0; color: #667eea; }
        .param { background: #f8f9fa; padding: 0.5rem; border-radius: 4px; margin: 0.5rem 0; }
        .example { background: #f1f3f4; padding: 1rem; border-radius: 4px; font-family: monospace; }
        .badge { background: #667eea; color: white; padding: 0.2rem 0.5rem; border-radius: 12px; font-size: 0.8rem; }
    </style>
</head>
<body>
    <nav class="nav">
        <ul>
            <li><a href="../index.html">Home</a></li>
            <li><a href="../api.html">API Reference</a></li>
            <li><a href="../tutorials/getting-started.html">Tutorials</a></li>
        </ul>
    </nav>

    <div class="header">
        <div class="container">
            <h1>{{ module.name }}</h1>
            <p>{{ module.description }}</p>
        </div>
    </div>

    <div class="container">
        <div class="content">
            <div class="main">
                <h2>Functions</h2>
                {% for func in module.functions %}
                <div class="function">
                    <h4>{{ func.name }} <span class="badge">{{ func.complexity }}</span></h4>
                    <p>{{ func.description }}</p>
                    
                    {% if func.parameters %}
                    <h5>Parameters</h5>
                    {% for param in func.parameters %}
                    <div class="param">
                        <strong>{{ param.name }}</strong>: {{ param.description }}
                    </div>
                    {% endfor %}
                    {% endif %}
                    
                    {% if func.returns %}
                    <h5>Returns</h5>
                    <p>{{ func.returns }}</p>
                    {% endif %}
                    
                    {% if func.examples %}
                    <h5>Examples</h5>
                    {% for example in func.examples %}
                    <div class="example">{{ example }}</div>
                    {% endfor %}
                    {% endif %}
                    
                    {% if func.notes %}
                    <h5>Notes</h5>
                    <ul>
                        {% for note in func.notes %}
                        <li>{{ note }}</li>
                        {% endfor %}
                    </ul>
                    {% endif %}
                </div>
                {% endfor %}

                <h2>Classes</h2>
                {% for cls in module.classes %}
                <div class="function">
                    <h4>{{ cls.name }}</h4>
                    <p>{{ cls.description }}</p>
                </div>
                {% endfor %}
            </div>

            <div class="sidebar">
                <h3>Module Info</h3>
                <p><strong>Functions:</strong> {{ module.functions|length }}</p>
                <p><strong>Classes:</strong> {{ module.classes|length }}</p>
                
                {% if module.quantum_features %}
                <h4>Quantum Features</h4>
                <ul>
                    {% for feature in module.quantum_features %}
                    <li>{{ feature }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
                
                {% if module.neuromorphic_features %}
                <h4>Neuromorphic Features</h4>
                <ul>
                    {% for feature in module.neuromorphic_features %}
                    <li>{{ feature }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
            </div>
        </div>
    </div>
</body>
</html>
        """
    
    def _get_function_template(self) -> str:
        """Get function page template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ function.name }} - NexusLang API</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #f8f9fa; }
        .header { background: #667eea; color: white; padding: 2rem; }
        .container { max-width: 800px; margin: 0 auto; padding: 0 2rem; }
        .function-details { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin: 2rem 0; }
    </style>
</head>
<body>
    <div class="header">
        <div class="container">
            <h1>{{ function.name }}</h1>
            <p>{{ function.description }}</p>
        </div>
    </div>
    <div class="container">
        <div class="function-details">
            <!-- Function content would go here -->
        </div>
    </div>
</body>
</html>
        """
    
    def _get_class_template(self) -> str:
        """Get class page template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ class.name }} - NexusLang API</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #f8f9fa; }
        .header { background: #667eea; color: white; padding: 2rem; }
        .container { max-width: 800px; margin: 0 auto; padding: 0 2rem; }
        .class-details { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin: 2rem 0; }
    </style>
</head>
<body>
    <div class="header">
        <div class="container">
            <h1>{{ class.name }}</h1>
            <p>{{ class.description }}</p>
        </div>
    </div>
    <div class="container">
        <div class="class-details">
            <!-- Class content would go here -->
        </div>
    </div>
</body>
</html>
        """
    
    def _get_api_template(self) -> str:
        """Get API reference template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>API Reference - NexusLang Documentation</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #f8f9fa; }
        .header { background: #667eea; color: white; padding: 2rem; }
        .container { max-width: 1200px; margin: 0 auto; padding: 0 2rem; }
        .nav { background: white; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .nav ul { list-style: none; margin: 0; padding: 0; display: flex; }
        .nav a { display: block; padding: 1rem; text-decoration: none; color: #333; }
        .api-content { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin: 2rem 0; }
        .function-list, .class-list { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .function-item, .class-item { margin: 1rem 0; padding: 1rem; border: 1px solid #e1e5e9; border-radius: 6px; }
        .search-box { width: 100%; padding: 0.5rem; border: 1px solid #ddd; border-radius: 4px; margin-bottom: 1rem; }
    </style>
</head>
<body>
    <nav class="nav">
        <ul>
            <li><a href="index.html">Home</a></li>
            <li><a href="api.html">API Reference</a></li>
            <li><a href="tutorials/getting-started.html">Tutorials</a></li>
        </ul>
    </nav>

    <div class="header">
        <div class="container">
            <h1>API Reference</h1>
            <p>Complete API documentation for NexusLang</p>
        </div>
    </div>

    <div class="container">
        <div class="api-content">
            <div class="function-list">
                <h2>Functions ({{ functions|length }})</h2>
                <input type="text" class="search-box" placeholder="Search functions..." id="functionSearch">
                <div id="functionList">
                    {% for func in functions %}
                    <div class="function-item">
                        <h4>{{ func.name }}</h4>
                        <p>{{ func.description[:100] }}{% if func.description|length > 100 %}...{% endif %}</p>
                        <p><small>Module: {{ func.module }}</small></p>
                        {% if func.quantum_info %}
                        <span style="background: #e3f2fd; padding: 0.2rem 0.5rem; border-radius: 12px; font-size: 0.8rem;">Quantum</span>
                        {% endif %}
                        {% if func.neuromorphic_info %}
                        <span style="background: #f3e5f5; padding: 0.2rem 0.5rem; border-radius: 12px; font-size: 0.8rem;">Neuromorphic</span>
                        {% endif %}
                    </div>
                    {% endfor %}
                </div>
            </div>

            <div class="class-list">
                <h2>Classes ({{ classes|length }})</h2>
                <input type="text" class="search-box" placeholder="Search classes..." id="classSearch">
                <div id="classList">
                    {% for cls in classes %}
                    <div class="class-item">
                        <h4>{{ cls.name }}</h4>
                        <p>{{ cls.description[:100] }}{% if cls.description|length > 100 %}...{% endif %}</p>
                        <p><small>Module: {{ cls.module }}</small></p>
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>
    </div>

    <script>
        // Simple search functionality
        document.getElementById('functionSearch').addEventListener('input', function(e) {
            filterList(e.target.value, 'functionList');
        });
        
        document.getElementById('classSearch').addEventListener('input', function(e) {
            filterList(e.target.value, 'classList');
        });
        
        function filterList(query, listId) {
            const items = document.querySelectorAll(`#${listId} > div`);
            items.forEach(item => {
                const text = item.textContent.toLowerCase();
                const visible = text.includes(query.toLowerCase());
                item.style.display = visible ? 'block' : 'none';
            });
        }
    </script>
</body>
</html>
        """
    
    def _get_tutorial_template(self) -> str:
        """Get tutorial page template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - NexusLang Tutorial</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #f8f9fa; }
        .header { background: #667eea; color: white; padding: 2rem; }
        .container { max-width: 800px; margin: 0 auto; padding: 0 2rem; }
        .content { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin: 2rem 0; }
        .code-block { background: #f8f8f8; border: 1px solid #e1e5e9; border-radius: 4px; padding: 1rem; font-family: 'Courier New', monospace; overflow-x: auto; }
        .nav { background: white; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .nav ul { list-style: none; margin: 0; padding: 0; display: flex; }
        .nav a { display: block; padding: 1rem; text-decoration: none; color: #333; }
    </style>
</head>
<body>
    <nav class="nav">
        <ul>
            <li><a href="../index.html">Home</a></li>
            <li><a href="../api.html">API Reference</a></li>
            <li><a href="getting-started.html">Tutorials</a></li>
        </ul>
    </nav>

    <div class="header">
        <div class="container">
            <h1>{{ title }}</h1>
        </div>
    </div>

    <div class="container">
        <div class="content">
            {{ content|safe }}
        </div>
    </div>
</body>
</html>
        """
    
    def _get_guide_template(self) -> str:
        """Get guide page template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - NexusLang Guide</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #f8f9fa; }
        .header { background: #667eea; color: white; padding: 2rem; }
        .container { max-width: 800px; margin: 0 auto; padding: 0 2rem; }
        .content { background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin: 2rem 0; }
        .code-block { background: #f8f8f8; border: 1px solid #e1e5e9; border-radius: 4px; padding: 1rem; font-family: 'Courier New', monospace; overflow-x: auto; }
        .nav { background: white; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .nav ul { list-style: none; margin: 0; padding: 0; display: flex; }
        .nav a { display: block; padding: 1rem; text-decoration: none; color: #333; }
    </style>
</head>
<body>
    <nav class="nav">
        <ul>
            <li><a href="../index.html">Home</a></li>
            <li><a href="../api.html">API Reference</a></li>
            <li><a href="../tutorials/getting-started.html">Tutorials</a></li>
        </ul>
    </nav>

    <div class="header">
        <div class="container">
            <h1>{{ title }}</h1>
        </div>
    </div>

    <div class="container">
        <div class="content">
            {{ content|safe }}
        </div>
    </div>
</body>
</html>
        """


if __name__ == "__main__":
    # Demo usage
    generator = DocumentationGenerator("generated_docs")
    
    # Create sample NexusLang files
    sample_files = [
        "sample_quantum.nexus",
        "sample_neuromorphic.nexus"
    ]
    
    # Generate documentation
    project = generator.generate_project_docs(
        sample_files,
        "NexusLang Demo Project",
        "main"
    )
    
    print(f"Documentation generated in: {generator.output_dir}")
    print(f"Found {len(project.modules)} modules")
    print(f"Generated {sum(len(m.functions) for m in project.modules)} functions")
    print(f"Generated {sum(len(m.classes) for m in project.modules)} classes")
