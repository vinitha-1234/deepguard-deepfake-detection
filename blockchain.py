# blockchain.py
import hashlib
import json
import os
from datetime import datetime

CHAIN_FILE = "blockchain.json"


def calculate_hash(index, image_name, prediction, confidence, image_hash, previous_hash, timestamp):
    block_string = f"{index}{image_name}{prediction}{confidence}{image_hash}{previous_hash}{timestamp}"
    return hashlib.sha256(block_string.encode()).hexdigest()


def create_genesis_block():
    timestamp = str(datetime.utcnow())
    index = 0
    image_name = "genesis"
    prediction = "N/A"
    confidence = 0.0
    image_hash = "0"
    previous_hash = "0"

    block_hash = calculate_hash(index, image_name, prediction, confidence, image_hash, previous_hash, timestamp)

    return {
        "index": index,
        "image_name": image_name,
        "prediction": prediction,
        "confidence": confidence,
        "image_hash": image_hash,
        "previous_hash": previous_hash,
        "hash": block_hash,
        "timestamp": timestamp
    }


def load_chain():
    if os.path.exists(CHAIN_FILE):
        with open(CHAIN_FILE, "r") as f:
            return json.load(f)
    else:
        genesis = create_genesis_block()
        chain = [genesis]
        save_chain(chain)
        return chain


def save_chain(chain):
    with open(CHAIN_FILE, "w") as f:
        json.dump(chain, f, indent=4)


def add_block(image_name, prediction, confidence, image_hash):
    chain = load_chain()

    previous_block = chain[-1]
    previous_hash = previous_block["hash"]
    index = len(chain)
    timestamp = str(datetime.utcnow())

    block_hash = calculate_hash(index, image_name, prediction, confidence, image_hash, previous_hash, timestamp)

    new_block = {
        "index": index,
        "image_name": image_name,
        "prediction": prediction,
        "confidence": confidence,
        "image_hash": image_hash,
        "previous_hash": previous_hash,
        "hash": block_hash,
        "timestamp": timestamp
    }

    chain.append(new_block)
    save_chain(chain)

    return new_block


def is_chain_valid():
    chain = load_chain()

    for i in range(1, len(chain)):
        current = chain[i]
        previous = chain[i - 1]

        expected_hash = calculate_hash(
            current["index"],
            current["image_name"],
            current["prediction"],
            current["confidence"],
            current["image_hash"],
            current["previous_hash"],
            current["timestamp"]
        )

        if current["hash"] != expected_hash:
            return False

        if current["previous_hash"] != previous["hash"]:
            return False

    return True