# NexusLang Language Design Specification

## Core Philosophy

NexusLang follows a **unified syntax, specialized semantics** approach, allowing a single language to express concepts across multiple domains while maintaining domain-specific capabilities.

## Language Syntax

### 1. Basic Structure

```nexuslang
// Module declaration
module quantum_algorithm {
    import standard::math
    import quantum::gates
    
    // Function definition
    func main() -> Void {
        let qubits = quantum::create_register(3)
        let result = h_gate(qubits[0]) | cnot_gate(qubits[0], qubits[1])
        return result
    }
}
```

### 2. Multi-Domain Syntax

#### AI Domain
```nexuslang
// Neural network definition
model NeuralNet(input_dim: Int, output_dim: Int) {
    layer1: Dense(128, activation="relu")
    layer2: Dense(64, activation="sigmoid") 
    output: Dense(output_dim)
    
    func forward(x: Tensor) -> Tensor {
        return x -> layer1 -> layer2 -> output
    }
    
    func train(data: Dataset, epochs: Int) -> Void {
        for epoch in range(epochs) {
            let loss = compute_loss(forward(data.x), data.y)
            backpropagate(loss)
        }
    }
}
```

#### Embedded Domain
```nexuslang
// Hardware interface
device ArduinoUno {
    pin led: DigitalPin(13)
    pin sensor: AnalogPin(A0)
    
    func setup() -> Void {
        led.configure(Output)
        sensor.configure(Input)
    }
    
    func loop() -> Void {
        let reading = sensor.read()
        if reading > threshold {
            led.write(High)
        } else {
            led.write(Low)
        }
        delay(1000)
    }
}
```

#### Quantum Domain
```nexuslang
// Quantum circuit
circuit QuantumSearch(target: Int) {
    register qubits: Qubit[4]
    
    init superposition()
    
    for i in 0..(2^qubits.len - 1) {
        oracle(i == target)
        diffusion()
    }
    
    measure qubits
}
```

#### Web Domain
```nexuslang
// Web component
component Counter {
    state count: Int = 0
    
    func handle_click() -> Void {
        count += 1
        render()
    }
    
    render() {
        <div>
            <h1>Count: {count}</h1>
            <button onclick={handle_click}>Increment</button>
        </div>
    }
}
```

### 3. Core Language Features

#### Variables and Types
```nexuslang
// Type inference and explicit typing
let message = "Hello, World!"           // String inferred
let count: Int = 42                     // Explicit type
let pi: Float = 3.14159                 // Float
let is_valid: Bool = true               // Boolean

// Collections
let numbers: Array<Int> = [1, 2, 3, 4, 5]
let map_data: Map<String, Int> = {"key1": 1, "key2": 2}

// Optional types
let optional_value: Optional<String> = Some("value")
let null_value: Optional<String> = None
```

#### Control Flow
```nexuslang
// Pattern matching
match value {
    Some(x) => process(x),
    None => default_action()
}

// Comprehensions
let squares = [x * x for x in range(10) if x % 2 == 0]
let filtered = [item for item in items where item.is_valid]

// Iterators
for (index, item) in enumerate(items) {
    process_item(index, item)
}
```

#### Functions and Closures
```nexuslang
// Higher-order functions
func apply_twice(f: Func(Int) -> Int, x: Int) -> Int {
    return f(f(x))
}

// Lambda expressions
let increment = |x: Int| -> Int { x + 1 }
let sum = |a: Int, b: Int| -> Int { a + b }

// Function composition
let composed = increment >> |x| x * 2
let result = composed(5)  // Returns 12
```

### 4. Extension System

#### Custom Domains
```nexuslang
// Domain extension
domain robotics {
    syntax servo_control {
        "servo" identifier "at" expression "degrees"
    }
    
    semantics servo_control(servo_name, degrees) {
        // Generate servo control code
        generate_servo_instruction(servo_name, degrees)
    }
}
```

#### Plugin Architecture
```nexuslang
// Plugin definition
plugin QuantumSimulator {
    syntax "quantum" identifier "simulate" expression
    function quantum_simulate(circuit_name) {
        return QuantumBackend.simulate(circuit_name)
    }
}
```

## Token Types

```
IDENTIFIER    - [a-zA-Z_][a-zA-Z0-9_]*
NUMBER        - [0-9]+(\.[0-9]+)?
STRING        - "([^"\\]|\\.)*"
COMMENT       - //[^\n]* or /*[^*]*\*+(?:[^/*][^*]*\*+)*/
OPERATOR      - [+\-*/%=!<>|&^~]+
DELIMITER     - [()\[\]{}.,;:]
KEYWORD       - if|else|while|for|func|var|let|return|...
```

## Grammar Rules

```
Program         ::= ModuleDecl* FunctionDecl* 

ModuleDecl      ::= "module" Identifier "{" Statement* "}"

FunctionDecl    ::= "func" Identifier "(" ParameterList? ")" "->" Type "{" Statement* "}"

Statement       ::= VarDecl
                 |  Assignment
                 |  IfStatement
                 |  WhileStatement
                 |  ForStatement
                 |  ReturnStatement
                 |  Expression ";"

VarDecl         ::= ("let" | "var") Identifier (":" Type)? ("=" Expression)?

Assignment      ::= Identifier "=" Expression

IfStatement     ::= "if" "(" Expression ")" Block ("else" Block)?

WhileStatement  ::= "while" "(" Expression ")" Block

ForStatement    ::= "for" Identifier "in" Expression Block

ReturnStatement ::= "return" Expression?

Expression      ::= LogicExpr

LogicExpr       ::= LogicExpr ("&&" | "||") CompareExpr
                 |  CompareExpr

CompareExpr     ::= CompareExpr ("==" | "!=" | "<" | ">" | "<=" | ">=") AddExpr
                 |  AddExpr

AddExpr         ::= AddExpr ("+" | "-") MultExpr
                 |  MultExpr

MultExpr        ::= MultExpr ("*" | "/" | "%") UnaryExpr
                 |  UnaryExpr

UnaryExpr       ::= ("!" | "-" | "+") PrimaryExpr
                 |  PrimaryExpr

PrimaryExpr     ::= Literal
                 |  Identifier
                 |  FunctionCall
                 |  "(" Expression ")"

Literal         ::= Number | String | Boolean | ArrayLiteral

FunctionCall    ::= Identifier "(" ArgumentList? ")"

ArgumentList    ::= Expression ("," Expression)*
```

## Semantic Analysis Rules

1. **Type Checking**: All expressions must resolve to valid types
2. **Scope Resolution**: Variables must be declared before use
3. **Function Signatures**: Parameters and return types must match
4. **Domain Validation**: Domain-specific operations validated at compile time

## Design Decisions

### 1. Unified Syntax, Specialized Semantics
- Same syntax works across all domains
- Semantics determined by imported modules
- Enables code reuse and learning transfer

### 2. Type System
- Gradual typing with inference
- Optional types for safety
- Domain-specific type extensions

### 3. Memory Management
- Region-based allocation for automatic cleanup
- Explicit lifetime annotations where needed
- Safe memory operations by default

### 4. Extensibility
- Plugin system for new domains
- Macro system for syntax extensions
- Runtime extensibility for advanced users

---

**Design Rationale**: This approach allows NexusLang to be both approachable for beginners and powerful for experts, while maintaining strong type safety and performance characteristics across all domains.