\# Maya AI Licensing Module



\## Overview



This package provides a reconstructed licensing client for Maya AI.



It communicates with the Maya License Manager activation API and protects locally stored activation credentials using Windows DPAPI.



This is a clean reconstruction based on the inspected License Manager API contract. It is not claimed to be the original compiled Maya implementation.



\## Modules



\- `activation.py`: Activation-key validation, HTTP activation and verification.

\- `secure\_store.py`: Windows DPAPI encryption and encrypted credential storage.

\- `service.py`: High-level activation, saved-license verification and logout.

\- `\_\_init\_\_.py`: Public package exports.



\## API endpoints



The client uses:



\- `POST /activate`

\- `POST /verify-key`



Both requests send:



\- `activation\_key`

\- `device\_id`



Successful responses provide license validity, tier and optional expiry data.



\## Credential protection



Credentials are encrypted using Windows DPAPI for the current Windows user.



Default storage location:



`%LOCALAPPDATA%\\MayaAI\\licensing\\credential.dat`



The application must not log activation keys or device identifiers.



\## Example



```python

from maya.licensing import LicenseClient, LicensingService



client = LicenseClient("https://YOUR-LICENSE-SERVER")

licensing = LicensingService(client)



result = licensing.activate(

&#x20;   activation\_key="YOUR-ACTIVATION-KEY",

&#x20;   device\_id="YOUR-DEVICE-ID",

)



print("Activated:", result.valid)

```



Use the actual configured license server URL in deployment. Never put private signing keys or administrator tokens in this client.



\## Verification



Run tests from the repository root:



```powershell

$env:PYTHONPATH = "$PWD\\src"

py -3 -m unittest discover -s tests -p "test\_\*.py" -v

```



\## Important limitations



\- Online verification requires network connectivity.

\- No offline license authorization is implemented.

\- The client does not contain the server's private signing key.

\- Integration with Maya's compiled onboarding and entitlement modules remains a separate task.

\- Production deployment requires review of storage permissions, credential lifecycle and server configuration.
