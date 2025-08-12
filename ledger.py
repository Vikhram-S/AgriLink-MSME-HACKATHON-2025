import hashlib
import json
import time

class SimpleLedger:
    def __init__(self):
        self.chain = []
        # Create genesis block
        self.create_block(data={"genesis": True}, previous_hash="0")

    def create_block(self, data=None, previous_hash=None):
        """
        Creates a new block, links it to previous block by hash, stores its own hash.
        """
        block = {
            "index": len(self.chain) + 1,
            "timestamp": time.time(),
            "data": data or {},
            "previous_hash": previous_hash or (self.chain[-1]["hash"] if self.chain else "0")
        }
        block["hash"] = self.hash(block)
        self.chain.append(block)
        return block

    def hash(self, block):
        """
        Creates SHA-256 hash of a block (excluding its own hash field).
        """
        block_copy = {k: v for k, v in block.items() if k != "hash"}
        return hashlib.sha256(json.dumps(block_copy, sort_keys=True).encode()).hexdigest()

    def find_trace(self, trace_id):
        """
        Searches the chain for a trace ID inside block data.
        """
        for block in self.chain:
            d = block.get("data", {})
            if isinstance(d, dict) and d.get("trace_id") == trace_id:
                return block
        return None

    def verify(self, trace_id):
        """
        Checks if the trace ID exists in the chain.
        """
        return self.find_trace(trace_id) is not None

    def validate_chain(self):
        """
        Validates the integrity of the blockchain.
        Returns (True, None) if valid, else (False, error_message).
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i - 1]
            # Check stored hash matches recalculated hash
            if current["hash"] != self.hash(current):
                return False, f"Block {current['index']} hash mismatch"
            # Check previous hash linkage
            if current["previous_hash"] != prev["hash"]:
                return False, f"Block {current['index']} previous_hash mismatch"
        return True, None


# Shared ledger instance for demo
ledger = SimpleLedger()

def add_trace(data):
    """
    Adds a new block with given data, returns the stored block hash.
    """
    block = ledger.create_block(data=data)
    return block["hash"]

def verify_ledger(trace_id):
    """
    Checks if the given trace ID exists in the ledger.
    """
    return ledger.verify(trace_id)

def validate_ledger_chain():
    """
    Validates the blockchain integrity.
    """
    return ledger.validate_chain()
