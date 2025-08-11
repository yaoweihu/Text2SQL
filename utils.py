import orjson


def write_jsonl_file(path, data_list):
    """
    Write each item in data_list to path as JSONL lines.
    Overwrites the file if it exists.
    """
    with open(path, "w", encoding="utf-8") as f:
        for item in data_list:
            line_bytes = orjson.dumps(item)
            line_str = line_bytes.decode("utf-8")
            f.write(line_str + "\n")


