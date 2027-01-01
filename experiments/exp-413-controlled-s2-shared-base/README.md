# Exp-413: shared-base controlled S2 cleanup probe

## Scope

This probe composes the Exp-399 two-symbol base with the Exp-403 L0 S2 map, then runs an Exp-411-style controlled inverse-stream round trip on the `last` register for old-L1 inputs. After the L0 map, the existing `shift[1]` bit is one exactly on old-L1 inputs, so it serves as the selector without allocating a new qubit.

This is a cleanup probe only. It does not append the L1 S2 arithmetic update or the L2 suffix, so it is not a complete all-branch S2 map.

## Measurements

The round trip passed on the full 768-prefix audit set: 256 each for old L=0, L=1, and L=2. Every output matched the shared base plus L0 model, S3 stayed unchanged, borrowed work returned, and the temporary high L bit was clean. There were zero off-branch mismatches, zero off-branch phase flips, and zero total phase flips.

| Resource | Measured |
| --- | ---: |
| Peak qubits | 78 |
| Static paid Toffolis | 3,685 |
| Peak borrowed wires | 27 |
| Wires clean on every branch for unconditional HMR scratch | 13 |
| Peak HMR scratch use | 6 |

The HMR scratch set uses the 12 clean B1 wires plus the clean high L bit. The allocator prioritizes branch-local work wires, which may be live on inactive branches because the wrapper gates their operations, while HMR scratch stays clean on every branch because HMR itself is unconditional.

## Remaining work

The selector-controlled cleanup passes at Q78. The full L1 suffix still needs a selector schedule that stays valid while the L1 branch changes its L and shift output bits, then restores the selector scratch. The L2 suffix also remains uncomposed. This probe makes no claim that a complete Q78 map is impossible.

## Reproduce

From the prepared repository root:

```powershell
& '..\..\.venv\Scripts\python.exe' 'experiments\exp-413-controlled-s2-shared-base\controlled_s2_probe.py'
```

The exact machine-readable result is in [`result.json`](result.json).
