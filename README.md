# ProvenGate: 1-hour setup

## 0-20 min: Azure (portal.azure.com)
1. Resource group `provengate-rg`.
2. Function App: plan **Flex Consumption**, runtime **Python 3.12**. Note the app name and its storage account name.
3. Storage account > Containers > add `trusted`.
4. Key Vault (permission model: Azure RBAC). In its Access control (IAM), give **yourself** "Key Vault Crypto Officer". Wait a few minutes, then Keys > Generate > RSA, name `provengate-key`.

## 20-35 min: GitHub and login
1. New GitHub repo. Upload everything in this folder, keeping the folders (including `.github`).
   The first run will fail because setup is not finished. That is expected.
2. Azure: create a **Managed Identity** `provengate-id` in `provengate-rg`.
3. In it: Federated credentials > Add > "GitHub Actions deploying Azure resources".
   Enter your GitHub username, repo name, entity **Branch**, branch `main`.
4. Give `provengate-id` these roles (Access control > Add role assignment > Managed identity):
   - Resource group: Contributor
   - Key Vault: Key Vault Crypto User
   - Storage account: Storage Blob Data Contributor
5. GitHub repo > Settings > Secrets and variables > Actions > **Variables** tab. Add:
   `AZURE_CLIENT_ID` (identity overview), `AZURE_TENANT_ID` (search "Tenant properties"),
   `AZURE_SUBSCRIPTION_ID`, `RG` (provengate-rg), `APP`, `VAULT`, `STORAGE` (names only, no URLs).

## 35-45 min: First deploy
Actions > deploy > Run workflow. When green, open `https://<your app's default domain>/api/hello`.

## 45-60 min: Demo
| Test | How | Expected |
|---|---|---|
| Good release | Run deploy | Goes live |
| Tampered package | Run deploy with **tamper** ticked | Gate says BLOCKED |
| Vulnerable library | Add `PyYAML==5.3` to app/requirements.txt and commit | Scan fails. Remove it afterwards |
| Live tampering | See below, then Actions > watch > Run workflow | Detects and rolls back |

Live tampering: on your laptop, change the message in `app/function_app.py` (do not commit).
Zip the *contents* of `app` as `bad.zip`, run `az login`, then:

    az functionapp deployment source config-zip --build-remote true -g provengate-rg -n <APP> --src bad.zip

The watch run shows red on purpose when it finds tampering.

## Limits to state honestly
- The hash is reported by the app itself, so a clever attacker could fake it. A stronger version reads the deployed package from outside.
- The watch checks `function_app.py` only.
- GitHub's scheduled runs can be delayed, so start watch by hand during the demo.
- No dashboard yet: the Actions run history is your log.
- The same identity signs and verifies. A stronger version uses two identities.

After evaluation, delete `provengate-rg` to stop charges.
