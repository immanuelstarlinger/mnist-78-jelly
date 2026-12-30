# 95.18% on MNIST in 78 bytes of Jelly

[**mnist78.jelly**](mnist78.jelly) is a complete [Jelly](https://github.com/DennisMitchell/jellylanguage) program, weights included. It takes one 28 x 28 matrix of pixels from 0 to 255 and returns the digit. [mnist78.txt](mnist78.txt) shows the same program as readable text.

| Images | Correct | Accuracy |
| --- | ---: | ---: |
| MNIST test | 9,518 / 10,000 | **95.18%** |
| MNIST train | 56,770 / 60,000 | 94.62% |

- Size: 78 bytes in the Jelly code page, no final newline (38 of them are weights)
- SHA-256: `07ff2633eda760d374cbfc4231dc7ea690982f1c5c0bc672c40e10eddace4a83`
- Run in the Jelly interpreter at commit 70c9fd9, with one expression adapted for Python 3.14

```sh
python verify.py            # downloads Jelly and the test set, reruns all 10,000 images
python verify.py --quick 200
```

## Credits

**The program structure is not mine.** Everything except the weights is identical to [AngadBasandrai's 78-byte entry](https://github.com/AngadBasandrai/mnist-78) (95.08%), which builds on MancerAI's 80-byte program. The gradient and projection idea goes back to SolsticeEm73365.

## How the weights were chosen

The weights were searched from random starting points on the 60,000 MNIST training images only. The published weights were measured for comparison but never used as a starting point.

Three programs from this search were each run once on the test images: 80 bytes (94.62%), 78 bytes (95.18%) and 77 bytes (94.90%). This is the only one that reached 95%. Developed with Claude Code.
