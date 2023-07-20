import base64
import zlib


# Function to truncate a string and add an ellipsis
def truncate_string(text, length):
    return text if len(text) <= length else f"{text[:length - 3]}..."


def encode_string(string: bytes) -> bytes:
    """Encode a string in base64 format"""
    return base64.b16encode(string)


def decode_string(string: bytes) -> str:
    """Decode a base64 encoded string"""
    decoded_bytes = base64.b16decode(string)
    return decoded_bytes.decode()


def compress_string(text):
    return zlib.compress(text.encode())


def decompress_string(compressed_data):
    return zlib.decompress(compressed_data).decode()


if __name__ == "__main__":
    original_string = "https://www.youtube.com/watch?v=e5j3_zwaXLs".encode()
    encoded_string = encode_string(original_string)
    print(encoded_string)
    decoded_string = decode_string(encoded_string)
    print(decoded_string)

    # compress = compress_string(original_string)
    # print(decompress_string(compress))
