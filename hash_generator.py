import hashlib

def generate_hash(file_path):

    with open(file_path, "rb") as file:
        data = file.read()
        hash_value = hashlib.sha256(data).hexdigest()

    return hash_value


if __name__ == "__main__":

    file_path = "test.jpg"

    print("File Hash:", generate_hash(file_path))