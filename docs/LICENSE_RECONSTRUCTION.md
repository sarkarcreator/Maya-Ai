# Maya AI Licensing Reconstruction

## Evidence source
Installed Maya package inventory. The following components are compiled
Python extension modules; original Python source was not present.

## Core modules

| Component | Installed path | Size | Status |
|---|---|---:|---|
| account_client | _internal/account_client.cp312-win_amd64.pyd | 329728 | COMPILED_ONLY |
| account_login | _internal/account_login.cp312-win_amd64.pyd | 350208 | COMPILED_ONLY |
| entitlements | _internal/config/entitlements.cp312-win_amd64.pyd | 257024 | COMPILED_ONLY |
| license | _internal/license.cp312-win_amd64.pyd | 422400 | COMPILED_ONLY |
| maya_trial | _internal/maya_trial.cp312-win_amd64.pyd | 539136 | COMPILED_ONLY |
| onboarding_gate | _internal/onboarding_gate.cp312-win_amd64.pyd | 470016 | COMPILED_ONLY |

## Recovered behavioral identifiers

### Account and login
- activate_license
- activate
- load_license
- save_account
- forget_account
- verify_with_server
- trial_credential
- google_sign_in_plan

### License verification
- MAYA_LICENSE_API_BASE
- MAYA_REQUIRE_SIGNED_LICENSE
- PLAN_RECHECK_INTERVAL
- VERIFY_INTERVAL
- verify_response_signature
- plan_signing_payload
- refresh_plan_now
- save_verified

### Trial and onboarding
- TRIAL_FILE_NAME
- trial_secret
- trial_id
- trial_marks
- trial_mode
- trial_over
- onboarding_gate
- trial_set_key
- onboarding_first_job

### Entitlements
- current_tier
- entitled_tier
- declarations_for_plan
- is_allowed
- refresh_tier
- basic
- pro

## Reconstruction rules
1. These identifiers are evidence, not complete source implementations.
2. Do not copy compiled binaries and label them as source code.
3. Never store real activation keys, API tokens, passwords, or device secrets in Git.
4. Implement a clean client compatible with the separately maintained Maya License Manager API.
5. Test activation, device binding, verification, expiry, revocation, and offline behavior.
6. Keep trial handling separate from paid-license entitlement checks.

## Current conclusion
The licensing subsystem is COMPILED_ONLY. A compatible implementation
must be reconstructed and tested; exact original source recovery is
not established.
