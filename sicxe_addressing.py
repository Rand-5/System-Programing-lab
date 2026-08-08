from optab_lookup import OPTAB


def calculate_flags_and_object_code(
    opcode,
    operand,
    current_addr,
    SYMTAB,
    BASE_reg=None
):
    is_format4 = opcode.startswith("+")
    base_opcode = opcode[1:] if is_format4 else opcode

    if base_opcode not in OPTAB:
        return None, None

    e = 1 if is_format4 else 0
    inst_len = 4 if e == 1 else 3

    x = 0
    clean_operand = operand.strip()

    if (
        clean_operand.upper().endswith(",X")
        or clean_operand.upper().endswith(", X")
    ):
        x = 1
        clean_operand = clean_operand.rsplit(",", 1)[0].strip()

    if clean_operand.startswith("#"):
        n, i = 0, 1
        clean_operand = clean_operand[1:].strip()
        addr_mode = "Immediate"

    elif clean_operand.startswith("@"):
        n, i = 1, 0
        clean_operand = clean_operand[1:].strip()
        addr_mode = "Indirect"

    else:
        n, i = 1, 1
        addr_mode = "Simple/Direct"

    if x == 1:
        addr_mode += " + Indexed"

    b, p = 0, 0
    disp = 0
    target_addr = 0
    mode_str = ""

    if n == 0 and i == 1 and clean_operand.isdigit():
        disp = int(clean_operand)

        if disp > 4095:
            print(
                f"*** ERROR: Immediate Constant Out of Range "
                f"[{clean_operand}]"
            )
            return None, None

        p, b = 0, 0
        mode_str = f"Absolute Constant (disp = {disp:03X})"

    else:
        if clean_operand in SYMTAB:
            target_addr = int(
                SYMTAB[clean_operand],
                16
            )

        else:
            print(
                f"*** ERROR: Undefined Symbol [{clean_operand}]"
            )
            return None, None

        if e == 1:
            b, p = 0, 0

            mode_str = (
                f"Format 4 Extended "
                f"(Address = {target_addr:05X})"
            )

        else:
            pc = current_addr + inst_len
            pc_disp = target_addr - pc

            if -2048 <= pc_disp <= 2047:
                p, b = 1, 0
                disp = pc_disp

                mode_str = (
                    f"PC-Relative "
                    f"(Target={target_addr:04X}, "
                    f"PC={pc:04X}, "
                    f"disp={(disp & 0xFFF):03X})"
                )

            elif BASE_reg is not None:
                base_disp = target_addr - BASE_reg

                if 0 <= base_disp <= 4095:
                    p, b = 0, 1
                    disp = base_disp

                    mode_str = (
                        f"Base-Relative "
                        f"(Target={target_addr:04X}, "
                        f"BASE={BASE_reg:04X}, "
                        f"disp={disp:03X})"
                    )

                else:
                    print(
                        f"*** ERROR: Displacement Out of Range "
                        f"[{clean_operand}]"
                    )
                    return None, None

            else:
                print(
                    f"*** ERROR: Displacement Out of Range "
                    f"[{clean_operand}]"
                )
                return None, None

    opcode_int = int(
        OPTAB[base_opcode]["opcode"],
        16
    )

    first_byte = (
        (opcode_int & 0xFC)
        | (n << 1)
        | i
    )

    xbpe_int = (
        (x << 3)
        | (b << 2)
        | (p << 1)
        | e
    )

    first_byte_hex = f"{first_byte:02X}"
    xbpe_hex = f"{xbpe_int:01X}"

    if e == 1:
        addr_hex = f"{(target_addr & 0xFFFFF):05X}"

        obj_code = (
            f"{first_byte_hex}"
            f"{xbpe_hex}"
            f"{addr_hex}"
        )

    else:
        disp_hex = f"{(disp & 0xFFF):03X}"

        obj_code = (
            f"{first_byte_hex}"
            f"{xbpe_hex}"
            f"{disp_hex}"
        )

    trace_info = {
        "n": n,
        "i": i,
        "x": x,
        "b": b,
        "p": p,
        "e": e,
        "addr_mode": addr_mode,
        "mode_str": mode_str,
        "obj_code": obj_code
    }

    return obj_code, trace_info


if __name__ == "__main__":
    SYMTAB = {
        "BUFFER": "1034"
    }

    test_instructions = [
        ("FIRST", "LDA", "#3", 0x1000),
        ("", "STCH", "@BUFFER,X", 0x1003)
    ]

    for idx, (label, opcode, operand, addr) in enumerate(
        test_instructions
    ):
        obj_code, trace = calculate_flags_and_object_code(
            opcode,
            operand,
            addr,
            SYMTAB
        )

        if trace is None:
            continue

        flags_str = (
            f"n={trace['n']}, "
            f"i={trace['i']}"
        )

        if trace["x"] == 1:
            flags_str += f", x={trace['x']}"

        label_space = (
            f"{label:<8}"
            if label
            else "        "
        )

        print(
            f"Line: "
            f"{label_space}"
            f"{opcode:<8}"
            f"{operand}"
        )

        print(
            f"Addressing: "
            f"{trace['addr_mode']} "
            f"({flags_str})"
        )

        print(
            f"Mode: "
            f"{trace['mode_str']}"
        )

        print(
            f"Generated Object Code: "
            f"{trace['obj_code']}"
        )

        if idx < len(test_instructions) - 1:
            print("----------------------------------------")