import os
import argparse
import multiprocessing as mp
import numpy as np
import tiktoken
from datasets import load_dataset
from tqdm import tqdm

parser = argparse.ArgumentParser()
parser.add_argument("--output-dir", default=None)
args, _ = parser.parse_known_args()

local_dir = "edu_fineweb10B"
remote_name = "sample-10BT"
shard_size = int(1e8)

DATA_CACHE_DIR = args.output_dir or os.path.join(os.path.dirname(__file__), local_dir)
os.makedirs(DATA_CACHE_DIR, exist_ok=True)

fw = load_dataset(
    "HuggingFaceFW/fineweb-edu",
    name=remote_name,
    split="train",
    token=True,
)

enc = tiktoken.get_encoding("gpt2")
eot = enc._special_tokens["<|endoftext|>"]

def tokenize(doc):
    tokens = [eot]
    tokens.extend(enc.encode_ordinary(doc["text"]))
    tokens_np = np.array(tokens)
    assert (0 <= tokens_np).all() and (tokens_np < 2**16).all()
    return tokens_np.astype(np.uint16)

def write_datafile(filename, tokens_np):
    np.save(filename, tokens_np)

def shard_filename(shard_index):
    split = "val" if shard_index == 0 else "train"
    return os.path.join(DATA_CACHE_DIR, f"edufineweb_{split}_{shard_index:06d}.npy")

# find the first shard that hasn't been written yet
start_shard = 0
while os.path.exists(shard_filename(start_shard)):
    start_shard += 1

if start_shard > 0:
    print(f"Resuming from shard {start_shard} ({start_shard} shards already complete)")

# read the checkpoint so we know how many docs to skip
checkpoint_path = os.path.join(DATA_CACHE_DIR, "checkpoint.txt")
docs_to_skip = 0
if start_shard > 0:
    if os.path.exists(checkpoint_path):
        with open(checkpoint_path) as f:
            docs_to_skip = int(f.read().strip())
        print(f"Skipping {docs_to_skip} already-processed documents")
    else:
        print("No checkpoint found — reprocessing from scratch despite existing shards")
        start_shard = 0

if __name__ == "__main__":
    nprocs = max(1, os.cpu_count()//2)
    with mp.Pool(nprocs) as pool:
        shard_index = start_shard
        all_tokens_np = np.empty((shard_size,), dtype=np.uint16)
        token_count = 0
        progress_bar = None
        doc_index = 0

        for tokens in pool.imap(tokenize, fw.skip(docs_to_skip), chunksize=16):
            doc_index += 1
            if token_count + len(tokens) < shard_size:
                all_tokens_np[token_count:token_count+len(tokens)] = tokens
                token_count += len(tokens)
                if progress_bar is None:
                    progress_bar = tqdm(total=shard_size, unit="tokens", desc=f"shard {shard_index}")
                progress_bar.update(len(tokens))
            else:
                filename = shard_filename(shard_index)
                remainder = shard_size - token_count
                progress_bar.update(remainder)
                all_tokens_np[token_count:token_count+remainder] = tokens[:remainder]
                write_datafile(filename, all_tokens_np)
                with open(checkpoint_path, "w") as f:
                    f.write(str(docs_to_skip + doc_index))
                shard_index += 1
                progress_bar = None
                all_tokens_np[0:len(tokens)-remainder] = tokens[remainder:]
                token_count = len(tokens)-remainder
