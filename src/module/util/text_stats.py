def text_stats(data):
    text = data["text"]
    words = text.split()
    return {
        "chars": len(text),
        "words": len(words),
        "longest_word": max(words, key=len),
    }
