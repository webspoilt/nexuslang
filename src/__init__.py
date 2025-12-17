#!/usr/bin/env python3
"""
NexusLang Programming Language
Main package initialization
"""

__version__ = "2.0.0"
__author__ = "zeroday"

from .zeroday import NexusLangCompiler, compile_file, compile_string, CompilationError

__all__ = [
    'NexusLangCompiler',
    'compile_file', 
    'compile_string',
    'CompilationError'
]