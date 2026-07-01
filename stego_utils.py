from PIL import Image

def _to_bits(data: bytes) -> str:
    return ''.join(f'{byte:08b}' for byte in data)

def _from_bits(bit_str: str) -> bytes:
    return bytes(int(bit_str[i:i+8], 2) for i in range(0, len(bit_str), 8))

def embed_bytes_in_image(input_image: str, data: bytes, output_image: str):
    """
    Embed raw bytes into image using RGB LSBs.
    Stores 4-byte length header.
    """
    img = Image.open(input_image).convert("RGB")
    width, height = img.size

    # capacity in *bytes* if we use 1 bit per RGB channel
    capacity_bytes = width * height * 3 // 8

    # 4-byte header (length) + payload
    header = len(data).to_bytes(4, "big")
    payload = header + data          # bytes
    total_bytes = len(payload)

    if total_bytes > capacity_bytes:
        raise ValueError(
            f"Data too large for this image. Need {total_bytes} bytes, "
            f"capacity {capacity_bytes} bytes."
        )

    bits = _to_bits(payload)         # string of '0'/'1'
    total_bits = len(bits)

    pixels = img.load()
    idx = 0

    for y in range(height):
        for x in range(width):
            if idx >= total_bits:
                img.save(output_image, format="PNG")
                return

            r, g, b = pixels[x, y]

            # write R bit
            if idx < total_bits:
                r = (r & ~1) | int(bits[idx])
                idx += 1

            # write G bit
            if idx < total_bits:
                g = (g & ~1) | int(bits[idx])
                idx += 1

            # write B bit
            if idx < total_bits:
                b = (b & ~1) | int(bits[idx])
                idx += 1

            pixels[x, y] = (r, g, b)

    # fallback (should normally exit via early return)
    img.save(output_image, format="PNG")


def extract_bytes_from_image(image_path: str) -> bytes:
    """
    Extract embedded bytes from image.
    """
    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    pixels = img.load()

    bits = []

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            bits.append(str(r & 1))
            bits.append(str(g & 1))
            bits.append(str(b & 1))

    bits_str = ''.join(bits)

    # Need at least 32 bits for the length header
    if len(bits_str) < 32:
        raise ValueError("Image does not contain a valid embedded payload (no header).")

    # First 32 bits -> data length (bytes)
    header_bits = bits_str[:32]
    data_len = int(header_bits, 2)

    total_data_bits = data_len * 8
    start = 32
    end = 32 + total_data_bits

    if len(bits_str) < end:
        raise ValueError("Image does not contain full embedded payload (truncated).")

    data_bits = bits_str[start:end]
    data_bytes = _from_bits(data_bits)
    return data_bytes
