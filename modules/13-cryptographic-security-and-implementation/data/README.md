# Test data

`acvp_ml_kem.json` is a subset of the NIST ACVP sample vectors for ML-KEM (FIPS 203): key generation (5 per parameter set), encapsulation (5 per set), and all decapsulation and key-check vectors in the sample, which include modified-ciphertext and malformed-key cases.

- Source: https://github.com/usnistgov/ACVP-Server, `gen-val/json-files/ML-KEM-keyGen-FIPS203` and `ML-KEM-encapDecap-FIPS203`, file `internalProjection.json`.
- Commit: recorded inside the JSON (`commit`).
- Licence: the ACVP-Server README states that software developed by NIST employees is not subject to copyright protection within the United States.
- Regenerate with `python3 tools/extract_acvp.py PATH_TO_ACVP_SERVER_CLONE`.

These are sample vectors. They show that lab 11 computes the same function as FIPS 203 on those inputs. They are not a validation of any implementation.
