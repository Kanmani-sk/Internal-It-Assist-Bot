import pickle
md = pickle.load(open('backend/data/metadata.pkl', 'rb'))
print(f'Total chunks: {len(md)}')
for i, m in enumerate(md):
    print(f'[{i}] {m["filename"]} | {m["chunk_text"][:80]}')
