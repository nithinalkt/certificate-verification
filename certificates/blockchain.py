import hashlib
import json
import time

class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_block(certificate_hash="genesis_hash", previous_hash="0")  # Genesis block

    def create_block(self, certificate_hash, previous_hash=None):
        block = {
            "index": len(self.chain) + 1,
            "timestamp": time.time(),
            "certificate_hash": certificate_hash,
            "previous_hash": previous_hash or self.get_last_block()["hash"] if self.chain else "0",
        }
        block["hash"] = self.hash(block)
        self.chain.append(block)
        return block

    def get_last_block(self):
        return self.chain[-1] if self.chain else None

    def hash(self, block):
        encoded_block = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            prev_block = self.chain[i - 1]
            current_block = self.chain[i]

            if current_block["previous_hash"] != prev_block["hash"]:
                return False
            if self.hash(current_block) != current_block["hash"]:
                return False
        return True


# Create a blockchain instance
blockchain = Blockchain()
