import hashlib

class SimpleCache:
    def __init__(self):
        self.cache = {}
        self.max_size = 1000
    
    def get_cache_key(self, transaction_features):
        """Generate cache key from transaction features"""
        return hashlib.md5(str(transaction_features).encode()).hexdigest()
    
    def get(self, key):
        """Get cached result"""
        return self.cache.get(key)
    
    def set(self, key, value):
        """Cache result"""
        if len(self.cache) >= self.max_size:
            # Remove oldest entry
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
        self.cache[key] = value
    
    def get_cache_size(self):
        """Get current cache size"""
        return len(self.cache)
    
    def clear_cache(self):
        """Clear all cached data"""
        self.cache.clear()