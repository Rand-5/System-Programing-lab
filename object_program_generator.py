def create_header_record(prog_name, start_address, total_length):
    return f"H{prog_name:<6}{start_address:06X}{total_length:06X}"


def create_end_record(exec_address):
    return f"E{exec_address:06X}"


def build_text_records(program_data):
    text_records = []
    current_start_addr = None
    buffer_code = ""

    for addr, obj_code in program_data:
        obj_code = obj_code.strip().upper()

        if not obj_code:
            if buffer_code:
                byte_len = len(buffer_code) // 2

                text_records.append(
                    f"T{current_start_addr:06X}{byte_len:02X}{buffer_code}"
                )

                buffer_code = ""
                current_start_addr = None

            continue

        code_byte_len = len(obj_code) // 2
        current_byte_len = len(buffer_code) // 2

        if current_byte_len + code_byte_len > 30:
            text_records.append(
                f"T{current_start_addr:06X}{current_byte_len:02X}{buffer_code}"
            )

            current_start_addr = addr
            buffer_code = obj_code

        else:
            if buffer_code == "":
                current_start_addr = addr

            buffer_code += obj_code

    if buffer_code and current_start_addr is not None:
        byte_len = len(buffer_code) // 2

        text_records.append(
            f"T{current_start_addr:06X}{byte_len:02X}{buffer_code}"
        )

    return text_records


if __name__ == "__main__":
    PROGRAM_NAME = "COPY"
    START_ADDRESS = 0x1000
    EXEC_ADDRESS = 0x1000
    LAST_ADDRESS = 0x1015

    TOTAL_LENGTH = LAST_ADDRESS - START_ADDRESS

    assembly_stream = [
        (0x1000, "000000"),
        (0x1003, ""),
        (0x1006, ""),
        (0x100A, "000005"),
        (0x100D, "454F46"),
        (0x1010, "")
     ]



    header = create_header_record(
        PROGRAM_NAME,
        START_ADDRESS,
        TOTAL_LENGTH
    )

    t_records = build_text_records(assembly_stream)

    end = create_end_record(EXEC_ADDRESS)

    all_records = [header] + t_records + [end]

    with open("program.obj", "w") as output_file:
        for record in all_records:
            output_file.write(record + "\n")

    for record in all_records:
        print(record)