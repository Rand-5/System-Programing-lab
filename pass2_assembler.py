from optab_lookup import OPTAB
from symtab_builder import run_pass1


def run_pass2(program_lines, SYMTAB):
    for line in program_lines:
        opcode = line["opcode"]
        operand = line["operand"]

        line["object_code"] = ""

        if opcode in ["START", "END", "RESW", "RESB"]:
            line["object_code"] = ""

        elif opcode == "WORD":
            val = int(operand)
            line["object_code"] = f"{val:06X}"

        elif opcode == "BYTE":
            if operand.startswith("C'") and operand.endswith("'"):
                content = operand[2:-1]
                hex_ascii = "".join(
                    f"{ord(char):02X}"
                    for char in content
                )
                line["object_code"] = hex_ascii

        elif opcode in OPTAB:
            op_hex = OPTAB[opcode]["opcode"]

            if operand in SYMTAB:
                target_address = SYMTAB[operand]
                line["object_code"] = f"{op_hex}{target_address}"

            else:
                print(
                    f"*** ERROR: Undefined Symbol [{operand}]"
                )

    return program_lines


if __name__ == "__main__":
    SYMTAB, program_lines = run_pass1(
        "input_program.txt"
    )

    program_lines = run_pass2(
        program_lines,
        SYMTAB
    )

    print(
        f"{'Address':<10}"
        f"{'Label':<10}"
        f"{'Opcode':<10}"
        f"{'Operand':<12}"
        f"{'Object Code':<12}"
    )

    print("-" * 55)

    for line in program_lines:
        print(
            f"{line['address']:<10}"
            f"{line['label']:<10}"
            f"{line['opcode']:<10}"
            f"{line['operand']:<12}"
            f"{line['object_code']:<12}"
        )