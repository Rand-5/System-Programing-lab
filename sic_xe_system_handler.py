from symtab_builder import run_pass1
from sicxe_addressing import calculate_flags_and_object_code
from object_program_generator import (
    create_header_record,
    build_text_records,
    create_end_record
)
from absolute_loader import run_absolute_loader


def main():
    SYMTAB, program_lines = run_pass1("test.txt")

    start_line = next(
        line for line in program_lines
        if line["opcode"] == "START"
    )

    end_line = next(
        line for line in program_lines
        if line["opcode"] == "END"
    )

    program_name = start_line["label"]
    start_address = int(start_line["operand"], 16)

    if end_line["operand"] in SYMTAB:
        exec_address = int(
            SYMTAB[end_line["operand"]],
            16
        )
    else:
        exec_address = start_address

    total_length = (
        int(end_line["address"], 16)
        - start_address
    )

    BASE_register = None

    for line in program_lines:
        opcode = line["opcode"]
        operand = line["operand"]
        current_address = int(line["address"], 16)

        line["object_code"] = ""

        if opcode in ["START", "END", "RESW", "RESB"]:
            continue

        if opcode == "BASE":
            if operand in SYMTAB:
                BASE_register = int(
                    SYMTAB[operand],
                    16
                )
            else:
                print(
                    f"*** ERROR: Undefined Symbol [{operand}]"
                )
            continue

        if opcode == "WORD":
            line["object_code"] = f"{int(operand):06X}"
            continue

        if opcode == "BYTE":
            if operand.startswith("C'") and operand.endswith("'"):
                content = operand[2:-1]
                line["object_code"] = "".join(
                    f"{ord(char):02X}"
                    for char in content
                )

            elif operand.startswith("X'") and operand.endswith("'"):
                line["object_code"] = operand[2:-1].upper()

            continue

        object_code, trace = calculate_flags_and_object_code(
            opcode,
            operand,
            current_address,
            SYMTAB,
            BASE_register
        )

        if object_code is not None:
            line["object_code"] = object_code

    print("==============================")
    print("GENERATED SYMBOL TABLE")
    print("==============================")

    for symbol, address in SYMTAB.items():
        print(f"{symbol:<15}{address}")

    print()
    print("============================================================")
    print("PASS 2 ")
    print("============================================================")

    print(
        f"{'Address':<10}"
        f"{'Label':<10}"
        f"{'Opcode':<10}"
        f"{'Operand':<15}"
        f"{'Object Code':<15}"
    )

    print("-" * 60)

    for line in program_lines:
        print(
            f"{line['address']:<10}"
            f"{line['label']:<10}"
            f"{line['opcode']:<10}"
            f"{line['operand']:<15}"
            f"{line['object_code']:<15}"
        )

    object_code_stream = [
        (
            int(line["address"], 16),
            line["object_code"]
        )
        for line in program_lines
    ]

    header = create_header_record(
        program_name,
        start_address,
        total_length
    )

    text_records = build_text_records(
        object_code_stream
    )

    end = create_end_record(
        exec_address
    )

    all_records = [header] + text_records + [end]

    with open("program.obj", "w") as output_file:
        for record in all_records:
            output_file.write(record + "\n")

    print()
    print("==============================")
    print("OBJECT PROGRAM")
    print("==============================")

    for record in all_records:
        print(record)

    print()

    run_absolute_loader("program.obj")


if __name__ == "__main__":
    main()