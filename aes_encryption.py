
S_BOX = [6,4,12,5,0,7,2,14,1,15,3,13,8,10,9,11]
Inverse_S_BOX = [S_BOX.index(x) for x in range(16)]

# XOR each nibble
def add_round_key(block, key):
    return [b ^ k for b, k in zip(block, key)]

# replace nibbles with S-box
def sub_nibbles(block, sbox):
    return [sbox[b] for b in block]

# swap nibbles
def shift_rows(block):
    return [block[0], block[1], block[3], block[2]]

def inverse_shift_rows(block):
    return [block[0], block[1], block[3], block[2]]
                    #combines nibbles

def mix_columns(block):
    return [block[0] ^ block[1], block[1], block[2] ^ block[3], block[3]]

def inverse_mix_columns(block):
    return [block[0] ^ block[1], block[1], block[2] ^ block[3], block[3]]

def byte_to_nibbles(byte):
    return [byte >> 4, byte & 0xF]

def nibbles_to_byte(nibbles):
    return (nibbles[0] << 4) | nibbles[1]

# Encrypt a single byte to 4 nibbles
def encrypt_byte(byte, key):
    nibbles = byte_to_nibbles(byte) * 2  # 4 nibbles block
    encrypted = encrypt_block(nibbles, key)
    return nibbles_to_byte(encrypted[:2]), nibbles_to_byte(encrypted[2:]) #returns two bytes

def decrypt_byte(block, key):
    nibbles = byte_to_nibbles(block[0]) + byte_to_nibbles(block[1])
    decrypted = decrypt_block(nibbles, key)
    return nibbles_to_byte(decrypted[:2]), nibbles_to_byte(decrypted[2:])  

def encrypt_block(block, key): #AES steps
    state = add_round_key(block, key)
    state = sub_nibbles(state, S_BOX)
    state = shift_rows(state)
    state = mix_columns(state)
    state = add_round_key(state, key)
    return state

def decrypt_block(block, key):
    state = add_round_key(block, key)
    state = inverse_mix_columns(state)
    state = inverse_shift_rows(state)
    state = sub_nibbles(state, Inverse_S_BOX)
    state = add_round_key(state, key)
    return state

def encrypt_text(text, key_bytes):
    cipher = []
    for c in text: #loops through each char
        byte = ord(c)
        b1, b2 = encrypt_byte(byte, key_bytes)
        cipher.extend([b1, b2])
    return cipher

def decrypt_text(cipher, key_bytes):
    text = ""
    for i in range(0, len(cipher), 2):
        b1, b2 = decrypt_byte(cipher[i:i+2], key_bytes)
        text += chr(b1)
    return text

# Eg
if __name__ == "__main__":
    key = [0xA, 0xB, 0xC, 0xD]  # 4 nibble key for demo
    plaintext = "Hello!"
    print("Plaintext:", plaintext)

    ciphertext = encrypt_text(plaintext, key)
    print("Ciphertext (numbers):", ciphertext)

    decrypted = decrypt_text(ciphertext, key)
    print("Decrypted:", decrypted)
