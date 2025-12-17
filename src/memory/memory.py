"""
NexusLang Memory Management
Region-based allocation with automatic cleanup
"""

from typing import Dict, List, Optional, Any, TypeVar, Generic
from dataclasses import dataclass
from enum import Enum, auto
import weakref
import gc


T = TypeVar('T')


class MemoryType(Enum):
    """Types of memory regions"""
    GLOBAL = auto()      # Global scope
    FUNCTION = auto()    # Function local scope
    BLOCK = auto()       # Block scope (if/while/for)
    TEMPORARY = auto()   # Temporary expressions
    HEAP = auto()        # Long-lived objects


@dataclass
class Allocation:
    """Represents a memory allocation"""
    address: int
    size: int
    data: Any
    memory_type: MemoryType
    region_name: str
    allocation_time: float
    last_access: float
    
    def __repr__(self) -> str:
        return f"Allocation(addr={self.address}, size={self.size}, type={self.memory_type.name})"


class Region:
    """Memory region for automatic cleanup"""
    
    def __init__(self, name: str, memory_type: MemoryType, parent: Optional['Region'] = None):
        self.name = name
        self.memory_type = memory_type
        self.parent = parent
        self.allocations: Dict[int, Allocation] = {}
        self.children: List['Region'] = []
        self.size_limit = 1024 * 1024  # 1MB default limit
        self.current_size = 0
        self.allocation_counter = 0
        self.created_at = 0.0  # Will be set by MemoryManager
        self.is_active = True
        
        # Add to parent if provided
        if parent:
            parent.children.append(self)
    
    def allocate(self, size: int, data: Any, memory_type: MemoryType) -> int:
        """Allocate memory in this region"""
        if not self.is_active:
            raise RuntimeError(f"Cannot allocate in inactive region: {self.name}")
        
        if self.current_size + size > self.size_limit:
            raise MemoryError(f"Region {self.name} size limit exceeded")
        
        self.allocation_counter += 1
        address = self.allocation_counter
        
        import time
        allocation = Allocation(
            address=address,
            size=size,
            data=data,
            memory_type=memory_type,
            region_name=self.name,
            allocation_time=time.time(),
            last_access=time.time()
        )
        
        self.allocations[address] = allocation
        self.current_size += size
        
        return address
    
    def deallocate(self, address: int) -> bool:
        """Deallocate memory at the given address"""
        if address in self.allocations:
            allocation = self.allocations.pop(address)
            self.current_size -= allocation.size
            return True
        return False
    
    def get_allocation(self, address: int) -> Optional[Allocation]:
        """Get allocation at the given address"""
        allocation = self.allocations.get(address)
        if allocation:
            import time
            allocation.last_access = time.time()
        return allocation
    
    def get_size(self) -> int:
        """Get current size of region"""
        return self.current_size
    
    def get_allocation_count(self) -> int:
        """Get number of allocations in region"""
        return len(self.allocations)
    
    def clear(self) -> None:
        """Clear all allocations in this region"""
        for allocation in self.allocations.values():
            self._cleanup_allocation(allocation)
        self.allocations.clear()
        self.current_size = 0
    
    def _cleanup_allocation(self, allocation: Allocation) -> None:
        """Clean up a single allocation"""
        try:
            # Call cleanup method if available
            if hasattr(allocation.data, '__del__'):
                allocation.data.__del__()
            elif hasattr(allocation.data, 'cleanup'):
                allocation.data.cleanup()
        except Exception:
            pass  # Ignore cleanup errors
    
    def is_empty(self) -> bool:
        """Check if region is empty"""
        return len(self.allocations) == 0
    
    def get_memory_summary(self) -> Dict[str, Any]:
        """Get summary of region memory usage"""
        return {
            'name': self.name,
            'type': self.memory_type.name,
            'size': self.current_size,
            'allocations': len(self.allocations),
            'limit': self.size_limit,
            'utilization': (self.current_size / self.size_limit) * 100 if self.size_limit > 0 else 0,
            'is_active': self.is_active,
            'children': len(self.children)
        }
    
    def __repr__(self) -> str:
        return f"Region({self.name}, {self.memory_type.name}, {len(self.allocations)} allocations)"


class MemoryManager:
    """Memory manager for region-based allocation"""
    
    def __init__(self):
        self.regions: List[Region] = []
        self.address_to_region: Dict[int, Region] = {}
        self.global_region: Optional[Region] = None
        self.total_allocated = 0
        self.max_allocated = 0
        self.allocation_stats = {
            'total_allocations': 0,
            'total_freed': 0,
            'peak_usage': 0,
            'current_usage': 0
        }
        
        import time
        self.creation_time = time.time()
        
        # Create global region
        self.global_region = self.create_region("global", MemoryType.GLOBAL)
    
    def create_region(self, name: str, memory_type: MemoryType, 
                     size_limit: Optional[int] = None, 
                     parent: Optional[Region] = None) -> Region:
        """Create a new memory region"""
        region = Region(name, memory_type, parent)
        region.created_at = self.creation_time
        
        if size_limit:
            region.size_limit = size_limit
        
        self.regions.append(region)
        return region
    
    def allocate(self, data: Any, memory_type: MemoryType, 
                region_name: Optional[str] = None) -> int:
        """Allocate memory for data in a region"""
        import sys
        
        # Estimate size (rough approximation)
        size = sys.getsizeof(data)
        if hasattr(data, '__len__'):
            try:
                size = len(data) * sys.getsizeof(data[0]) if len(data) > 0 else sys.getsizeof(data)
            except:
                pass
        
        # Find or create region
        region = None
        if region_name:
            region = self._find_region(region_name)
            if not region:
                region = self.create_region(region_name, memory_type)
        else:
            # Create new region for this allocation
            region_name = f"alloc_{len(self.regions)}"
            region = self.create_region(region_name, memory_type)
        
        # Allocate in region
        address = region.allocate(size, data, memory_type)
        self.address_to_region[address] = region
        
        # Update statistics
        self.allocation_stats['total_allocations'] += 1
        self.allocation_stats['current_usage'] += size
        self.total_allocated += size
        
        if self.allocation_stats['current_usage'] > self.allocation_stats['peak_usage']:
            self.allocation_stats['peak_usage'] = self.allocation_stats['current_usage']
        
        if self.total_allocated > self.max_allocated:
            self.max_allocated = self.total_allocated
        
        return address
    
    def deallocate(self, address: int) -> bool:
        """Deallocate memory at the given address"""
        if address in self.address_to_region:
            region = self.address_to_region[address]
            allocation = region.get_allocation(address)
            
            if allocation and region.deallocate(address):
                self.address_to_region.pop(address)
                
                # Update statistics
                self.allocation_stats['total_freed'] += 1
                self.allocation_stats['current_usage'] -= allocation.size
                self.total_allocated -= allocation.size
                
                return True
        
        return False
    
    def get_allocation(self, address: int) -> Optional[Allocation]:
        """Get allocation at the given address"""
        if address in self.address_to_region:
            region = self.address_to_region[address]
            return region.get_allocation(address)
        return None
    
    def cleanup_region(self, region: Region) -> None:
        """Clean up a region and all its children"""
        if region in self.regions:
            # Clean up children first
            for child in region.children[:]:  # Copy list to avoid modification during iteration
                self.cleanup_region(child)
            
            # Clean up this region
            region.clear()
            self.regions.remove(region)
            
            # Remove address mappings
            addresses_to_remove = []
            for addr, reg in self.address_to_region.items():
                if reg == region:
                    addresses_to_remove.append(addr)
            
            for addr in addresses_to_remove:
                self.address_to_region.pop(addr, None)
    
    def cleanup_all(self) -> None:
        """Clean up all regions"""
        for region in self.regions[:]:  # Copy list to avoid modification during iteration
            if region != self.global_region:  # Don't clean up global region
                self.cleanup_region(region)
    
    def _find_region(self, name: str) -> Optional[Region]:
        """Find a region by name"""
        for region in self.regions:
            if region.name == name:
                return region
        return None
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get comprehensive memory statistics"""
        return {
            'total_regions': len(self.regions),
            'active_regions': len([r for r in self.regions if r.is_active]),
            'total_allocated': self.total_allocated,
            'current_usage': self.allocation_stats['current_usage'],
            'peak_usage': self.allocation_stats['peak_usage'],
            'total_allocations': self.allocation_stats['total_allocations'],
            'total_freed': self.allocation_stats['total_freed'],
            'allocation_efficiency': (self.allocation_stats['total_freed'] / 
                                    max(1, self.allocation_stats['total_allocations'])) * 100,
            'regions': [region.get_memory_summary() for region in self.regions]
        }
    
    def print_memory_report(self) -> None:
        """Print a detailed memory report"""
        stats = self.get_memory_stats()
        
        print("=" * 60)
        print("NEXUSLANG MEMORY REPORT")
        print("=" * 60)
        print(f"Total Regions: {stats['total_regions']}")
        print(f"Active Regions: {stats['active_regions']}")
        print(f"Current Usage: {stats['current_usage']:,} bytes")
        print(f"Peak Usage: {stats['peak_usage']:,} bytes")
        print(f"Total Allocations: {stats['total_allocations']}")
        print(f"Total Freed: {stats['total_freed']}")
        print(f"Allocation Efficiency: {stats['allocation_efficiency']:.1f}%")
        print()
        
        print("REGION DETAILS:")
        print("-" * 60)
        for region_info in stats['regions']:
            print(f"Name: {region_info['name']}")
            print(f"  Type: {region_info['type']}")
            print(f"  Size: {region_info['size']:,} / {region_info['limit']:,} bytes")
            print(f"  Allocations: {region_info['allocations']}")
            print(f"  Utilization: {region_info['utilization']:.1f}%")
            print(f"  Children: {region_info['children']}")
            print(f"  Active: {region_info['is_active']}")
            print()
    
    def force_garbage_collection(self) -> None:
        """Force garbage collection of unreachable objects"""
        collected = gc.collect()
        print(f"Garbage collection freed {collected} objects")
    
    def verify_memory_integrity(self) -> bool:
        """Verify memory integrity (check for leaks, corruption)"""
        issues = []
        
        # Check for address inconsistencies
        for address, region in self.address_to_region.items():
            if address not in region.allocations:
                issues.append(f"Address {address} maps to region but not found in allocations")
        
        # Check for orphaned allocations
        for region in self.regions:
            for address, allocation in region.allocations.items():
                if allocation.region_name != region.name:
                    issues.append(f"Allocation {address} has wrong region name")
        
        # Check for size inconsistencies
        calculated_size = sum(region.current_size for region in self.regions)
        if calculated_size != self.allocation_stats['current_usage']:
            issues.append(f"Size mismatch: calculated {calculated_size}, stats show {self.allocation_stats['current_usage']}")
        
        if issues:
            print("MEMORY INTEGRITY ISSUES FOUND:")
            for issue in issues:
                print(f"  - {issue}")
            return False
        else:
            print("Memory integrity check passed")
            return True


# Memory profiling utilities
class MemoryProfiler:
    """Memory profiler for NexusLang programs"""
    
    def __init__(self, memory_manager: MemoryManager):
        self.memory_manager = memory_manager
        self.snapshots: List[Dict[str, Any]] = []
    
    def take_snapshot(self, label: str) -> None:
        """Take a memory snapshot"""
        snapshot = {
            'label': label,
            'stats': self.memory_manager.get_memory_stats(),
            'timestamp': self.memory_manager.creation_time
        }
        self.snapshots.append(snapshot)
    
    def print_comparison(self) -> None:
        """Print comparison between snapshots"""
        if len(self.snapshots) < 2:
            print("Need at least 2 snapshots for comparison")
            return
        
        print("MEMORY PROFILING COMPARISON")
        print("=" * 50)
        
        for i, snapshot in enumerate(self.snapshots):
            print(f"\nSnapshot {i + 1}: {snapshot['label']}")
            stats = snapshot['stats']
            print(f"  Current Usage: {stats['current_usage']:,} bytes")
            print(f"  Allocations: {stats['total_allocations']}")
            print(f"  Peak Usage: {stats['peak_usage']:,} bytes")
        
        if len(self.snapshots) >= 2:
            first = self.snapshots[0]['stats']
            last = self.snapshots[-1]['stats']
            
            usage_diff = last['current_usage'] - first['current_usage']
            alloc_diff = last['total_allocations'] - first['total_allocations']
            
            print(f"\nCHANGES:")
            print(f"  Usage Change: {usage_diff:+,} bytes")
            print(f"  Allocation Change: {alloc_diff:+,}")
            
            if usage_diff > 0:
                print(f"  ⚠️  Potential memory leak detected")
            else:
                print(f"  ✅ Memory usage decreased")


# Safe memory wrapper
class SafeMemory:
    """Wrapper for automatic memory management"""
    
    def __init__(self, memory_manager: MemoryManager):
        self.memory_manager = memory_manager
        self.managed_objects: Dict[int, Any] = {}
    
    def store(self, obj: T) -> int:
        """Store object and return address"""
        address = self.memory_manager.allocate(obj, MemoryType.HEAP)
        self.managed_objects[address] = obj
        return address
    
    def retrieve(self, address: int) -> Optional[T]:
        """Retrieve object by address"""
        allocation = self.memory_manager.get_allocation(address)
        return allocation.data if allocation else None
    
    def release(self, address: int) -> bool:
        """Release object and remove from management"""
        if address in self.managed_objects:
            del self.managed_objects[address]
        return self.memory_manager.deallocate(address)
    
    def auto_cleanup(self) -> None:
        """Automatically clean up unreachable objects"""
        # This is a simplified version - in practice, would use weak references
        # and proper object tracking
        pass


if __name__ == "__main__":
    # Test the memory management system
    memory_manager = MemoryManager()
    
    # Test allocations
    print("Testing Memory Management System")
    print("=" * 40)
    
    # Create test data
    data1 = [1, 2, 3, 4, 5]
    data2 = "Hello, World!"
    data3 = {"key": "value", "number": 42}
    
    # Allocate in different regions
    addr1 = memory_manager.allocate(data1, MemoryType.FUNCTION, "test_function")
    addr2 = memory_manager.allocate(data2, MemoryType.BLOCK, "test_block")
    addr3 = memory_manager.allocate(data3, MemoryType.TEMPORARY, "test_temp")
    
    print(f"Allocated data1 at address {addr1}")
    print(f"Allocated data2 at address {addr2}")
    print(f"Allocated data3 at address {addr3}")
    
    # Test retrieval
    print(f"\nRetrieved data1: {memory_manager.get_allocation(addr1).data}")
    print(f"Retrieved data2: {memory_manager.get_allocation(addr2).data}")
    print(f"Retrieved data3: {memory_manager.get_allocation(addr3).data}")
    
    # Print memory report
    memory_manager.print_memory_report()
    
    # Test deallocation
    print(f"\nDeallocating addresses...")
    memory_manager.deallocate(addr1)
    memory_manager.deallocate(addr2)
    memory_manager.deallocate(addr3)
    
    memory_manager.print_memory_report()
    
    # Test integrity
    memory_manager.verify_memory_integrity()