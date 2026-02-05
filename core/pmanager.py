class ProcessInfo():
    def __init__(self, pid, name, parent_pid, threads):
        self.pid = pid
        self.name = name
        self.parent_pid = parent_pid
        self.threads = threads

    def __repr__(self):
        return f"{self.pid:<6} {self.threads:<4} PPID:{self.parent_pid:<6} {self.name}"

