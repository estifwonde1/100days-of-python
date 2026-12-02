def read_stream(file_path):
    with open(file_path, "r") as f:
        for line in f:
            yield line.strip()

# Pipeline chaining without loading into memory
stream = read_stream("server_logs.txt")
errors = (line for line in stream if "ERROR" in line)

for err in errors:
    print(err)
