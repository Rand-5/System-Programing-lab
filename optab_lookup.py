OPTAB = {
    "ADD": {"opcode": "18", "format": "3/4"},
    "SUB": {"opcode": "1C", "format": "3/4"},
    "LDA": {"opcode": "00", "format": "3/4"},
    "STA": {"opcode": "0C", "format": "3/4"},
    "STCH": {"opcode": "54", "format": "3/4"},
    "COMP": {"opcode": "28", "format": "3/4"},
    "JSUB": {"opcode": "48", "format": "3/4"},
    "CLEAR": {"opcode": "B4", "format": 2},
    "TIXR": {"opcode": "B8", "format": 2}
}

def lookup_mnemonic(mnemonic):
    clean_mnemonic = mnemonic.strip().upper()

    if clean_mnemonic.startswith("+"):
        clean_mnemonic = clean_mnemonic[1:]

    if clean_mnemonic in OPTAB:
        instruction = OPTAB[clean_mnemonic]

        print(
            f"Mnemonic: {clean_mnemonic}, Opcode: {instruction['opcode']}, Format: {instruction['format']}"
        )

        return instruction

    print(f"Error: Invalid Mnemonic opcode [{clean_mnemonic}]")
    return None

if __name__ == "__main__":
    lookup_mnemonic("LDA")
    lookup_mnemonic("+JSUB")
    lookup_mnemonic("CLEAR")
    lookup_mnemonic("XYZ")