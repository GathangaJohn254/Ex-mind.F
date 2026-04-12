"""
Stress testing utilities
"""
import time
import threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

class StressTester:
    """Stress testing helper"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.results = []
    
    def stress_endpoint(self, endpoint: str, method: str = 'GET',
                        concurrent: int = 50, duration: int = 30,
                        data: Dict = None, headers: Dict = None) -> Dict[str, Any]:
        """Run stress test on endpoint"""
        results = []
        start_time = time.time()
        
        def worker():
            while time.time() - start_time < duration:
                start = time.time()
                try:
                    if method == 'GET':
                        response = requests.get(f"{self.base_url}{endpoint}", headers=headers)
                    elif method == 'POST':
                        response = requests.post(f"{self.base_url}{endpoint}", json=data, headers=headers)
                    
                    elapsed = (time.time() - start) * 1000
                    
                    results.append({
                        'status': response.status_code,
                        'time_ms': elapsed,
                        'success': response.status_code < 400
                    })
                except Exception as e:
                    elapsed = (time.time() - start) * 1000
                    results.append({
                        'status': 500,
                        'time_ms': elapsed,
                        'success': False,
                        'error': str(e)
                    })
        
        with ThreadPoolExecutor(max_workers=concurrent) as executor:
            futures = [executor.submit(worker) for _ in range(concurrent)]
            for future in as_completed(futures):
                pass
        
        # Calculate statistics
        successful = [r for r in results if r['success']]
        times = [r['time_ms'] for r in successful]
        
        return {
            'endpoint': endpoint,
            'duration_seconds': duration,
            'concurrent_users': concurrent,
            'total_requests': len(results),
            'requests_per_second': len(results) / duration,
            'successful': len(successful),
            'failed': len(results) - len(successful),
            'success_rate': (len(successful) / len(results)) * 100,
            'min_time_ms': min(times) if times else 0,
            'max_time_ms': max(times) if times else 0,
            'avg_time_ms': sum(times) / len(times) if times else 0,
            'p95_time_ms': sorted(times)[int(len(times) * 0.95)] if times else 0
        }
    
    def run_stress_test(self, endpoint: str, method: str = 'GET',
                        max_concurrent: int = 100, step: int = 10,
                        duration: int = 30) -> List[Dict[str, Any]]:
        """Run stress test with increasing concurrency"""
        results = []
        
        for concurrent in range(step, max_concurrent + 1, step):
            print(f"Testing with {concurrent} concurrent users...")
            result = self.stress_endpoint(endpoint, method, concurrent, duration)
            results.append(result)
            print(f"  Requests/sec: {result['requests_per_second']:.1f}")
            print(f"  Success rate: {result['success_rate']:.1f}%")
            print(f"  Avg response: {result['avg_time_ms']:.2f}ms")
            
            # Stop if success rate drops below 95%
            if result['success_rate'] < 95:
                print(f"  Breakpoint reached at {concurrent} users")
                break
        
        return results

if __name__ == '__main__':
    tester = StressTester('http://localhost:5000')
    
    # Test health endpoint
    print("Stress testing health endpoint...")
    results = tester.run_stress_test('/health', max_concurrent=200, step=20, duration=20)
    
    print("\n" + "="*60)
    print("Stress Test Summary")
    print("="*60)
    for r in results:
        print(f"\n{r['concurrent_users']} users:")
        print(f"  Requests/sec: {r['requests_per_second']:.1f}")
        print(f"  Success rate: {r['success_rate']:.1f}%")
        print(f"  Avg response: {r['avg_time_ms']:.2f}ms")
        print(f"  P95 response: {r['p95_time_ms']:.2f}ms")