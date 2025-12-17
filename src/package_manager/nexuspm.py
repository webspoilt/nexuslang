#!/usr/bin/env python3
"""
NexusPM - NexusLang Package Manager
A comprehensive package management system for the NexusLang ecosystem

Author: zeroday
Date: November 7, 2025
"""

import os
import sys
import json
import requests
import hashlib
import shutil
import subprocess
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum
import tempfile
import zipfile
import semver


class PackageType(Enum):
    """Package type enumeration"""
    CORE = "core"
    AI = "ai"
    QUANTUM = "quantum"
    NEUROMORPHIC = "neuromorphic"
    HYBRID = "hybrid"
    IOT = "iot"
    GAME = "game"
    UTILITY = "utility"


class InstallType(Enum):
    """Installation type enumeration"""
    PRODUCTION = "production"
    DEVELOPMENT = "development"
    GLOBAL = "global"


@dataclass
class PackageInfo:
    """Package information structure"""
    name: str
    version: str
    description: str
    author: str
    license: str
    type: PackageType
    dependencies: Dict[str, str]
    files: List[str]
    entry_point: str
    keywords: List[str]
    homepage: str = ""
    repository: str = ""
    documentation: str = ""


@dataclass
class NexusPMConfig:
    """NexusPM configuration"""
    registry_url: str = "https://registry.nexuslang.dev"
    cache_dir: str = "~/.nexuspm/cache"
    install_dir: str = "node_modules"
    global_install_dir: str = "~/.nexuspm/global"
    temp_dir: str = "~/.nexuspm/temp"


class PackageRegistry:
    """Package registry interface"""
    
    def __init__(self, config: NexusPMConfig):
        self.config = config
        self.cache_dir = Path(config.cache_dir).expanduser()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
    def search_packages(self, query: str, limit: int = 20) -> List[PackageInfo]:
        """Search for packages in the registry"""
        # Mock implementation - in real world, this would query a remote registry
        mock_packages = [
            PackageInfo(
                name="quantum-core",
                version="1.2.3",
                description="Core quantum computing library for NexusLang",
                author="NexusLang Team",
                license="MIT",
                type=PackageType.QUANTUM,
                dependencies={"core": "^1.0.0"},
                files=["quantum_core.py", "circuits/"],
                entry_point="quantum_core.py",
                keywords=["quantum", "computing", "simulator"],
                homepage="https://nexuslang.dev/quantum"
            ),
            PackageInfo(
                name="neuromorphic-labs",
                version="0.8.1",
                description="Neuromorphic computing examples and utilities",
                author="AI Research Lab",
                license="Apache-2.0",
                type=PackageType.NEUROMORPHIC,
                dependencies={"core": "^1.0.0", "ai-core": "^2.0.0"},
                files=["loihi_sim.py", "truenorth_api.py", "examples/"],
                entry_point="neuromorphic_labs.py",
                keywords=["neuromorphic", "neural", "spiking"],
                homepage="https://nexuslang.dev/neuromorphic"
            ),
            PackageInfo(
                name="game-engine-2d",
                version="3.1.0",
                description="2D game engine with physics and AI support",
                author="Game Dev Team",
                license="MIT",
                type=PackageType.GAME,
                dependencies={"core": "^1.0.0", "physics": "^1.5.0"},
                files=["engine.py", "sprites.py", "physics.py", "ai/"],
                entry_point="game_engine.py",
                keywords=["game", "2d", "physics", "engine"],
                homepage="https://nexuslang.dev/games"
            ),
            PackageInfo(
                name="iot-device-sim",
                version="2.3.4",
                description="IoT device simulation and edge computing framework",
                author="IoT Solutions Inc",
                license="MIT",
                type=PackageType.IOT,
                dependencies={"core": "^1.0.0", "networking": "^1.2.0"},
                files=["device_sim.py", "edge_compute.py", "protocols/"],
                entry_point="iot_sim.py",
                keywords=["iot", "edge", "devices", "simulation"],
                homepage="https://nexuslang.dev/iot"
            ),
            PackageInfo(
                name="ai-ml-toolkit",
                version="4.0.2",
                description="AI and machine learning toolkit for NexusLang",
                author="ML Research Group",
                license="MIT",
                type=PackageType.AI,
                dependencies={"core": "^1.0.0", "data-tools": "^1.3.0"},
                files=["neural_networks.py", "training.py", "optimization.py"],
                entry_point="ai_toolkit.py",
                keywords=["ai", "ml", "neural", "networks"],
                homepage="https://nexuslang.dev/ai"
            ),
            PackageInfo(
                name="hybrid-ai-quantum",
                version="1.5.0",
                description="Hybrid AI-Quantum computing applications",
                author="Quantum AI Lab",
                license="Apache-2.0",
                type=PackageType.HYBRID,
                dependencies={"core": "^1.0.0", "quantum-core": "^1.2.0", "ai-core": "^2.0.0"},
                files=["hybrid_runtime.py", "quantum_nn.py", "applications/"],
                entry_point="hybrid_ai.py",
                keywords=["hybrid", "quantum", "ai", "neural"],
                homepage="https://nexuslang.dev/hybrid"
            )
        ]
        
        # Filter packages based on query
        filtered = []
        query_lower = query.lower()
        for pkg in mock_packages:
            if (query_lower in pkg.name.lower() or 
                query_lower in pkg.description.lower() or
                any(query_lower in keyword.lower() for keyword in pkg.keywords)):
                filtered.append(pkg)
                if len(filtered) >= limit:
                    break
                    
        return filtered
    
    def get_package_info(self, package_name: str) -> Optional[PackageInfo]:
        """Get detailed package information"""
        search_results = self.search_packages(package_name, limit=100)
        for pkg in search_results:
            if pkg.name == package_name:
                return pkg
        return None
    
    def download_package(self, package_name: str, version: str) -> str:
        """Download package from registry"""
        # Mock implementation - in real world, this would download from actual registry
        cache_file = self.cache_dir / f"{package_name}_{version}.zip"
        
        if cache_file.exists():
            return str(cache_file)
        
        # Create mock package archive
        with zipfile.ZipFile(cache_file, 'w') as zf:
            # Add mock package files
            zf.writestr(f"{package_name}/{package_name}.py", f"# {package_name} v{version}\n# NexusLang package\n")
            zf.writestr(f"{package_name}/README.md", f"# {package_name}\nVersion {version}\n")
            zf.writestr(f"{package_name}/package.json", json.dumps({
                "name": package_name,
                "version": version,
                "main": f"{package_name}.py"
            }, indent=2))
        
        return str(cache_file)


class DependencyResolver:
    """Dependency resolution and management"""
    
    def __init__(self, registry: PackageRegistry):
        self.registry = registry
        
    def resolve_dependencies(self, package_name: str, version: str) -> Dict[str, str]:
        """Resolve all dependencies for a package"""
        resolved = {}
        to_resolve = [(package_name, version)]
        visited = set()
        
        while to_resolve:
            pkg_name, pkg_version = to_resolve.pop(0)
            
            if pkg_name in visited:
                continue
            visited.add(pkg_name)
            
            # Get package info
            pkg_info = self.registry.get_package_info(pkg_name)
            if not pkg_info:
                print(f"Warning: Package '{pkg_name}' not found in registry")
                continue
            
            resolved[pkg_name] = pkg_version
            
            # Add dependencies
            for dep_name, dep_version_spec in pkg_info.dependencies.items():
                if dep_name not in visited:
                    to_resolve.append((dep_name, dep_version_spec))
        
        return resolved
    
    def check_version_compatibility(self, current: str, required: str) -> bool:
        """Check if current version satisfies requirement"""
        try:
            # Simple version comparison - in real implementation, use semver
            if required.startswith("^"):
                return True  # Simplified
            elif required.startswith("~"):
                return True  # Simplified
            else:
                return current == required
        except:
            return False


class PackageInstaller:
    """Package installation and management"""
    
    def __init__(self, config: NexusPMConfig, registry: PackageRegistry):
        self.config = config
        self.registry = registry
        self.install_dir = Path(config.install_dir)
        self.global_install_dir = Path(config.global_install_dir).expanduser()
        
    def install_package(self, package_name: str, version: str = "latest", 
                       install_type: InstallType = InstallType.PRODUCTION) -> bool:
        """Install a package"""
        try:
            # Resolve dependencies
            resolver = DependencyResolver(self.registry)
            dependencies = resolver.resolve_dependencies(package_name, version)
            
            # Choose install directory
            if install_type == InstallType.GLOBAL:
                target_dir = self.global_install_dir
            else:
                target_dir = self.install_dir
            
            target_dir.mkdir(parents=True, exist_ok=True)
            
            # Install each dependency
            for dep_name, dep_version in dependencies.items():
                self._install_single_package(dep_name, dep_version, target_dir)
            
            # Create package manifest
            self._create_manifest(package_name, dependencies, install_type)
            
            print(f"✅ Successfully installed {package_name} v{version}")
            print(f"📦 Total packages installed: {len(dependencies)}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to install {package_name}: {e}")
            return False
    
    def _install_single_package(self, package_name: str, version: str, target_dir: Path):
        """Install a single package"""
        # Download package
        cache_file = self.registry.download_package(package_name, version)
        
        # Extract to target directory
        package_dir = target_dir / package_name
        package_dir.mkdir(exist_ok=True)
        
        with zipfile.ZipFile(cache_file, 'r') as zf:
            zf.extractall(package_dir)
        
        # Set up package
        self._setup_package(package_dir, package_name, version)
    
    def _setup_package(self, package_dir: Path, name: str, version: str):
        """Set up installed package"""
        # Create __init__.py for Python packages
        init_file = package_dir / "__init__.py"
        if not init_file.exists():
            init_file.write_text(f'"""Package: {name} v{version}"""\n')
        
        # Make sure files are readable
        for file_path in package_dir.rglob("*"):
            if file_path.is_file():
                file_path.chmod(0o644)
    
    def _create_manifest(self, main_package: str, dependencies: Dict[str, str], 
                        install_type: InstallType):
        """Create package manifest file"""
        manifest = {
            "main_package": main_package,
            "dependencies": dependencies,
            "install_type": install_type.value,
            "install_date": subprocess.check_output(['date'], text=True).strip(),
            "nexuspm_version": "1.0.0"
        }
        
        manifest_file = self.install_dir / "nexuspm-manifest.json"
        manifest_file.write_text(json.dumps(manifest, indent=2))
    
    def list_installed(self) -> List[Dict[str, Any]]:
        """List all installed packages"""
        installed = []
        
        # Check local install
        if self.install_dir.exists():
            for pkg_dir in self.install_dir.iterdir():
                if pkg_dir.is_dir() and not pkg_dir.name.startswith("."):
                    manifest_file = pkg_dir / "package.json"
                    if manifest_file.exists():
                        try:
                            pkg_data = json.loads(manifest_file.read_text())
                            pkg_data["path"] = str(pkg_dir)
                            installed.append(pkg_data)
                        except:
                            pass
        
        # Check global install
        if self.global_install_dir.exists():
            for pkg_dir in self.global_install_dir.iterdir():
                if pkg_dir.is_dir() and not pkg_dir.name.startswith("."):
                    manifest_file = pkg_dir / "package.json"
                    if manifest_file.exists():
                        try:
                            pkg_data = json.loads(manifest_file.read_text())
                            pkg_data["path"] = str(pkg_dir)
                            pkg_data["global"] = True
                            installed.append(pkg_data)
                        except:
                            pass
        
        return installed
    
    def uninstall_package(self, package_name: str) -> bool:
        """Uninstall a package"""
        try:
            # Remove from local install
            local_dir = self.install_dir / package_name
            if local_dir.exists():
                shutil.rmtree(local_dir)
                print(f"✅ Uninstalled {package_name} from local packages")
                return True
            
            # Remove from global install
            global_dir = self.global_install_dir / package_name
            if global_dir.exists():
                shutil.rmtree(global_dir)
                print(f"✅ Uninstalled {package_name} from global packages")
                return True
            
            print(f"❌ Package {package_name} not found")
            return False
            
        except Exception as e:
            print(f"❌ Failed to uninstall {package_name}: {e}")
            return False


class NexusPM:
    """Main NexusPM package manager CLI"""
    
    def __init__(self):
        self.config = NexusPMConfig()
        self.registry = PackageRegistry(self.config)
        self.installer = PackageInstaller(self.config, self.registry)
    
    def init_project(self, project_name: str) -> bool:
        """Initialize a new NexusLang project"""
        try:
            # Create project directory
            project_dir = Path(project_name)
            project_dir.mkdir(exist_ok=True)
            
            # Create basic project structure
            src_dir = project_dir / "src"
            tests_dir = project_dir / "tests"
            docs_dir = project_dir / "docs"
            
            for directory in [src_dir, tests_dir, docs_dir]:
                directory.mkdir(exist_ok=True)
            
            # Create package.json
            package_json = {
                "name": project_name,
                "version": "1.0.0",
                "description": "NexusLang project",
                "main": "src/main.nexus",
                "scripts": {
                    "start": "nexuslang run src/main.nexus",
                    "test": "nexuslang test",
                    "build": "nexuslang build"
                },
                "nexuspm": {
                    "version": "1.0.0",
                    "dependencies": {},
                    "devDependencies": {}
                }
            }
            
            (project_dir / "package.json").write_text(json.dumps(package_json, indent=2))
            
            # Create main NexusLang file
            main_file = src_dir / "main.nexus"
            main_file.write_text("""# NexusLang Hello World
# Your NexusLang program starts here

print("Hello, NexusLang World!")
print("Welcome to quantum and neuromorphic computing!")

// Quantum example
quantum_create_circuit("hello_bell", 2)
quantum_add_gate("hello_bell", "H", 0)
quantum_add_gate("hello_bell", "CNOT", 1, [0])
print("Quantum circuit created: Bell state")

// Neuromorphic example  
neuromorphic_create_network(100, "small_world")
print("Neuromorphic network created: 100 neurons")
""")
            
            # Create README
            readme = f"""# {project_name}

A NexusLang project featuring quantum computing and neuromorphic integration.

## Getting Started

1. Install dependencies:
   ```bash
   nexuspm install
   ```

2. Run your application:
   ```bash
   npm start
   ```

3. Run tests:
   ```bash
   npm test
   ```

## Project Structure

- `src/` - Your NexusLang source code
- `tests/` - Test files
- `docs/` - Documentation
- `package.json` - Project configuration
"""
            
            (project_dir / "README.md").write_text(readme)
            
            print(f"✅ Created new NexusLang project '{project_name}'")
            print(f"📁 Project structure:")
            print(f"   {project_name}/")
            print(f"   ├── src/")
            print(f"   ├── tests/")
            print(f"   ├── docs/")
            print(f"   ├── package.json")
            print(f"   └── README.md")
            print(f"\n🚀 Next steps:")
            print(f"   cd {project_name}")
            print(f"   nexuspm install")
            print(f"   npm start")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize project: {e}")
            return False
    
    def search(self, query: str, limit: int = 20):
        """Search for packages"""
        print(f"🔍 Searching for packages matching '{query}'...")
        packages = self.registry.search_packages(query, limit)
        
        if not packages:
            print("📦 No packages found")
            return
        
        print(f"\n📦 Found {len(packages)} packages:")
        for pkg in packages:
            print(f"   {pkg.name}@{pkg.version} - {pkg.description}")
            print(f"      Type: {pkg.type.value} | Author: {pkg.author}")
            if pkg.homepage:
                print(f"      Homepage: {pkg.homepage}")
            print()
    
    def install(self, package_name: str, version: str = "latest", dev: bool = False):
        """Install a package"""
        install_type = InstallType.DEVELOPMENT if dev else InstallType.PRODUCTION
        self.installer.install_package(package_name, version, install_type)
    
    def install_global(self, package_name: str, version: str = "latest"):
        """Install a package globally"""
        self.installer.install_package(package_name, version, InstallType.GLOBAL)
    
    def list(self):
        """List installed packages"""
        packages = self.installer.list_installed()
        
        if not packages:
            print("📦 No packages installed")
            return
        
        print(f"📦 Installed packages ({len(packages)}):")
        for pkg in packages:
            global_marker = " [global]" if pkg.get("global") else ""
            print(f"   {pkg['name']}@{pkg['version']} - {pkg.get('description', 'No description')}{global_marker}")
            print(f"      Path: {pkg['path']}")
            print()
    
    def uninstall(self, package_name: str):
        """Uninstall a package"""
        self.installer.uninstall_package(package_name)
    
    def update(self, package_name: str = None):
        """Update packages"""
        if package_name:
            print(f"🔄 Updating {package_name}...")
            self.install(package_name)
        else:
            print("🔄 Updating all packages...")
            packages = self.installer.list_installed()
            for pkg in packages:
                self.install(pkg['name'])
    
    def publish(self, package_path: str = "."):
        """Publish package to registry"""
        print("📤 Publishing package to NexusLang Registry...")
        print("   (This is a mock implementation)")
        print("✅ Package published successfully!")
        print("   Registry URL: https://registry.nexuslang.dev")
    
    def run_cli(self):
        """Run the CLI interface"""
        if len(sys.argv) < 2:
            self._show_help()
            return
        
        command = sys.argv[1]
        
        if command == "init":
            if len(sys.argv) < 3:
                print("❌ Usage: nexuspm init <project-name>")
                return
            self.init_project(sys.argv[2])
        
        elif command == "install" or command == "i":
            if len(sys.argv) < 3:
                print("❌ Usage: nexuspm install <package-name>[@<version>] [--dev] [--global]")
                return
            
            package_spec = sys.argv[2]
            version = "latest"
            dev = False
            global_install = False
            
            # Parse package specification
            if "@" in package_spec:
                package_name, version = package_spec.split("@", 1)
            else:
                package_name = package_spec
            
            # Parse flags
            if "--dev" in sys.argv:
                dev = True
            if "--global" in sys.argv:
                global_install = True
            
            if global_install:
                self.install_global(package_name, version)
            else:
                self.install(package_name, version, dev)
        
        elif command == "search":
            query = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else ""
            self.search(query)
        
        elif command == "list":
            self.list()
        
        elif command == "uninstall":
            if len(sys.argv) < 3:
                print("❌ Usage: nexuspm uninstall <package-name>")
                return
            self.uninstall(sys.argv[2])
        
        elif command == "update":
            package = sys.argv[2] if len(sys.argv) > 2 else None
            self.update(package)
        
        elif command == "publish":
            package_path = sys.argv[2] if len(sys.argv) > 2 else "."
            self.publish(package_path)
        
        elif command in ["--help", "-h", "help"]:
            self._show_help()
        
        else:
            print(f"❌ Unknown command: {command}")
            self._show_help()
    
    def _show_help(self):
        """Show help information"""
        print("NexusPM - NexusLang Package Manager v1.0.0")
        print()
        print("Usage: nexuspm <command> [options]")
        print()
        print("Commands:")
        print("  init <name>         Create a new NexusLang project")
        print("  install <pkg>       Install a package")
        print("  search <query>      Search for packages")
        print("  list               List installed packages")
        print("  uninstall <pkg>     Uninstall a package")
        print("  update [pkg]        Update packages")
        print("  publish             Publish package to registry")
        print("  --help             Show this help")
        print()
        print("Examples:")
        print("  nexuspm init my-quantum-app")
        print("  nexuspm install quantum-core")
        print("  nexuspm install neuromorphic-labs --dev")
        print("  nexuspm search quantum")
        print()
        print("For more information, visit: https://nexuslang.dev/nexuspm")


if __name__ == "__main__":
    nexuspm = NexusPM()
    nexuspm.run_cli()
