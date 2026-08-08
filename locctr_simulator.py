def parse_line(line):
    parts = line.split()

    label = ""
    opcode = ""
    operand = ""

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


LOCCTR = 0
program_lines = []

with open("input_program.txt", "r") as file:
    for line in file:
        if not line.strip():
            continue

        if line.lstrip().startswith("."):
            continue

        label, opcode, operand = parse_line(line)

        if opcode == "START":
            LOCCTR = int(operand, 16)

        current_address = LOCCTR

        program_lines.append(
            {
                "address": f"{current_address:04X}",
                "label": label,
                "opcode": opcode,
                "operand": operand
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

        else:
            LOCCTR += 3


print(f"{'Address':<10}{'Label':<10}{'Opcode':<10}{'Operand':<15}")
print("-" * 45)

for program_line in program_lines:
    print(
        f"{program_line['address']:<10}"
        f"{program_line['label']:<10}"
        f"{program_line['opcode']:<10}"
        f"{program_line['operand']:<15}"
    )