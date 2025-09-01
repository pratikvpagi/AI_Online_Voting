# blockchain.py
import hashlib
import json
import time
from flask import current_app

class Block:
    def __init__(self, index, timestamp, votes, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.votes = votes
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "votes": self.votes,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
        
        return hashlib.sha256(block_string).hexdigest()
    
    def mine_block(self, difficulty):
        target = '0' * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        
        print(f"Block mined: {self.hash}")
        return self.hash

class Blockchain:
    def __init__(self, difficulty=2):
        self.chain = []
        self.pending_votes = []
        self.difficulty = difficulty
        self.create_genesis_block()
    
    def create_genesis_block(self):
        genesis_block = Block(0, time.time(), [], "0")
        genesis_block.hash = genesis_block.calculate_hash()
        self.chain.append(genesis_block)
        print("Genesis block created")
    
    def get_latest_block(self):
        return self.chain[-1]
    
    def add_vote(self, voter_id, candidate_id, constituency_id):
        vote_data = {
            "voter_id": hashlib.sha256(voter_id.encode()).hexdigest(),  # Hash voter ID for privacy
            "candidate_id": candidate_id,
            "constituency_id": constituency_id,
            "timestamp": time.time()
        }
        
        self.pending_votes.append(vote_data)
        return self.pending_votes[-1]
    
    def mine_pending_votes(self):
        if not self.pending_votes:
            return False
        
        last_block = self.get_latest_block()
        new_block = Block(
            index=last_block.index + 1,
            timestamp=time.time(),
            votes=self.pending_votes,
            previous_hash=last_block.hash
        )
        
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        self.pending_votes = []
        
        return new_block
    
    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Check if hash is correctly calculated
            if current_block.hash != current_block.calculate_hash():
                print("Invalid hash")
                return False
            
            # Check if this block points to the correct previous block
            if current_block.previous_hash != previous_block.hash:
                print("Invalid previous hash reference")
                return False
        
        return True
    
    def get_votes_for_candidate(self, candidate_id):
        vote_count = 0
        
        for block in self.chain:
            if block.index == 0:  # Skip genesis block
                continue
                
            for vote in block.votes:
                if vote["candidate_id"] == candidate_id:
                    vote_count += 1
                    
        return vote_count
    
    def get_all_votes(self):
        all_votes = []
        
        for block in self.chain:
            if block.index == 0:  # Skip genesis block
                continue
            
            all_votes.extend(block.votes)
            
        return all_votes
    
    def save_to_file(self, filename="blockchain_data.json"):
        blockchain_data = {
            "chain": [
                {
                    "index": block.index,
                    "timestamp": block.timestamp,
                    "votes": block.votes,
                    "previous_hash": block.previous_hash,
                    "hash": block.hash,
                    "nonce": block.nonce
                } for block in self.chain
            ],
            "pending_votes": self.pending_votes,
            "difficulty": self.difficulty
        }
        
        with open(filename, 'w') as f:
            json.dump(blockchain_data, f, indent=4)
        
        return True
    
    def load_from_file(self, filename="blockchain_data.json"):
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
                
            # Rebuild chain
            self.chain = []
            for block_data in data["chain"]:
                block = Block(
                    block_data["index"],
                    block_data["timestamp"],
                    block_data["votes"],
                    block_data["previous_hash"]
                )
                block.hash = block_data["hash"]
                block.nonce = block_data["nonce"]
                self.chain.append(block)
                
            self.pending_votes = data["pending_votes"]
            self.difficulty = data["difficulty"]
            
            # Validate the chain
            if not self.is_chain_valid():
                print("Loaded blockchain is invalid")
                return False
                
            return True
        except Exception as e:
            print(f"Error loading blockchain: {e}")
            return False

# Create a blockchain instance
voting_blockchain = Blockchain()