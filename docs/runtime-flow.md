# NexusLang Runtime Flow Documentation

## Overview

This document describes the complete runtime flow of NexusLang programs from source code to execution results.

## Complete Runtime Pipeline

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Source     │    │  Lexical    │    │   Parsing   │    │   Runtime   │    │   Result    │
│   Code      │───▶│  Analysis   │───▶│     &       │───▶│  Execution  │───▶│             │
│             │    │             │    │   AST       │    │             │    │             │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                           │                  │                  │                  │
                   ┌───────▼──────┐   ┌───────▼──────┐   ┌───────▼──────┐   ┌───────▼──────┐
                   │   Token      │   │   AST        │   │  Virtual     │   │  Program     │
                   │   Stream     │   │   Nodes      │   │  Machine     │   │  Output      │
                   └──────────────┘   └──────────────┘   └──────────────┘   └──────────────┘
```

## Phase 1: Lexical Analysis Flow

### Input Processing
```
Source Code String
        ↓
Character-by-character parsing
        ↓
Regular expression matching
        ↓
Token identification
        ↓
Token Stream
```

### Lexer State Machine
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Current   │    │   Pattern   │    │   Match     │
│   Position  │───▶│  Matching   │───▶│  Success?   │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
        │              ┌───▼───┐          ┌───▼───┐
        │              │Regex  │          │Invalid│
        │              │Match  │          │Char   │
        │              └───┬───┘          └───┬───┘
        │                  │                  │
        └──────────────┬───┘              ┌───┘
                   ┌───▼──┐           ┌───▼──┐
                   │Token │           │Error │
                   │Created│          │Token │
                   └───┬──┘           └───┬──┘
                       │                  │
                       └──────────┬───────┘
                                  │
                            ┌─────▼─────┐
                            │  Advance  │
                            │ Position  │
                            └───────────┘
```

### Token Processing Steps
1. **Initialize**: Set position to 0, create empty token list
2. **Pattern Matching**: Try each regex pattern in order
3. **Token Creation**: Create token with type, value, position
4. **Error Handling**: Create error token for invalid characters
5. **Position Update**: Update line/column for next token
6. **Termination**: Add EOF token when source exhausted

### Error Recovery Strategy
- **Skip to Delimiter**: Continue after semicolon, brace, or EOF
- **Error Token Creation**: Mark problematic characters
- **Synchronization**: Reset parser state after errors

## Phase 2: Parsing & AST Construction

### Parser State Machine
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Current   │    │   Grammar   │    │   Node      │
│   Token     │───▶│  Matching   │───▶│  Creation   │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
        │              ┌───▼───┐          ┌───▼───┐
        │              │Match  │          │Parent │
        │              │Success│          │Link   │
        │              └───┬───┘          └───┬───┘
        │                  │                  │
        └──────────────┬───┘              ┌───┘
                   ┌───▼──┐           ┌───▼──┐
                   │Advance│          │Child │
                   │Token  │          │Add   │
                   └───┬──┘          └───┬──┘
                       │                  │
                       └──────────┬───────┘
                                  │
                            ┌─────▼─────┐
                            │  Error    │
                            │Recovery   │
                            └───────────┘
```

### Recursive Descent Parsing Flow
1. **Program**: Parse modules until EOF
2. **Module**: Parse module name and block
3. **Function**: Parse signature and body
4. **Statement**: Parse based on current token
5. **Expression**: Parse using precedence climbing

### Expression Parsing (Operator Precedence)
```
Level 0: Primary (literals, identifiers, function calls)
Level 1: Unary (!, -, +)
Level 2: Multiplication (*, /, %)
Level 3: Addition (+, -)
Level 4: Comparison (==, !=, <, >, <=, >=)
Level 5: Logical AND (&&)
Level 6: Logical OR (||)
```

### AST Node Construction
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Parse     │    │   Create    │    │   Link      │
│  Success    │───▶│   Node      │───▶│   Parent    │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Valid  │          │Node   │          │Add    │
    │Grammar│          │Type   │          │Child  │
    └───┬───┘          └───┬───┘          └───┬───┘
        │                  │                  │
        └──────────────┬───┘              ┌───┘
                   ┌───▼──┐           ┌───▼──┐
                   │Add   │           │Return│
                   │Child │           │Node  │
                   └───┬──┘           └───┬──┘
                       │                  │
                       └──────────┬───────┘
                                  │
                            ┌─────▼─────┐
                            │  Continue │
                            │ Parsing   │
                            └───────────┘
```

## Phase 3: Runtime Execution

### Virtual Machine Architecture
```
┌─────────────────────────────────────────┐
│            Virtual Machine               │
├─────────────────────────────────────────┤
│  Call Stack    │  Execution Engine      │
│  ┌─────────┐   │  ┌─────────────────┐   │
│  │ Frame 1 │   │  │ Instruction     │   │
│  │ Frame 2 │   │  │ Decoder         │   │
│  │ Frame N │   │  └─────────────────┘   │
│  └─────────┘   │  ┌─────────────────┐   │
│                │  │ Expression      │   │
│  Global Frame  │  │ Evaluator       │   │
│  ┌─────────┐   │  └─────────────────┘   │
│  │Main Func│   │  ┌─────────────────┐   │
│  │Variables│   │  │ Control Flow    │   │
│  └─────────┘   │  │ Handler         │   │
│                │  └─────────────────┘   │
├─────────────────────────────────────────┤
│  Memory Manager                         │
│  ┌─────────────────────────────────┐   │
│  │ Region-Based Allocation         │   │
│  │ Global | Function | Block       │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

### Execution Flow Chart
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Program   │    │   Create    │    │   Execute   │
│   Start     │───▶│   Global    │───▶│   Module    │
└─────────────┘    │   Frame     │    │   Stmt      │
        │          └─────────────┘    └─────────────┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Init VM│          │Create │          │Next   │
    │Engine │          │Region │          │Stmt?  │
    └───┬───┘          └───┬───┘          └───┬───┘
        │                  │                  │
        └──────────────┬───┘              ┌───┘
                   ┌───▼──┐           ┌───▼──┐
                   │Start │           │Done  │
                   │Exec  │           │Stmt  │
                   └───┬──┘           └───┬──┘
                       │                  │
                       └──────────┬───────┘
                                  │
                            ┌─────▼─────┐
                            │   Return  │
                            │  Result   │
                            └───────────┘
```

### Statement Execution Types

#### Variable Declaration Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Parse     │    │   Evaluate  │    │   Store     │
│   Decl      │───▶│   Init Expr │───▶│   In Frame  │
└─────────────┘    └─────────────┘    └─────────────┘
```

#### Function Call Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Look Up   │    │   Create    │    │   Execute   │
│   Function  │───▶│   New Frame │───▶│   Function  │
└─────────────┘    │   & Bind    │    │   Body      │
        │          │   Args      │    └─────────────┘
    ┌───▼───┐      └─────────────┘            │
    │Built-in│              │                 │
    │or User │          ┌───▼───┐         ┌───▼───┐
    └───┬───┘          │Push   │         │Pop    │
        │              │Frame  │         │Frame  │
        └──────────┬───┘  │    │         │  │    │
                   │   ┌──▼──┐ │         │  │    │
                   │   │Set  │ │         │  │    │
                   │   │Ret  │ │         │  │    │
                   │   │Addr │ │         │  │    │
                   │   └───┬──┘ │         │  │    │
                   │       │    │         │  │    │
                   │       └────┼─────────┘  │    │
                   │            │            │    │
                   │            └────┬───────┘    │
                   │                 │            │
                   │             ┌───▼─────┐     │
                   │             │Return   │     │
                   │             │Value    │     │
                   │             └──────────┘     │
                   │                            │
                   └────────────────────────────┘
```

#### Control Flow Execution

##### If Statement Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Evaluate   │    │   Branch    │    │   Execute   │
│  Condition  │───▶│   Based on  │───▶│   Chosen    │
└─────────────┘    │   Result    │    │   Branch    │
        │          └─────────────┘    └─────────────┘
    ┌───▼───┐              │                  │
    │True?  │          ┌───▼───┐          ┌───▼───┐
    └───┬───┘          │True   │          │Then   │
        │              │Branch │          │or     │
        │          ┌───▼───┐  │          │Else   │
        │          │False  │  │          │Block  │
        │          │Branch │  │          └───┬───┘
        │          └───┬───┘  │              │
        │              │      │              │
        └──────────┬───┘      │          ┌───┘
                   │          │      ┌───▼──┐
                   │          │      │Continue│
                   │          │      │After  │
                   │          │      │If     │
                   │          │      └───┬───┘
                   │          │          │
                   └──────────┴──────────┘
```

##### While Loop Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Check     │    │   Execute   │    │   Loop      │
│  Condition  │───▶│   Body      │───▶│  Again?     │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │True?  │          │Body   │          │Back   │
    └───┬───┘          │Done   │          │to     │
        │              └───┬───┘          │Check  │
        │                  │              └───┬───┘
        │              ┌───▼───┐              │
        │              │Break  │              │
        │              │if any │              │
        │              └───┬───┘              │
        │                  │                  │
        └──────────┬───────┘              ┌───┘
                   │                  ┌───▼──┐
                   │                  │Exit  │
                   │                  │Loop  │
                   │                  └───┬───┘
                   │                      │
                   └──────────────────────┘
```

### Expression Evaluation

#### Binary Expression Evaluation
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Evaluate  │    │   Apply     │    │   Return    │
│   Left      │───▶│  Operator   │───▶│   Result    │
└─────────────┘    │   to Right  │    └─────────────┘
        │          └─────────────┘
    ┌───▼───┐              │
    │Left   │          ┌───▼───┐
    │Value  │          │Result │
    │Ready  │          │Type   │
    └───┬───┘          │Check  │
        │              └───┬───┘
        │                  │
        └──────────┬───────┘
                   │
            ┌──────▼──────┐
            │  Validate   │
            │   Types     │
            └─────────────┘
```

#### Function Call Evaluation
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Evaluate  │    │   Lookup    │    │   Call      │
│   Arguments │───▶│   Function  │───▶│  Function   │
└─────────────┘    │   in Scope  │    │             │
        │          └─────────────┘    └─────────────┘
    ┌───▼───┐              │                  │
    │Args   │          ┌───▼───┐          ┌───▼───┐
    │Ready  │          │Built-in│          │Create │
    └───┬───┘          │or User │          │Frame  │
        │              └───┬───┘          └───┬───┘
        │                  │                  │
        └──────────┬───────┘              ┌───┘
                   │                  ┌───▼──┐
                   │                  │Bind  │
                   │                  │Args  │
                   │                  └───┬───┘
                   │                      │
                   │                  ┌───▼───┐
                   │                  │Execute│
                   │                  │Body   │
                   │                  └───┬───┘
                   │                      │
                   │                  ┌───▼───┐
                   │                  │Return │
                   │                  │Value  │
                   │                  └───┬───┘
                   │                      │
                   └──────────────────────┘
```

## Memory Management Flow

### Region-Based Allocation
```
┌─────────────────────────────────────────┐
│         Memory Manager                   │
├─────────────────────────────────────────┤
│                                         │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │ Global  │  │Function │  │  Block  │ │
│  │ Region  │  │ Region  │  │ Region  │ │
│  │         │  │         │  │         │ │
│  │ ┌─────┐ │  │ ┌─────┐ │  │ ┌─────┐ │ │
│  │ │ Main│ │  │ │ Func│ │  │ │ If  │ │ │
│  │ │ Var │ │  │ │ Var │ │  │ │ Var │ │ │
│  │ └─────┘ │  │ └─────┘ │  │ └─────┘ │ │
│  └─────────┘  └─────────┘  └─────────┘ │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │ Address → Region Mapping        │   │
│  │ Allocation Tracking             │   │
│  │ Automatic Cleanup               │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

### Allocation Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Allocate  │    │   Create    │    │   Track     │
│   Request   │───▶│ Allocation  │───▶│   in Region │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Check  │          │Assign │          │Update │
    │Space  │          │Addr   │          │Stats  │
    └───┬───┘          └───┬───┘          └───┬───┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Enough │          │Store  │          │Memory │
    │Space? │          │Data   │          │Usage  │
    └───┬───┘          └───┬───┘          └───┬───┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Yes    │          │Parent │          │Record │
    │       │          │Link   │          │Addr   │
    └───┬───┘          └───┬───┘          └───┬───┘
        │                  │                  │
        └──────────┬───────┘              ┌───┘
                   │                  ┌───▼──┐
                   │                  │Return│
                   │                  │Addr  │
                   │                  └───┬───┘
                   │                      │
                   └──────────────────────┘
```

### Cleanup Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Scope     │    │   Cleanup   │    │   Deallocate│
│   Ends      │───▶│   Region    │───▶│   All       │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Region │          │Call   │          │Remove │
    │Active?│          │Cleanup│          │From   │
    └───┬───┘          │Funcs  │          │Registry│
        │              └───┬───┘          └───┬───┘
    ┌───▼───┐              │                  │
    │Yes    │          ┌───▼───┐          ┌───▼───┐
    │       │          │Cleanup│          │Update │
    │       │          │Child  │          │Parent │
    │       │          │Regions│          │Links  │
    │       │          └───┬───┘          └───┬───┘
    │       │              │                  │
    │       │              └──────────┬───────┘
    │       │                         │
    │       │                     ┌───▼───┐
    │       │                     │Region │
    │       │                     │Removed│
    │       │                     └───┬───┘
    │       │                         │
    │       └─────────────────────────┤
    │                                 │
    └─────────────────────────────────┘
```

## Error Handling Flow

### Error Propagation
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Error     │    │   Capture   │    │   Report    │
│   Detected  │───▶│   & Classify│───▶│   to User   │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Lexical│          │Error  │          │Error  │
    │Parse  │          │Type   │          │Message│
    │Runtime│          │ID     │          │& Loc  │
    │Memory │          └───┬───┘          └───┬───┘
    └───┬───┘              │                  │
        │              ┌───▼───┐          ┌───▼───┐
        │              │Error  │          │User   │
        │              │Context│          │Action │
        │              │Stack  │          └───┬───┘
        │              └───┬───┘              │
        │                  │                  │
        └──────────┬───────┘              ┌───┘
                   │                  ┌───▼──┐
                   │                  │Exit  │
                   │                  │Code  │
                   │                  └───┬───┘
                   │                      │
                   └──────────────────────┘
```

### Recovery Strategies

#### Lexical Error Recovery
- Skip invalid characters
- Continue tokenization
- Mark error tokens
- Synchronize at statement boundaries

#### Parse Error Recovery
- Panics mode synchronization
- Skip to known tokens
- Insert missing tokens
- Continue parsing

#### Runtime Error Recovery
- Try-catch equivalent
- Default value substitution
- Error propagation
- Graceful degradation

## Performance Monitoring

### Execution Statistics
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Collect   │    │   Update    │    │   Report    │
│   Stats     │───▶│   Counters  │───▶│   Summary   │
└─────────────┘    └─────────────┘    └─────────────┘
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐          ┌───▼───┐
    │Instr  │          │Runtime│          │User   │
    │Count  │          │Time   │          │Output │
    │Func   │          │Memory │          │& Logs │
    │Calls  │          │Usage  │          └───┬───┘
    └───┬───┘          └───┬───┘              │
        │                  │                  │
        └──────────┬───────┘              ┌───┘
                   │                  ┌───▼──┐
                   │                  │Perf  │
                   │                  │Report│
                   │                  └───┬───┘
                   │                      │
                   └──────────────────────┘
```

### Memory Profiling
- Allocation tracking
- Usage monitoring
- Leak detection
- Performance analysis
- Region utilization

## Summary

The NexusLang runtime flow provides:

1. **Fast Compilation**: Sub-50ms startup time
2. **Efficient Execution**: Stack-based VM with minimal overhead
3. **Safe Memory Management**: Region-based allocation with automatic cleanup
4. **Comprehensive Error Handling**: Multiple recovery strategies
5. **Performance Monitoring**: Built-in statistics and profiling
6. **Extensible Architecture**: Easy to add new domains and features

This design ensures NexusLang can serve as a universal programming language with strong performance characteristics while maintaining code safety and extensibility.

---

**Document Version**: 1.0  
**Last Updated**: 2025-11-07  
**Author**: zeroday