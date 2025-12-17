"""
Platform Detection and Conditional Compilation System
Automatically detects target platform and applies platform-specific optimizations
"""

import platform
import sys
import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum, auto

# Try to import platform detection libraries
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    import cpuinfo
    HAS_CPUINFO = True
except ImportError:
    HAS_CPUINFO = False


class PlatformInfo:
    """Detailed platform information"""
    
    def __init__(self):
        self.system = platform.system()
        self.release = platform.release()
        self.version = platform.version()
        self.machine = platform.machine()
        self.processor = platform.processor()
        self.architecture = self._detect_architecture()
        self.platform_type = self._detect_platform_type()
        self.cpu_info = self._get_cpu_info()
        self.memory_info = self._get_memory_info()
        self.compiler_info = self._get_compiler_info()
        self.features = self._detect_features()
    
    def _detect_architecture(self) -> str:
        """Detect CPU architecture"""
        machine = platform.machine().lower()
        
        if machine in ['x86_64', 'amd64']:
            return 'x86_64'
        elif machine in ['arm64', 'aarch64']:
            return 'arm64'
        elif machine.startswith('arm'):
            return 'arm32'
        elif machine in ['riscv64', 'riscv']:
            return 'riscv64'
        elif machine == 'wasm32':
            return 'webassembly'
        else:
            return 'unknown'
    
    def _detect_platform_type(self) -> str:
        """Detect platform type (UltraOS, Windows, macOS, Linux, etc.)"""
        system = self.system.lower()
        
        if system == "ultraos":
            return "ultraos"
        elif system == "windows":
            return "windows"
        elif system == "darwin":
            return "macos"
        elif system == "linux":
            return "linux"
        else:
            # Check for mobile and embedded
            if hasattr(sys, 'platform'):
                if sys.platform.startswith('android'):
                    return "android"
                elif sys.platform.startswith('ios'):
                    return "ios"
                elif 'web' in sys.platform:
                    return "webassembly"
            
            # Check environment variables for embedded
            if os.environ.get('BOARD') or os.environ.get('TARGET_ARCH'):
                return "embedded"
            
            return "unknown"
    
    def _get_cpu_info(self) -> Dict[str, Any]:
        """Get detailed CPU information"""
        cpu_info = {
            'brand': platform.processor(),
            'cores': os.cpu_count(),
            'architecture': self.architecture
        }
        
        if HAS_CPUINFO:
            try:
                info = cpuinfo.get_cpu_info()
                cpu_info.update({
                    'model': info.get('brand_raw', 'Unknown'),
                    'frequency': info.get('hz_advertised_friendly', 'Unknown'),
                    'cache_size': info.get('l2_cache_size', 'Unknown'),
                    'flags': info.get('flags', [])
                })
            except Exception:
                pass
        else:
            try:
                # Fallback method
                with open('/proc/cpuinfo', 'r') as f:
                    cpuinfo_text = f.read()
                    if 'model name' in cpuinfo_text:
                        for line in cpuinfo_text.split('\n'):
                            if 'model name' in line:
                                cpu_info['model'] = line.split(':')[1].strip()
                                break
            except (FileNotFoundError, PermissionError):
                pass
        
        return cpu_info
    
    def _get_memory_info(self) -> Dict[str, Any]:
        """Get memory information"""
        memory_info = {
            'total_gb': 0,
            'available_gb': 0,
            'page_size': 4096
        }
        
        if HAS_PSUTIL:
            try:
                import psutil
                memory = psutil.virtual_memory()
                memory_info.update({
                    'total_gb': memory.total / (1024**3),
                    'available_gb': memory.available / (1024**3),
                    'used_percent': memory.percent
                })
            except Exception:
                pass
        else:
            try:
                # Fallback for Linux
                with open('/proc/meminfo', 'r') as f:
                    meminfo = f.read()
                    for line in meminfo.split('\n'):
                        if line.startswith('MemTotal:'):
                            memory_info['total_gb'] = int(line.split()[1]) / (1024**2)  # KB to GB
                        elif line.startswith('MemAvailable:'):
                            memory_info['available_gb'] = int(line.split()[1]) / (1024**2)  # KB to GB
            except (FileNotFoundError, PermissionError):
                pass
        
        return memory_info
    
    def _get_compiler_info(self) -> Dict[str, Any]:
        """Get compiler information"""
        compiler_info = {
            'name': 'Unknown',
            'version': 'Unknown',
            'target': self.architecture
        }
        
        # Check for common compilers
        if hasattr(sys, 'version_info'):
            compiler_info['name'] = 'Python'
            compiler_info['version'] = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        
        # Check for C++ compiler
        try:
            import subprocess
            result = subprocess.run(['g++', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                compiler_info['name'] = 'GCC'
                compiler_info['version'] = result.stdout.split('\n')[0].split()[-1]
        except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
            pass
        
        return compiler_info
    
    def _detect_features(self) -> Dict[str, bool]:
        """Detect platform features"""
        features = {
            'has_gui': False,
            'has_network': False,
            'has_filesystem': True,
            'has_threads': True,
            'has_64bit': self.architecture in ['x86_64', 'arm64', 'riscv64'],
            'is_mobile': self.platform_type in ['android', 'ios'],
            'is_embedded': self.platform_type == 'embedded',
            'is_web': self.platform_type == 'webassembly',
            'supports_opengl': False,
            'supports_vulkan': False,
            'supports_metal': False,
            'supports_directx': False,
        }
        
        # GUI detection
        if self.system == 'Linux':
            features['has_gui'] = os.environ.get('DISPLAY') is not None
        elif self.system in ['Darwin', 'Windows']:
            features['has_gui'] = True
        
        # Network detection
        try:
            import socket
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            features['has_network'] = True
        except Exception:
            pass
        
        # Graphics API detection
        if self.system == 'Darwin':
            features['supports_metal'] = True
        elif self.system == 'Windows':
            features['supports_directx'] = True
        elif self.system == 'Linux':
            # Check for graphics libraries
            features['supports_opengl'] = os.path.exists('/usr/lib/x86_64-linux-gnu/libGL.so')
            features['supports_vulkan'] = os.path.exists('/usr/lib/x86_64-linux-gnu/libvulkan.so')
        
        return features


class PlatformDetector:
    """Advanced platform detection with multiple methods"""
    
    def __init__(self):
        self.platform_info = PlatformInfo()
        self.detection_methods = [
            self._detect_ultraos,
            self._detect_android,
            self._detect_ios,
            self._detect_embedded,
            self._detect_webassembly
        ]
        
    def detect_platform(self) -> Dict[str, Any]:
        """Perform comprehensive platform detection"""
        detection_result = {
            'platform': self.platform_info.platform_type,
            'architecture': self.platform_info.architecture,
            'system': self.platform_info.system,
            'cpu': self.platform_info.cpu_info,
            'memory': self.platform_info.memory_info,
            'features': self.platform_info.features,
            'optimization_level': self._determine_optimization_level(),
            'compilation_target': self._get_compilation_target(),
            'runtime_constraints': self._get_runtime_constraints()
        }
        
        # Apply additional detection methods
        for method in self.detection_methods:
            result = method()
            if result:
                detection_result.update(result)
        
        return detection_result
    
    def _detect_ultraos(self) -> Optional[Dict[str, Any]]:
        """Detect UltraOS environment"""
        if self.platform_info.platform_type == "ultraos":
            return {
                'is_ultraos': True,
                'ultraos_version': self.platform_info.release,
                'optimization_level': 'maximum',
                'supports_native_execution': True,
                'memory_model': 'ultra_optimized'
            }
        return None
    
    def _detect_android(self) -> Optional[Dict[str, Any]]:
        """Detect Android environment"""
        if self.platform_info.platform_type == "android" or sys.platform.startswith('android'):
            return {
                'is_android': True,
                'api_level': self._get_android_api_level(),
                'supports_jit': True,
                'memory_model': 'mobile_restricted',
                'battery_aware': True
            }
        return None
    
    def _detect_ios(self) -> Optional[Dict[str, Any]]:
        """Detect iOS environment"""
        if self.platform_info.platform_type == "ios" or sys.platform.startswith('ios'):
            return {
                'is_ios': True,
                'ios_version': self.platform_info.version,
                'supports_aot': True,
                'memory_model': 'mobile_restricted',
                'sandboxed': True
            }
        return None
    
    def _detect_embedded(self) -> Optional[Dict[str, Any]]:
        """Detect embedded system"""
        if (self.platform_info.platform_type == "embedded" or 
            os.environ.get('TARGET_ARCH') or 
            os.environ.get('BOARD')):
            
            return {
                'is_embedded': True,
                'rtos': self._detect_rtos(),
                'memory_model': 'embedded',
                'real_time_capable': True,
                'interrupt_handling': True
            }
        return None
    
    def _detect_webassembly(self) -> Optional[Dict[str, Any]]:
        """Detect WebAssembly environment"""
        if self.platform_info.platform_type == "webassembly":
            try:
                import js
                return {
                    'is_webassembly': True,
                    'wasm_version': self._get_wasm_version(),
                    'supports_simd': self._check_wasm_simd(),
                    'supports_threads': self._check_wasm_threads(),
                    'memory_model': 'browser_limited'
                }
            except ImportError:
                pass
        return None
    
    def _get_android_api_level(self) -> int:
        """Get Android API level"""
        try:
            import android.os
            return android.os.Build.VERSION.SDK_INT
        except ImportError:
            return 21  # Default to Lollipop
    
    def _detect_rtos(self) -> str:
        """Detect RTOS type"""
        # Check for common RTOS indicators
        if os.path.exists('/proc/rtt'):
            return 'FreeRTOS'
        elif os.path.exists('/sys/kernel/rtcfg'):
            return 'RT-Linux'
        elif 'ZEPHYR' in os.environ:
            return 'Zephyr'
        else:
            return 'Unknown'
    
    def _get_wasm_version(self) -> str:
        """Get WebAssembly version"""
        try:
            import js
            return '1.0'  # JS WASM API version
        except ImportError:
            return '1.0'
    
    def _check_wasm_simd(self) -> bool:
        """Check WebAssembly SIMD support"""
        try:
            import js
            return bool(js.WebAssembly and js.WebAssembly.validate(js.Uint8Array.new([0, 97, 115, 109, 1, 0, 0, 0, 1, 4, 1, 96, 0, 0, 3, 2, 1, 0, 10, 9, 1, 7, 0, 65, 0, 254, 15, 26, 11])))
        except Exception:
            return False
    
    def _check_wasm_threads(self) -> bool:
        """Check WebAssembly threads support"""
        try:
            import js
            return hasattr(js, 'SharedArrayBuffer')
        except Exception:
            return False
    
    def _determine_optimization_level(self) -> str:
        """Determine appropriate optimization level"""
        if self.platform_info.platform_type == "ultraos":
            return "maximum"
        elif self.platform_info.platform_type in ["windows", "macos", "linux"]:
            return "high"
        elif self.platform_info.platform_type in ["android", "ios"]:
            return "mobile_optimized"
        elif self.platform_info.platform_type == "webassembly":
            return "wasm_optimized"
        elif self.platform_info.platform_type == "embedded":
            return "embedded_optimized"
        else:
            return "standard"
    
    def _get_compilation_target(self) -> str:
        """Get compilation target for this platform"""
        platform = self.platform_info.platform_type
        arch = self.platform_info.architecture
        
        target_mapping = {
            "ultraos": "ultraos",
            "windows": "windows",
            "macos": "macos",
            "linux": "linux",
            "android": "android",
            "ios": "ios",
            "webassembly": "wasm32",
            "embedded": f"embedded-{arch}"
        }
        
        return target_mapping.get(platform, "unknown")
    
    def _get_runtime_constraints(self) -> Dict[str, Any]:
        """Get runtime constraints for this platform"""
        constraints = {
            'max_memory_mb': 65536,  # Default 64GB
            'max_threads': 64,
            'startup_time_budget_ms': 100,
            'stack_size_kb': 8192,
            'heap_size_mb': 16384,
            'allows_dynamically_linked_libs': True,
            'supports_jit': True,
            'supports_aot': True
        }
        
        platform = self.platform_info.platform_type
        
        if platform == "android":
            constraints.update({
                'max_memory_mb': 4096,
                'max_threads': 8,
                'startup_time_budget_ms': 150,
                'stack_size_kb': 1024,
                'heap_size_mb': 512,
                'allows_dynamically_linked_libs': False,
                'supports_jit': True,
                'supports_aot': True
            })
        elif platform == "ios":
            constraints.update({
                'max_memory_mb': 8192,
                'max_threads': 8,
                'startup_time_budget_ms': 120,
                'stack_size_kb': 1024,
                'heap_size_mb': 1024,
                'allows_dynamically_linked_libs': False,
                'supports_jit': False,
                'supports_aot': True
            })
        elif platform == "webassembly":
            constraints.update({
                'max_memory_mb': 1024,
                'max_threads': 4,
                'startup_time_budget_ms': 200,
                'stack_size_kb': 512,
                'heap_size_mb': 256,
                'allows_dynamically_linked_libs': False,
                'supports_jit': False,
                'supports_aot': True
            })
        elif platform == "embedded":
            constraints.update({
                'max_memory_mb': 64,
                'max_threads': 16,
                'startup_time_budget_ms': 10,
                'stack_size_kb': 64,
                'heap_size_mb': 8,
                'allows_dynamically_linked_libs': False,
                'supports_jit': False,
                'supports_aot': True
            })
        
        return constraints


class ConditionalCompilation:
    """Conditional compilation based on platform detection"""
    
    def __init__(self, platform_detection: Dict[str, Any]):
        self.platform_info = platform_detection
        self.compilation_conditions = self._build_compilation_conditions()
    
    def _build_compilation_conditions(self) -> Dict[str, bool]:
        """Build platform-specific compilation conditions"""
        platform = self.platform_info.get('platform', 'unknown')
        features = self.platform_info.get('features', {})
        
        return {
            # Platform conditions
            'ULTRAOS': platform == 'ultraos',
            'WINDOWS': platform == 'windows',
            'MACOS': platform == 'macos',
            'LINUX': platform == 'linux',
            'ANDROID': platform == 'android',
            'IOS': platform == 'ios',
            'WEBASSEMBLY': platform == 'webassembly',
            'EMBEDDED': platform == 'embedded',
            
            # Architecture conditions
            'X86_64': self.platform_info.get('architecture') == 'x86_64',
            'ARM64': self.platform_info.get('architecture') == 'arm64',
            'ARM32': self.platform_info.get('architecture') == 'arm32',
            'RISCV64': self.platform_info.get('architecture') == 'riscv64',
            'WEBASSEMBLY_ARCH': self.platform_info.get('architecture') == 'webassembly',
            
            # Feature conditions
            'HAS_GUI': features.get('has_gui', False),
            'HAS_NETWORK': features.get('has_network', False),
            'HAS_FILESYSTEM': features.get('has_filesystem', True),
            'HAS_THREADS': features.get('has_threads', True),
            'IS_64BIT': features.get('has_64bit', False),
            'IS_MOBILE': features.get('is_mobile', False),
            'IS_EMBEDDED': features.get('is_embedded', False),
            'IS_WEB': features.get('is_web', False),
            
            # Graphics API conditions
            'SUPPORTS_OPENGL': features.get('supports_opengl', False),
            'SUPPORTS_VULKAN': features.get('supports_vulkan', False),
            'SUPPORTS_METAL': features.get('supports_metal', False),
            'SUPPORTS_DIRECTX': features.get('supports_directx', False),
            
            # Optimization conditions
            'MAXIMUM_OPTIMIZATION': self.platform_info.get('optimization_level') == 'maximum',
            'HIGH_OPTIMIZATION': self.platform_info.get('optimization_level') == 'high',
            'MOBILE_OPTIMIZATION': self.platform_info.get('optimization_level') == 'mobile_optimized',
            'WASM_OPTIMIZATION': self.platform_info.get('optimization_level') == 'wasm_optimized',
            'EMBEDDED_OPTIMIZATION': self.platform_info.get('optimization_level') == 'embedded_optimized',
        }
    
    def should_compile(self, condition: str) -> bool:
        """Check if a conditional compilation block should be included"""
        return self.compilation_conditions.get(condition, False)
    
    def get_active_conditions(self) -> List[str]:
        """Get list of active compilation conditions"""
        return [key for key, value in self.compilation_conditions.items() if value]
    
    def generate_platform_config(self) -> Dict[str, Any]:
        """Generate platform-specific configuration"""
        return {
            'platform': self.platform_info,
            'compilation_conditions': self.compilation_conditions,
            'active_conditions': self.get_active_conditions(),
            'target_triple': self._get_target_triple(),
            'compiler_flags': self._get_compiler_flags(),
            'linker_flags': self._get_linker_flags(),
            'runtime_libs': self._get_runtime_libraries()
        }
    
    def _get_target_triple(self) -> str:
        """Get LLVM/Clang target triple"""
        platform = self.platform_info.get('platform', 'unknown')
        arch = self.platform_info.get('architecture', 'unknown')
        
        if platform == 'windows':
            return f"{arch}-pc-windows-msvc"
        elif platform == 'macos':
            return f"{arch}-apple-darwin"
        elif platform == 'ios':
            return f"{arch}-apple-ios"
        elif platform == 'android':
            return f"{arch}-linux-android"
        elif platform == 'linux':
            return f"{arch}-linux-gnu"
        elif platform == 'webassembly':
            return "wasm32-unknown-unknown"
        elif platform == 'embedded':
            return f"{arch}-none-eabi"
        else:
            return f"{arch}-unknown-unknown"
    
    def _get_compiler_flags(self) -> List[str]:
        """Get platform-specific compiler flags"""
        flags = []
        platform = self.platform_info.get('platform', 'unknown')
        arch = self.platform_info.get('architecture', 'unknown')
        
        # Optimization flags
        opt_level = self.platform_info.get('optimization_level', 'standard')
        if opt_level == 'maximum':
            flags.extend(['-O3', '-march=native', '-mtune=native'])
        elif opt_level == 'high':
            flags.extend(['-O2', '-march=native'])
        elif opt_level == 'mobile_optimized':
            flags.extend(['-O2', '-ffast-math', '-funroll-loops'])
        elif opt_level == 'wasm_optimized':
            flags.extend(['-O3', '-msimd128', '-mbulk-memory'])
        elif opt_level == 'embedded_optimized':
            flags.extend(['-Os', '-ffunction-sections', '-fdata-sections'])
        
        # Platform-specific flags
        if platform == 'windows':
            flags.extend(['-DWIN32', '-DUNICODE', '-D_UNICODE'])
        elif platform == 'macos':
            flags.extend(['-DMACOSX', '-framework', 'CoreFoundation'])
        elif platform == 'ios':
            flags.extend(['-DIOS', '-fembed-bitcode'])
        elif platform == 'android':
            flags.extend(['-DANDROID', '-fPIC'])
        elif platform == 'webassembly':
            flags.extend(['-DWEBASSEMBLY', '-s', 'ALLOW_MEMORY_GROWTH=1'])
        elif platform == 'embedded':
            flags.extend(['-DEMBEDDED', '-nostartfiles', '-ffreestanding'])
        
        # Architecture-specific flags
        if arch == 'arm64':
            flags.extend(['-march=armv8-a'])
        elif arch == 'arm32':
            flags.extend(['-march=armv7-a'])
        elif arch == 'riscv64':
            flags.extend(['-march=rv64gc'])
        
        return flags
    
    def _get_linker_flags(self) -> List[str]:
        """Get platform-specific linker flags"""
        flags = []
        platform = self.platform_info.get('platform', 'unknown')
        
        if platform == 'windows':
            flags.extend(['-lkernel32', '-luser32', '-lgdi32'])
        elif platform == 'macos':
            flags.extend(['-framework', 'Cocoa', '-framework', 'IOKit'])
        elif platform == 'ios':
            flags.extend(['-framework', 'UIKit', '-framework', 'Foundation'])
        elif platform == 'android':
            flags.extend(['-llog', '-landroid'])
        elif platform == 'webassembly':
            flags.extend(['-s', 'MODULARIZE=1', '-s', 'EXPORT_NAME=NexusLang'])
        elif platform == 'embedded':
            flags.extend(['-nostartfiles', '-nodefaultlibs'])
        
        return flags
    
    def _get_runtime_libraries(self) -> List[str]:
        """Get required runtime libraries"""
        libs = ['nexuslang_runtime']
        platform = self.platform_info.get('platform', 'unknown')
        
        if platform == 'windows':
            libs.extend(['msvcrt', 'kernel32'])
        elif platform == 'macos':
            libs.extend(['System', 'CoreFoundation'])
        elif platform == 'android':
            libs.extend(['log', 'android'])
        elif platform == 'ios':
            libs.extend(['Foundation', 'UIKit'])
        
        return libs


# Utility functions
def detect_and_configure() -> Dict[str, Any]:
    """Detect platform and generate configuration"""
    detector = PlatformDetector()
    platform_info = detector.detect_platform()
    compiler = ConditionalCompilation(platform_info)
    
    return {
        'platform_info': platform_info,
        'compilation_config': compiler.generate_platform_config()
    }


def save_platform_config(config: Dict[str, Any], output_file: str):
    """Save platform configuration to file"""
    with open(output_file, 'w') as f:
        json.dump(config, f, indent=2)


if __name__ == "__main__":
    # Demo platform detection
    print("=== NexusLang Platform Detection Demo ===")
    
    config = detect_and_configure()
    platform_info = config['platform_info']
    compilation_config = config['compilation_config']
    
    print(f"Detected platform: {platform_info['platform']}")
    print(f"Architecture: {platform_info['architecture']}")
    print(f"Optimization level: {platform_info['optimization_level']}")
    print(f"Target triple: {compilation_config['target_triple']}")
    
    print("\nActive compilation conditions:")
    for condition in compilation_config['active_conditions']:
        print(f"  {condition}")
    
    print(f"\nCompiler flags: {compilation_config['compiler_flags']}")
    print(f"Linker flags: {compilation_config['linker_flags']}")
    
    # Save configuration
    save_platform_config(config, '/workspace/nexuslang/platform_config.json')
    print("\nConfiguration saved to platform_config.json")