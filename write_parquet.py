import json
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

ROWS_PER_FILE = 100_000
OUTPUT_DIR = Path("parquet_output")
OUTPUT_DIR.mkdir(exist_ok=True)

buffer = []
file_index = 0
schema = None

for raw in incoming_json_stream():
    buffer.append(json.loads(raw))

    if len(buffer) >= ROWS_PER_FILE:
        if schema is None:
            table = pa.Table.from_pylist(buffer)
            schema = table.schema
        else:
            table = pa.Table.from_pylist(buffer, schema=schema)

        pq.write_table(
            table,
            OUTPUT_DIR / f"events_{file_index:08d}.parquet",
            compression="zstd",
            row_group_size=ROWS_PER_FILE,
        )

        buffer.clear()
        file_index += 1
