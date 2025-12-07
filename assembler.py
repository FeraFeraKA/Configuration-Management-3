import argparse
import json
from dataclasses import dataclass
from enum import Enum
from typing import List


class OpCode(Enum):
    LOAD_CONST = 5
    LOAD_MEM = 37
    STORE_MEM = 54
    LT_MEM = 32


@dataclass
class InstructionIR:
    op: OpCode
    A: int
    B: int
    bytes_: bytes


def encode_instruction(A: int, B: int) -> bytes:
    word = (B << 6) | (A & 0x3F)
    return word.to_bytes(4, byteorder="little", signed=False) + b"\x00"


def parse_json_program(json_data: dict) -> List[InstructionIR]:
    if "program" not in json_data:
        raise ValueError("No program field")

    ir: List[InstructionIR] = []

    for idx, instr in enumerate(json_data["program"]):
        if "op" not in instr:
            raise ValueError(f"Missing op in instruction {idx}")

        op_name = instr["op"]
        op = OpCode[op_name]

        if op == OpCode.LOAD_CONST:
            A = op.value
            B = int(instr["value"])
        elif op == OpCode.LOAD_MEM:
            A = op.value
            B = int(instr["address"])
        elif op == OpCode.STORE_MEM:
            A = op.value
            B = 0
        elif op == OpCode.LT_MEM:
            A = op.value
            B = int(instr["result_address"])
        else:
            raise ValueError(f"Unsupported op {op_name}")

        encoded = encode_instruction(A, B)
        ir.append(InstructionIR(op=op, A=A, B=B, bytes_=encoded))

    return ir


def write_binary(ir: List[InstructionIR], output_path: str) -> None:
    with open(output_path, "wb") as f:
        for instr in ir:
            f.write(instr.bytes_)


def print_ir_for_test(ir: List[InstructionIR]) -> None:
    for i, instr in enumerate(ir):
        hex_bytes = ", ".join(f"0x{b:02X}" for b in instr.bytes_)
        print(f"Instruction {i}:")
        print(f"  op: {instr.op.name}")
        print(f"  A = {instr.A}")
        print(f"  B = {instr.B}")
        print(f"  bytes: {hex_bytes}\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        json_data = json.load(f)

    ir = parse_json_program(json_data)
    write_binary(ir, args.output)

    if args.test:
        print_ir_for_test(ir)


if __name__ == "__main__":
    main()
