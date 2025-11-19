#!/usr/bin/env python3
"""
Multi-threaded Value Factors Execution Script

This script executes all value factor preparation scripts in parallel using
multi-threading to maximize performance. It excludes download_assets.py and
setup.py from execution.

Usage:
    python run_all_value_factors.py [--max-workers N] [--timeout SECONDS]

Features:
    - Multi-threaded execution for parallel processing
    - Real-time progress tracking and logging
    - Comprehensive error handling and reporting
    - Execution time tracking per script
    - Summary report with success/failure statistics
"""

import os
import sys
import subprocess
import threading
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
import argparse


class ScriptExecutor:
    """Manages multi-threaded execution of value factor scripts."""
    
    def __init__(self, max_workers: int = 4, timeout: int = 3600):
        """
        Initialize the script executor.
        
        Args:
            max_workers: Maximum number of concurrent threads
            timeout: Maximum execution time per script in seconds
        """
        self.max_workers = max_workers
        self.timeout = timeout
        self.project_root = Path(__file__).parent
        self.results = {}
        self.lock = threading.Lock()
        
        # Scripts to execute (exclude utility scripts)
        self.value_factor_scripts = self._discover_scripts()
        
        # Logging setup
        self.log_file = f"execution_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
    def _discover_scripts(self) -> List[str]:
        """
        Discover all value factor preparation scripts.
        
        Returns:
            List of script filenames to execute
        """
        # Find all Python files matching the pattern for value factor scripts
        pattern_prefixes = ['007_', '008_', '009_', '010_', '013_', '014_', '015_', '020_']
        
        scripts = []
        for file in self.project_root.glob("*.py"):
            filename = file.name
            
            # Skip utility scripts
            if filename in ['download_assets.py', 'setup.py', 'run_all_value_factors.py']:
                continue
                
            # Include scripts with pattern prefixes or that contain 'prepare'
            if (any(filename.startswith(prefix) for prefix in pattern_prefixes) or 
                'prepare' in filename.lower()):
                scripts.append(filename)
        
        # Sort scripts by their numeric prefix for logical execution order
        scripts.sort(key=lambda x: x.split('_')[0] if x.split('_')[0].isdigit() else '999')
        
        return scripts
    
    def _log_message(self, message: str, level: str = "INFO") -> None:
        """
        Log message to both console and log file.
        
        Args:
            message: Message to log
            level: Log level (INFO, ERROR, WARNING)
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_message = f"[{timestamp}] {level}: {message}"
        
        # Print to console with thread-safe locking
        with self.lock:
            print(formatted_message)
            
            # Write to log file
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(formatted_message + '\n')
            except Exception:
                pass  # Don't fail if logging fails
    
    def _execute_script(self, script_name: str) -> Tuple[str, bool, str, float]:
        """
        Execute a single script and return results.
        
        Args:
            script_name: Name of the script to execute
            
        Returns:
            Tuple of (script_name, success, output/error, execution_time)
        """
        start_time = time.time()
        script_path = self.project_root / script_name
        
        self._log_message(f"Starting execution of {script_name}")
        
        try:
            # Execute script with timeout
            result = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            execution_time = time.time() - start_time
            
            if result.returncode == 0:
                self._log_message(f"✓ {script_name} completed successfully in {execution_time:.1f}s")
                return script_name, True, result.stdout, execution_time
            else:
                self._log_message(f"✗ {script_name} failed with return code {result.returncode}", "ERROR")
                return script_name, False, result.stderr, execution_time
                
        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            error_msg = f"Script timed out after {self.timeout} seconds"
            self._log_message(f"✗ {script_name} timed out after {self.timeout}s", "ERROR")
            return script_name, False, error_msg, execution_time
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Unexpected error: {str(e)}"
            self._log_message(f"✗ {script_name} failed with error: {error_msg}", "ERROR")
            return script_name, False, error_msg, execution_time
    
    def _format_duration(self, seconds: float) -> str:
        """Format duration in human-readable format."""
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = seconds % 60
            return f"{minutes}m {secs:.1f}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = seconds % 60
            return f"{hours}h {minutes}m {secs:.1f}s"
    
    def run_all_scripts(self) -> Dict[str, Dict]:
        """
        Execute all value factor scripts using multi-threading.
        
        Returns:
            Dictionary with execution results for each script
        """
        if not self.value_factor_scripts:
            self._log_message("No value factor scripts found to execute", "WARNING")
            return {}
        
        self._log_message("="*70)
        self._log_message("WifOR Value Factors - Multi-threaded Execution")
        self._log_message("="*70)
        self._log_message(f"Found {len(self.value_factor_scripts)} scripts to execute")
        self._log_message(f"Using {self.max_workers} worker threads")
        self._log_message(f"Timeout per script: {self.timeout} seconds")
        self._log_message(f"Log file: {self.log_file}")
        self._log_message("-"*70)
        
        # List scripts to be executed
        for i, script in enumerate(self.value_factor_scripts, 1):
            self._log_message(f"{i:2d}. {script}")
        
        self._log_message("-"*70)
        
        overall_start_time = time.time()
        results = {}
        
        # Execute scripts in parallel
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all scripts for execution
            future_to_script = {
                executor.submit(self._execute_script, script): script 
                for script in self.value_factor_scripts
            }
            
            # Process completed scripts as they finish
            for future in as_completed(future_to_script):
                script_name = future_to_script[future]
                
                try:
                    script_name, success, output, execution_time = future.result()
                    
                    results[script_name] = {
                        'success': success,
                        'output': output,
                        'execution_time': execution_time,
                        'formatted_time': self._format_duration(execution_time)
                    }
                    
                except Exception as e:
                    self._log_message(f"✗ Unexpected error processing {script_name}: {str(e)}", "ERROR")
                    results[script_name] = {
                        'success': False,
                        'output': str(e),
                        'execution_time': 0,
                        'formatted_time': '0s'
                    }
        
        overall_execution_time = time.time() - overall_start_time
        
        # Generate summary report
        self._generate_summary_report(results, overall_execution_time)
        
        return results
    
    def _generate_summary_report(self, results: Dict[str, Dict], total_time: float) -> None:
        """
        Generate and display summary report.
        
        Args:
            results: Execution results for each script
            total_time: Total execution time
        """
        self._log_message("="*70)
        self._log_message("EXECUTION SUMMARY")
        self._log_message("="*70)
        
        successful = [name for name, result in results.items() if result['success']]
        failed = [name for name, result in results.items() if not result['success']]
        
        self._log_message(f"Total scripts: {len(results)}")
        self._log_message(f"Successful: {len(successful)}")
        self._log_message(f"Failed: {len(failed)}")
        self._log_message(f"Total execution time: {self._format_duration(total_time)}")
        
        if successful:
            self._log_message("\n✓ SUCCESSFUL EXECUTIONS:")
            for script in successful:
                time_str = results[script]['formatted_time']
                self._log_message(f"  • {script} ({time_str})")
        
        if failed:
            self._log_message("\n✗ FAILED EXECUTIONS:")
            for script in failed:
                time_str = results[script]['formatted_time']
                self._log_message(f"  • {script} ({time_str})")
                
                # Show first few lines of error
                error_output = results[script]['output']
                if error_output:
                    error_lines = error_output.strip().split('\n')[:3]
                    for line in error_lines:
                        if line.strip():
                            self._log_message(f"    {line.strip()}")
        
        # Performance statistics
        if results:
            execution_times = [result['execution_time'] for result in results.values()]
            avg_time = sum(execution_times) / len(execution_times)
            max_time = max(execution_times)
            min_time = min(execution_times)
            
            self._log_message(f"\nPERFORMANCE STATISTICS:")
            self._log_message(f"  Average execution time: {self._format_duration(avg_time)}")
            self._log_message(f"  Fastest script: {self._format_duration(min_time)}")
            self._log_message(f"  Slowest script: {self._format_duration(max_time)}")
        
        self._log_message("="*70)
        
        if failed:
            self._log_message(f"\n⚠️  {len(failed)} script(s) failed. Check log file for details: {self.log_file}")
        else:
            self._log_message("\n🎉 All scripts executed successfully!")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Execute all value factor preparation scripts in parallel"
    )
    parser.add_argument(
        "--max-workers", 
        type=int, 
        default=4,
        help="Maximum number of concurrent threads (default: 4)"
    )
    parser.add_argument(
        "--timeout", 
        type=int, 
        default=3600,
        help="Maximum execution time per script in seconds (default: 3600)"
    )
    parser.add_argument(
        "--list-scripts", 
        action="store_true",
        help="List discovered scripts without executing them"
    )
    
    args = parser.parse_args()
    
    # Create executor
    executor = ScriptExecutor(max_workers=args.max_workers, timeout=args.timeout)
    
    # List scripts mode
    if args.list_scripts:
        print("Discovered value factor scripts:")
        for i, script in enumerate(executor.value_factor_scripts, 1):
            print(f"{i:2d}. {script}")
        return 0
    
    # Check if any scripts were found
    if not executor.value_factor_scripts:
        print("No value factor scripts found to execute.")
        print("Make sure you're running this script from the project root directory.")
        return 1
    
    # Execute all scripts
    results = executor.run_all_scripts()
    
    # Return appropriate exit code
    failed_count = sum(1 for result in results.values() if not result['success'])
    return 1 if failed_count > 0 else 0


if __name__ == "__main__":
    sys.exit(main())