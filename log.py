def log_new_test(thread: int, exam : str, year : int):
    log = open(f"log/log{str(thread)}.txt", "a")
    log.write(f"\n---{exam}: {year}---\n")
    log.close()
    
def log_output(thread: int, probnum : int, output : str):
    log = open(f"log/log{str(thread)}.txt", "a")
    log.write(f"{probnum} : {output.upper()}\n")
    log.close()

def log_clear(thread: int):
    log = open(f"log/log{str(thread)}.txt", "w")
    log.close()