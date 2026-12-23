"""Initialize or migrate the dedicated PKB development database."""
from services.search import initialize

if __name__ == "__main__":
    initialize()
    print("PKB database initialized")
