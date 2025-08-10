# blockchain.py

import hashlib
import json
import time

class Block:
    """
    Represents a single block in the blockchain.
    Each block contains a timestamp, data (transactions), and a hash of the previous block.
    The block's own hash is calculated based on its contents.
    """
    def __init__(self, index, previous_hash, timestamp, transactions, proof):
        """
        Initializes a new Block instance.
        
        :param index: The position of the block in the chain.
        :param previous_hash: The hash of the previous block in the chain.
        :param timestamp: The time the block was created.
        :param transactions: The list of transactions to be stored in the block.
        :param proof: The result of the Proof of Work algorithm.
        """
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.transactions = transactions
        self.proof = proof
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """
        Calculates the SHA-256 hash of the block's contents.
        This method is deterministic, so the hash will always be the same for the same block.
        
        :return: The SHA-256 hash as a hexadecimal string.
        """
        # We need to sort the dictionary to ensure a consistent hash
        block_string = json.dumps(self.__dict__, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()


class Blockchain:
    """
    Manages the chain of blocks and provides methods to add new blocks,
    add transactions, and validate the integrity of the entire chain.
    """
    def __init__(self):
        """
        Initializes the Blockchain.
        It starts with a list to hold the chain, a list for pending transactions,
        and creates the genesis block.
        """
        self.chain = []
        self.transactions = []  # List to hold transactions for the next block
        self.create_genesis_block()

    def create_genesis_block(self):
        """
        Creates the first block in the blockchain, known as the genesis block.
        This block has a predetermined index and previous_hash.
        """
        genesis_block = Block(
            index=0,
            previous_hash="0",
            timestamp=time.time(),
            transactions=[],
            proof=0
        )
        self.chain.append(genesis_block)

    @property
    def get_latest_block(self):
        """
        Returns the most recently added block in the chain.
        
        :return: The latest Block object.
        """
        return self.chain[-1]
    
    def new_transaction(self, sender, recipient, amount):
        """
        Creates a new transaction to go into the next mined block.
        
        :param sender: The sender's address.
        :param recipient: The recipient's address.
        :param amount: The amount of the transaction.
        :return: The index of the block that will hold this transaction.
        """
        transaction = {
            'sender': sender,
            'recipient': recipient,
            'amount': amount
        }
        self.transactions.append(transaction)
        return self.get_latest_block.index + 1

    def add_block(self, new_block, proof):
        """
        Adds a new block to the blockchain after validating its proof and previous hash.
        
        :param new_block: The new Block object to be added.
        :param proof: The proof of work for the new block.
        :return: True if the block was successfully added, False otherwise.
        """
        new_block.previous_hash = self.get_latest_block.hash
        new_block.proof = proof
        new_block.hash = new_block.calculate_hash()
        
        # Check if the block is valid before adding it
        if self.is_valid_proof(new_block, new_block.proof):
            self.chain.append(new_block)
            self.transactions = []  # Clear pending transactions
            return True
        return False

    def is_valid_proof(self, block, proof):
        """
        Validates the proof of work for a given block.
        
        :param block: The Block object to validate.
        :param proof: The proof of work to check.
        :return: True if the proof is valid, False otherwise.
        """
        # A simple check: does the block's hash start with 4 zeros?
        guess = f'{block.index}{block.previous_hash}{block.timestamp}{block.transactions}{proof}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        return guess_hash[:4] == "0000"

    def proof_of_work(self, latest_block):
        """
        A simple Proof of Work algorithm to find a valid 'proof'.
        The algorithm increments a number ('proof') until a valid hash is found.
        
        :param latest_block: The latest block in the chain, needed for the hash calculation.
        :return: The valid proof number.
        """
        proof = 0
        while not self.is_valid_proof(latest_block, proof):
            proof += 1
        return proof

    def is_chain_valid(self):
        """
        Verifies the integrity of the entire blockchain by checking each block's
        hash and previous hash.
        
        :return: True if the chain is valid, False otherwise.
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Check if the current block's previous hash matches the actual previous block's hash
            if current_block.previous_hash != previous_block.hash:
                return False
            
            # Re-calculate and check the current block's hash
            # We must re-calculate the hash to detect tampering
            if current_block.hash != current_block.calculate_hash():
                return False
                
        return True
