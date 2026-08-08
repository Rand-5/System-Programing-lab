MEMORY = ["XX"] * 0x2000

def display_memory_dump(start_range, end_range):
    print("=" * 60)
    print(" MEMORY DUMP")
    print("=" * 60)

    print(
        "Address 00 01 02 03 04 05 06 07 "
        "08 09 0A 0B 0C 0D 0E 0F"
    )

    print("-" * 60)

    for address in range(start_range, end_range, 16):
        row = MEMORY[address:address + 16]

        print(
            f"{address:06X} "
            + " ".join(row)
        )

    print("=" * 60)


def run_absolute_loader(filename="program.obj"):
    global MEMORY

    MEMORY = ["XX"] * 0x2000

    start_address = 0
    program_length = 0

    print("*** ABSOLUTE LOADER LOG ***")

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if line.startswith("H"):
                program_name = line[1:7].strip()
                start_address = int(line[7:13], 16)
                program_length = int(line[13:19], 16)

                print(
                    f"Processing Line: {line} -> Validated."
                )

            elif line.startswith("T"):
                target_address_hex = line[1:7]
                byte_length = int(line[7:9], 16)
                object_code = line[9:]

                current_addr = int(
                    target_address_hex,
                    16
                )

                print(
                    f"Processing Line: {line} -> "
                    f"Loading {byte_length} bytes..."
                )

                for i in range(0, len(object_code), 2):
                    byte = object_code[i:i + 2]

                    MEMORY[current_addr] = byte
                    current_addr += 1

            elif line.startswith("E"):
                exec_address = int(line[1:7], 16)

                print(
                    f"Loading complete. "
                    f"Execution jumps to address: "
                    f"{exec_address:06X}"
                )

                break

    dump_end = (
        ((start_address + program_length + 15) // 16)
        * 16
    )

    display_memory_dump(
        start_address,
        dump_end
    )

    return MEMORY


if __name__ == "__main__":
    run_absolute_loader("program.obj")