"""
Load testing utilities
"""
import time
import threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

class LoadTester:
    """Load testing helper"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.results = []
    
    def test_endpoint(self, endpoint: str, method: str = 'GET', data: Dict = None,
                      headers: Dict = None) -> Dict[str, Any]:
        """Test a single endpoint"""
        start = time.time()
        try:
            if method == 'GET':
                response = requests.get(f"{self.base_url}{endpoint}", headers=headers)
            elif method == 'POST':
                response = requests.post(f"{self.base_url}{endpoint}", json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(f"{self.base_url}{endpoint}", json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(f"{self.base_url}{endpoint}", headers=headers)
            
            elapsed = (time.time() - start) * 1000
            
            return {
                'endpoint': endpoint,
                'status': response.status_code,
                'time_ms': elapsed,
                'success': response.status_code < 400
            }
        except Exception as e:
            elapsed = (time.time() - start) * 1000
            return {
                'endpoint': endpoint,
                'status': 500,
                'time_ms': elapsed,
                'success': False,
                'error': str(e)
            }
    
    def run_load_test(self, endpoint: str, method: str = 'GET',
                      concurrent: int = 10, requests: int = 100,
                      data: Dict = None, headers: Dict = None) -> Dict[str, Any]:
        """Run load test on endpoint"""
        results = []
        
        with ThreadPoolExecutor(max_workers=concurrent) as executor:
            futures = []
            for _ in range(requests):
                future = executor.submit(self.test_endpoint, endpoint, method, data, headers)
                futures.append(future)
            
            for future in as_completed(futures):
                results.append(future.result())
        
        # Calculate statistics
        successful = [r for r in results if r['success']]
        failed = [r for r in results if not r['success']]
        times = [r['time_ms'] for r in successful]
        
        return {
            'endpoint': endpoint,
            'total': len(results),
            'successful': len(successful),
            'failed': len(failed),
            'success_rate': (len(successful) / len(results)) * 100,
            'min_time_ms': min(times) if times else 0,
            'max_time_ms': max(times) if times else 0,
            'avg_time_ms': sum(times) / len(times) if times else 0,
            'p95_time_ms': sorted(times)[int(len(times) * 0.95)] if times else 0
        }
    
    def run_full_load_test(self, endpoints: List[str]) -> List[Dict[str, Any]]:
        """Run load test on multiple endpoints"""
        results = []
        for endpoint in endpoints:
            print(f"Testing {endpoint}...")
            result = self.run_load_test(endpoint, concurrent=10, requests=50)
            results.append(result)
            print(f"  Success rate: {result['success_rate']:.1f}%")
            print(f"  Avg response: {result['avg_time_ms']:.2f}ms")
        return results

if __name__ == '__main__':
    tester = LoadTester('http://localhost:5000')
    
    endpoints = [
        '/health',
        '/api/v1/auth/login',
        '/api/v1/donations/stats',
        '/api/v1/learn-grow/resources'
    ]
    
    results = tester.run_full_load_test(endpoints)
    
    print("\n" + "="*60)
    print("Load Test Summary")
    print("="*60)
    for r in results:
        print(f"\n{r['endpoint']}:")
        print(f"  Success rate: {r['success_rate']:.1f}%")
        print(f"  Avg response: {r['avg_time_ms']:.2f}ms")
        print(f"  P95 response: {r['p95_time_ms']:.2f}ms")