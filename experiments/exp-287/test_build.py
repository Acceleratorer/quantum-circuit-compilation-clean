"""Receipt boundary regression checks; fixtures are not verifier evidence."""
from build_current import INV, check_receipt


def main():
    good = dict(status='PASS', circuit_sha256=INV, verified_shots=1254400, score=59855.5)
    check_receipt(good, 1254400)
    for key, value in [('status','FAIL'), ('circuit_sha256','0'*64), ('verified_shots',1254399),
                       ('score',59875.75300325285), ('score',float('nan'))]:
        try:
            check_receipt({**good, key:value}, 1254400)
        except AssertionError:
            pass
        else:
            raise AssertionError(f'Invalid {key} accepted')
    print('PASS: five invalid local receipt boundary cases rejected')


if __name__ == '__main__':
    main()
