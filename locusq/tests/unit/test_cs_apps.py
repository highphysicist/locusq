import numpy as np

from locusq.apps.cs import AgentMemory, HashBucketIndex, MemoryRecord, VectorStore


def test_hash_bucket_collision_chain() -> None:
    index: HashBucketIndex[str, int] = HashBucketIndex(bucket_count=1)
    index.insert("a", 1)
    index.insert("b", 2)
    assert index.lookup_problem("b").matching_indices() == [1]


def test_vector_store_and_agent_memory() -> None:
    store = VectorStore(np.asarray([[1.0, 0.0], [0.0, 1.0]]), ["x", "y"])
    assert store.top_k(np.asarray([0.9, 0.1]), 1) == [0]
    memory = AgentMemory()
    memory.add(MemoryRecord("x", np.asarray([1.0, 0.0]), frozenset({"keep"})))
    memory.add(MemoryRecord("y", np.asarray([0.0, 1.0]), frozenset({"drop"})))
    found = memory.retrieve(np.asarray([1.0, 0.0]), required_tags={"keep"})
    assert [record.content for record in found] == ["x"]

