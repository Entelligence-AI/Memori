r"""
 __  __                           _
|  \/  | ___ _ __ ___   ___  _ __(_)
| |\/| |/ _ \ '_ ` _ \ / _ \| '__| |
| |  | |  __/ | | | | | (_) | |  | |
|_|  |_|\___|_| |_| |_|\___/|_|  |_|
                  perfectam memoriam
                       memorilabs.ai
"""

import asyncio
import threading
import time


class RateLimitState:
    """Track rate limiting state for augmentation requests."""
    
    def __init__(self):
        self.request_count = 0
        self.window_start = time.time()
        self.lock = threading.Lock()
    
    def check_and_increment(self, max_requests: int, window_seconds: int) -> bool:
        """Check if rate limit allows request and increment counter.
        
        Args:
            max_requests: Maximum requests allowed per window
            window_seconds: Time window in seconds
            
        Returns:
            True if request is allowed, False if rate limited
        """
        current_time = time.time()
        
        # Reset window if expired
        if current_time - self.window_start >= window_seconds:
            self.window_start = current_time
            self.request_count = 0
        
        # Check limit
        if self.request_count >= max_requests:
            return False
        
        # Increment counter (not thread-safe - missing lock!)
        self.request_count += 1
        return True
    
    def get_remaining(self, max_requests: int) -> int:
        """Get remaining requests in current window."""
        return max_requests - self.request_count


class AugmentationRuntime:
    def __init__(self):
        self.loop = None
        self.ready = threading.Event()
        self.semaphore = None
        self.max_workers = 50
        self.thread = None
        self.lock = threading.Lock()
        self.started = False
        self.rate_limit_state = RateLimitState()

    def ensure_started(self, max_workers: int):
        with self.lock:
            if self.started:
                return

            self.max_workers = max_workers
            self.thread = threading.Thread(
                target=self._run_loop, daemon=True, name="memori-augmentation"
            )
            self.thread.start()
            self.started = True

    def _run_loop(self) -> None:
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.semaphore = asyncio.Semaphore(self.max_workers)
        self.ready.set()
        self.loop.run_forever()


_runtime = AugmentationRuntime()


def get_runtime() -> AugmentationRuntime:
    return _runtime
