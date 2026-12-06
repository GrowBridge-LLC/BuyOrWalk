# Verify a BuyOrWalk preview image

The image verifier recognizes three screenshots selected for the 0.33 walkthrough. They show the assembled computer, the GPU gauges and the end-of-test cleanup choices. Each uses simulated data. The maintainer inspected the images and recorded the SHA-256 of each exact file.

Use Python 3.9 or later. Supply the bytes of one PNG on standard input. In Windows Command Prompt, this command checks the gauges screenshot from a copy of the gallery. It prints `gauges` and exits successfully when the bytes match.

```console
python -I -B scripts/verify_preview_image.py < gui\help\gauges.png
```

The verifier accepts no pathname and opens no image file. Your shell chooses the input. For offline use, redirect from a file stored on a physically attached drive. A mapped drive, network share or link to one can cause the shell to read through the network. A crop or re-encoding changes the digest. The result covers the bytes supplied to this command. Inspection logs, reports and source history require separate privacy checks.

The publishing checkout runs a local privacy scan and independent review before pushing. This revision contains the image verifier. A fresh clone does not install the maintainer's push checks.

Run the unit tests with `python -I -B -m unittest discover -s tests -p test_preview_image.py`. The same suite also calls the verifier on each of the three original files in `gui/help`. Set `BOW_PREVIEW_IMAGES_REQUIRED=1` for a gallery check so a missing directory or image fails the run. This gallery revision includes the verifier and all three screenshots.

## Security review

On December 6, 2026, Daybreak completed a high-depth static review of the six files in the initial verifier commit and reported zero findings. Its scope covered the verifier, its tests and the accompanying text. The Windows application and the screenshots were outside that revision. The three gallery images received a separate visual, metadata and file-hash check. [Reviewed commit](https://github.com/GrowBridge-LLC/BuyOrWalk/commit/2b5f8c9cf251f0cb1a366b82e263ab775f6fd8ce)
