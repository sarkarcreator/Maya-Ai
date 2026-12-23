\# Maya AI Licensing Integration Map



\## 1. Purpose



This document defines the proposed integration architecture between the reconstructed Maya AI licensing client and the Maya application.



The original licensing modules were found as compiled Python extension modules. Their exact source implementations and internal interfaces have not been recovered.



This document describes a proposed compatible architecture, not a claim about the original internal implementation.



\## 2. Existing Evidence



The installed Maya package contains these compiled-only components:



\- account\_client

\- account\_login

\- config.entitlements

\- license

\- maya\_trial

\- onboarding\_gate



Recovered identifiers include:



\- activate\_license

\- verify\_with\_server

\- save\_account

\- load\_license

\- forget\_account

\- current\_tier

\- entitled\_tier

\- declarations\_for\_plan

\- is\_allowed

\- refresh\_tier

\- trial\_mode

\- trial\_over

\- onboarding\_gate



These identifiers are evidence for further investigation, not confirmed function signatures.



\## 3. Proposed Architecture



\### Layer A: Onboarding



Responsibilities:



\- Accept an activation key or supported account login.

\- Obtain a stable device identifier.

\- Display activation and verification errors.

\- Avoid logging credentials.



\### Layer B: Licensing Client



Existing reconstructed module:



`src/maya/licensing/activation.py`



Responsibilities:



\- Validate activation-key format.

\- Communicate with the license server.

\- Activate a license.

\- Verify an existing activation.

\- Parse server responses.



\### Layer C: Secure Credential Storage



Existing reconstructed module:



`src/maya/licensing/secure\_store.py`



Responsibilities:



\- Protect credentials using Windows DPAPI.

\- Save encrypted credentials.

\- Load credentials for verification.

\- Remove local credentials on logout.



\### Layer D: Licensing Service



Existing reconstructed module:



`src/maya/licensing/service.py`



Responsibilities:



\- Coordinate activation and credential storage.

\- Verify saved credentials online.

\- Provide a controlled logout operation.



\### Layer E: Entitlement Adapter



Proposed future module:



`src/maya/licensing/entitlements.py`



Responsibilities:



\- Convert verified license information into application access decisions.

\- Support Basic and Pro tiers.

\- Keep feature declarations centralized.

\- Deny premium access when verification fails.

\- Avoid granting access based only on locally editable tier values.



This module has not yet been implemented.



\## 4. Proposed Activation Flow



1\. User enters an activation key.

2\. Maya obtains the device identifier.

3\. LicensingService sends activation request.

4\. Server validates the key and device binding.

5\. Successful credentials are encrypted locally.

6\. The application receives the verified license result.

7\. The entitlement adapter determines permitted features.



\## 5. Proposed Startup Verification



1\. Maya loads the encrypted credential.

2\. LicensingService verifies it with the server.

3\. The server checks activation status, device binding and expiry.

4\. A valid response supplies the current tier.

5\. Maya applies the corresponding feature permissions.

6\. Network or verification failures must follow an explicitly designed fail-closed policy.



No offline authorization is currently implemented.



\## 6. Device Binding



The license server binds an activation key to the first successfully activated device.



Subsequent verification must use the same device identifier.



A device reset or license revocation must be handled through the authorized License Manager administration workflow.



\## 7. Trial Separation



Trial functionality must remain separate from paid-license verification.



The original package contains trial-related identifiers, but the exact trial algorithm has not been recovered.



Do not implement trial expiration or trial bypass behavior based on guesses.



\## 8. Security Requirements



\- Never embed server private signing keys in Maya.

\- Never store plaintext activation keys.

\- Never log credentials or authorization tokens.

\- Use HTTPS for remote license server communication.

\- Validate server responses.

\- Treat local files as untrusted input.

\- Do not grant Pro access based on an unverified local setting.

\- Keep the installed application and safety backup unchanged during reconstruction.



\## 9. Current Implementation Status



| Component | Status |

|---|---|

| Activation client | Implemented |

| Online verification client | Implemented |

| DPAPI credential protection | Implemented |

| Licensing service | Implemented |

| Unit tests | 10 passing |

| Entitlement adapter | Pending |

| Onboarding integration | Pending |

| Trial reconstruction | Pending |

| Main Maya application integration | Pending |



\## 10. Next Engineering Steps



1\. Inspect available interfaces and metadata of compiled licensing modules.

2\. Document verified function signatures and response structures.

3\. Implement the entitlement adapter using confirmed server responses.

4\. Add tests for Basic and Pro access decisions.

5\. Design onboarding integration without changing the installed application.

6\. Run complete regression tests.

7\. Review the complete source before any Git commit or push.



\## 11. Recovery Limitation



The reconstructed source is a clean implementation based on recovered readable files, binary identifiers and the separately inspected License Manager API.



It is not a byte-for-byte restoration of the original Maya source code.
