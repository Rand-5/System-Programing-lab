from optab_lookup import OPTAB

def parse_line(line):
    parts = line.split()
    label, opcode, operand = "", "", ""

    if line[0].isspace():
        opcode = parts[0]
        if len(parts) > 1:
            operand = parts[1]
    else:
        label = parts[0]
        if len(parts) > 1:
            opcode = parts[1]
        if len(parts) > 2:
            operand = parts[2]

    return label, opcode.upper(), operand

def get_instruction_size(opcode):
    clean_opcode = opcode.lstrip("+")

    if clean_opcode not in OPTAB:
        return 0

    if opcode.startswith("+"):
        return 4

    if OPTAB[clean_opcode]["format"] == 2:
        return 2

    return 3

def run_pass1(filename="input_program.txt"):
    LOCCTR = 0
    SYMTAB = {}
    program_lines = []

    with open(filename, "r") as file:
        for line in file:
            if not line.strip() or line.lstrip().startswith("."):
                continue

            label, opcode, operand = parse_line(line)

            if opcode == "START":
                LOCCTR = int(operand, 16)

            current_address = LOCCTR
            formatted_address = f"{current_address:04X}"

            if label != "":
                if label in SYMTAB:
                    print(
                        f"*** ERROR: Duplicate Symbol [{label}] "
                        f"found at address [{LOCCTR:04X}]"
                    )
                else:
                    SYMTAB[label] = formatted_address

            program_lines.append(
                {
                    "address": formatted_address,
                    "label": label,
                    "opcode": opcode,
                    "operand": operand,
                    "object_code": ""
                }
            )

            if opcode == "END":
                break

            if opcode == "START":
                continue
            elif opcode == "RESW":
                LOCCTR += int(operand) * 3
            elif opcode == "RESB":
                LOCCTR += int(operand)
            elif opcode == "WORD":
                LOCCTR += 3
            elif opcode == "BYTE":
                if operand.startswith("C'") and operand.endswith("'"):
                    LOCCTR += len(operand[2:-1])
                elif operand.startswith("X'") and operand.endswith("'"):
                    LOCCTR += len(operand[2:-1]) // 2
            elif opcode == "BASE":
                pass
            else:
                clean_opcode = opcode.lstrip("+")
                if clean_opcode in OPTAB:
                    LOCCTR += get_instruction_size(opcode)

    return SYMTAB, program_lines



if __name__ == "__main__":
    SYMTAB, program_lines = run_pass1()

    print(f"{'Address':<10}{'Label':<10}{'Opcode':<10}{'Operand':<15}")
    print("-" * 45)
    for line in program_lines:
        print(f"{line['address']:<10}{line['label']:<10}{line['opcode']:<10}{line['operand']:<15}")

    print("\n==============================")
    print("GENERATED SYMBOL TABLE")
    print("==============================")
    print(f"{'Symbol Name':<15}{'Assigned Address (Hex)':<20}")
    print("-" * 35)
    for symbol_name, address in SYMTAB.items():
        print(f"{symbol_name:<15}{address:<20}")
    print("==============================")