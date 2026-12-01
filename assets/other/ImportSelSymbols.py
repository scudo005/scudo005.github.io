#@category Symbol
import hashlib
import io
from ghidra.program.model.symbol.SourceType import USER_DEFINED

MAX_LEN = 2000

def sanitize_name(name):
    if len(name) <= MAX_LEN:
        return name, False
    digest = hashlib.md5(name.encode("utf-8")).hexdigest()[:8]
    short_name = name[:MAX_LEN - 9] + "_" + digest
    return short_name, True

f = askFile("Seleziona ghidra_typed.txt", "Importa")
fm = currentProgram.getFunctionManager()
mem = currentProgram.getMemory()

count = 0
truncated = 0
skipped = 0
errors = 0

with io.open(f.absolutePath, "r", encoding="utf-8") as fh:
    for line in fh:
        pieces = line.strip().split()
        if len(pieces) < 2:
            continue

        orig_name = pieces[0]
        addr = toAddr(pieces[1])
        kind = pieces[2] if len(pieces) > 2 else "l"

        if addr is None or not mem.contains(addr):
            skipped += 1
            continue

        name, was_truncated = sanitize_name(orig_name)

        try:
            if kind == "f":
                func = fm.getFunctionAt(addr)
                if func is not None:
                    func.setName(name, USER_DEFINED)
                else:
                    if getInstructionAt(addr) is None:
                        disassemble(addr)
                    created = createFunction(addr, name)
                    if created is None:
                        createLabel(addr, name, True)
            else:
                createLabel(addr, name, True)

            if was_truncated:
                setPlateComment(addr, "Full symbol name:\n" + orig_name)
                truncated += 1

            count += 1
        except Exception as e:
            print("Errore su {} @ {}: {}".format(name[:60], addr, e))
            errors += 1

print("Fatto! Importati: {}, troncati (>2000 char): {}, saltati: {}, errori: {}".format(
    count, truncated, skipped, errors
))