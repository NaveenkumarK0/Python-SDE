words = ["naveen", "python", "chennai", "python", "naveen", "learning", "python"]

freq = {}

for w in words:
    if w in freq:
        freq[w] += 1
    else:
        freq[w] = 1

print(freq)