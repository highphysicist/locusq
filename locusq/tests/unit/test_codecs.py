from locusq.core.codecs import BitPackedBooleans


def test_bitpacked_round_trip() -> None:
    values = [True, False, True, True, False, False, False, True, True]
    encoded = BitPackedBooleans.encode(values)
    assert [encoded.decode(i) for i in range(len(values))] == values
    assert encoded.storage_bits == 16

