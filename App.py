from flask import Flask, jsonify, request, render_template
from BlockChain import Blockchain, Block
import time

app = Flask(__name__)

blockchain = Blockchain()

node_identifier = 'node_id_001'

@app.route('/')
def index():
    """
    Renders the main page of the blockchain.
    """
    return render_template('index.html', blockchain=blockchain)

@app.route('/mine', methods=['GET'])
def mine():
    """
    Endpoint to mine a new block.
    This will perform the Proof of Work and add a new block to the chain.
    """

    last_block = blockchain.get_latest_block
    proof = blockchain.proof_of_work(last_block)

    blockchain.new_transaction(
        sender="0", 
        recipient=node_identifier,
        amount=1
    )


    new_block = Block(
        index=last_block.index + 1,
        previous_hash=last_block.hash,
        timestamp=time.time(),
        transactions=blockchain.transactions,
        proof=proof
    )
    blockchain.add_block(new_block, proof)

    response = {
        'message': "New Block Forged",
        'index': new_block.index,
        'transactions': new_block.transactions,
        'proof': new_block.proof,
        'previous_hash': new_block.previous_hash,
    }
    return jsonify(response), 200

@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    """
    Endpoint to create a new transaction.
    The data for the transaction is passed in a POST request.
    """
    values = request.get_json()
    
    # Check that the required fields are in the POST'ed data
    required = ['sender', 'recipient', 'amount']
    if not all(k in values for k in required):
        return 'Missing values', 400

    # Create the new transaction
    index = blockchain.new_transaction(values['sender'], values['recipient'], values['amount'])
    response = {'message': f'Transaction will be added to Block {index}'}
    return jsonify(response), 201

@app.route('/chain', methods=['GET'])
def full_chain():
    """
    Endpoint to get the full blockchain.
    """
    response = {
        'chain': [block.__dict__ for block in blockchain.chain],
        'length': len(blockchain.chain),
    }
    return jsonify(response), 200

if __name__ == '__main__':
    from argparse import ArgumentParser

    parser = ArgumentParser()
    parser.add_argument('-p', '--port', default=5000, type=int, help='port to listen on')
    args = parser.parse_args()
    port = args.port
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=port)
