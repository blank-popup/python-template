from functools import wraps
import logging
import time


logger = logging.getLogger(__name__)

def tictoc(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Record start time in integer nanoseconds
        start_time = time.perf_counter_ns()
        
        result = func(*args, **kwargs)
        
        # Record end time in integer nanoseconds
        end_time = time.perf_counter_ns()
        
        duration_nanos = end_time - start_time
        
        logger.info(f"[{func.__name__}] Execution time: {duration_nanos:,} ns")
        return result
    return wrapper

@tictoc
def test_tictoc():
    """A very fast operation to demonstrate nanosecond precision"""
    return [i for i in range(100)]
