# redis_db.py

class DummyDB:
    def get(self, key):
        return None
    def set(self, key, value, ex=None):
        return None
    def ttl(self, key):
        return 0
    def ping(self):
        return True
    def get_key(self, key):
        return None

# Use DummyDB instead of Redis
db = DummyDB()
