import numpy as np
from app.embeddings.encoder import FakeEncoder, get_encoder

def test_fake_encoder_deterministic():
    enc = FakeEncoder(dim=8)
    v1 = enc.encode("hello world")
    v2 = enc.encode("hello world")
    np.testing.assert_array_equal(v1, v2)

def test_fake_encoder_different_inputs_give_different_vectors():
    enc = FakeEncoder(dim=8)
    v1 = enc.encode("hello")
    v2 = enc.encode("world")
    assert not np.array_equal(v1, v2)

def test_fake_encoder_returns_correct_shape():
    enc = FakeEncoder(dim=384)
    v = enc.encode("foo")
    assert v.shape == (384,)

def test_fake_encoder_normalized():
    enc = FakeEncoder(dim=8)
    v = enc.encode("test")
    assert abs(np.linalg.norm(v) - 1.0) < 1e-6
