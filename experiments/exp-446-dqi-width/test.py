"""Small independent examples for the V7 screening rules."""
from transport import move, offsets
from width import np, scan


def example(middle, src=0, dst=1):
    op = np.array([49, middle, 49], dtype=np.uint8)
    triple = np.array([[2, 2], [3, 3], [0, 1]], dtype=np.uint32)
    two = np.array([[src], [dst]], dtype=np.uint32)
    one = np.array([src], dtype=np.uint32)
    loc = offsets(op, 2)
    return lambda back, relaxed: move(loc, 0, 1, op, *triple, *two, one, back, relaxed)


if __name__ == "__main__":
    assert example(33)(False, False) == 0
    assert example(33, 0, 2)(False, False) == 6
    assert example(32)(False, False) == 5
    assert example(32)(False, True) == 0
    assert example(80)(False, False) == 4
    assert example(80)(False, True) == 0
    assert example(80, 1)(True, True) == 4
    def u(*a):
        return np.array(a, dtype=np.uint32)
    # A clean ancilla is consumed by CCX and returned by HMR.
    result = scan(np.array([49, 80], dtype=np.uint8), u(0), u(1), u(840),
                  u(), u(), u(840), u(0), u())
    assert result[0][841] == 1 and result[-2] == 60
    print("transport and relation checks passed")
