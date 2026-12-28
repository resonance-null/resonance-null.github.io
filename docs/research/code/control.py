"""Interference on a control. Python 3, no dependencies."""
from cmath import exp
from math import cos, isclose, pi, sin, sqrt


def control(target0, target1):
    """Two unit-norm branch vectors, with equal initial control weights."""
    if len(target0) != len(target1):
        raise ValueError("Both branches need the same basis.")
    for v in (target0, target1):
        if not isclose(sum(abs(z)**2 for z in v), 1.0, rel_tol=1e-12):
            raise ValueError("Expected normalized branch vectors.")
    p = sum(abs(a+b)**2 for a, b in zip(target0, target1)) / 4
    return p, 2*p - 1


def rx_zero(theta):
    return cos(theta/2), -1j*sin(theta/2)


if __name__ == "__main__":
    for angle in (0, pi/2, pi):
        p, x = control((1,), (exp(1j*angle),))
        assert isclose(p, (1+cos(angle))/2, abs_tol=1e-12)
        print(f"phase {angle/pi:.1f}π  P(+)={p:.6f}")
    for theta in (-pi/2, 3*pi/2):
        v = rx_zero(theta)
        _, x = control((1, 0), v)
        assert isclose(x, cos(theta/2), abs_tol=1e-12)
        print(f"RX({theta/pi:.1f}π)  X={x:+.6f}")
    # A common phase on BOTH branches has no effect.
    p, x = control((1j, 0), tuple(1j*z for z in rx_zero(-pi/2)))
    assert isclose(x, 1/sqrt(2), abs_tol=1e-12)
