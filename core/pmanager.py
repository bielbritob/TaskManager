class ProcessInfo():
    def __init__(self, pid, name, parent_pid, threads, path, icon):
        self.pid = pid
        self.name = name
        self.parent_pid = parent_pid
        self.threads = threads
        self.path=path
        self.icon=icon
    def __repr__(self):
        print(self.path)
        return f"{self.pid} {self.threads} {self.parent_pid} {self.name} {self.path} {self.icon}"


