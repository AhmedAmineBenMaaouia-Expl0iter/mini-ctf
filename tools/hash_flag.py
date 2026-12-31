"""Print the SHA-256 of a flag, to put in challenge.yml. The flag is not displayed."""

import getpass
import hashlib
import re
import sys

FLAG_FORMAT = re.compile(r"CTF\{[\x21-\x7a]{16,}\}")


def hash_flag(flag):
    if not FLAG_FORMAT.fullmatch(flag):
        raise ValueError("A flag looks like CTF{...} with at least 16 characters inside.")
    return hashlib.sha256(flag.encode()).hexdigest()


if __name__ == "__main__":
    try:
        print(hash_flag(getpass.getpass("Flag: ").strip()))
    except ValueError as error:
        sys.exit(str(error))
