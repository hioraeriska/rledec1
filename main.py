"""Fast run-length decoder.

Reads the single input file, expands each letter/count pair, and writes
the decoded bytes plus one LF to the matching output file. The scan works
on raw bytes so no text decoding or regular-expression module is loaded.
"""

import os

# One-byte values indexed by byte code, so a run is a bytes multiplication
# instead of a fresh bytes([letter]) construction for every pair.
SINGLE = [bytes([code]) for code in range(256)]


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    with open(input_dir + "/" + name, "rb") as handle:
        data = handle.read()

    # Reserve capacity for the largest answer, then empty it: appends
    # then grow into the reserved buffer instead of repeatedly copying
    # a growing bytearray on long lines.
    out = bytearray(1000000)
    del out[:]
    current = b""
    count = 0
    single = SINGLE
    # The line ends with one LF. In the digit branch LF (10) turns the
    # final count c into c * 10 - 38, which the flush below undoes with
    # (count + 38) // 10, so the loop needs no slice copy or LF check.
    # Flushing unconditionally at each letter also removes a branch:
    # before the first letter current is empty and count is zero.
    for byte in data:
        if byte >= 97:  # a-z starts a new pair
            out += current * count
            current = single[byte]
            count = 0
        else:  # a decimal digit extends the count
            count = count * 10 + byte - 48
    out += current * ((count + 38) // 10)
    out.append(10)

    with open(output_dir + "/" + name[:-2] + "out", "wb") as handle:
        handle.write(out)


main()
