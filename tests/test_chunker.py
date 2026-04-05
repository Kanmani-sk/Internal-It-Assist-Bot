from backend.utils.chunker import split_into_chunks as chunk_text

def test_chunk_text():
    # Construct a string exactly long enough to force splitting based on 2000 chars standard limit
    text = "A" * 3000
    
    chunks = chunk_text(text)
    
    # We expect 2 chunks
    assert len(chunks) == 2
    
    # The first chunk should hit the 2000 character size limit exactly
    assert len(chunks[0]) == 2000
    
    # The second chunk should contain the remaining 1000 characters + the 200 character overlap
    assert len(chunks[1]) == 1200
    
    # Check if the split happened correctly (overlap included)
    assert chunks[1].startswith("A" * 200)

def test_chunk_text_small():
    # A string well within the 2000 character limit
    text_small = "B" * 500
    
    chunks = chunk_text(text_small)
    
    assert len(chunks) == 1
    assert chunks[0] == "B" * 500
