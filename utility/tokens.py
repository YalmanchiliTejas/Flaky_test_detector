import tiktoken
from typing import Sequence, Dict, Any

def get_encoding(model):
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    return encoding
def count_tokens(text, model)-> int:

    encoding = get_encoding(model)
    tokens = encoding.encode(text)
    return len(tokens)
def count_tokens_chat(model, messages:Sequence[Dict[str, Any]]):

    count = 0
    for message in messages:
        count += count_tokens(str(message.get("content", "")), model) + 3
    return count
