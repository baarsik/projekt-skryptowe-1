# Azure deployment

[Bicep](main.bicep) defines the project infrastructure. GitHub Actions deploys
application code separately using **validate → migrate → deploy**. The API
deployment and database migration jobs use separate identities, each trusted only
for this repository's `main` branch.

## Resources

| Resource | Name |
| --- | --- |
| Project resource group | `rg-projekt-skryptowe-1-dev` |
| Static Web App | `projekt-skryptowe-1-web` |
| Python App Service | `projekt-skryptowe-1-api-baarsik` |
| API deployment identity | `id-projekt-skryptowe-1-deploy` |
| Migration identity | `id-projekt-skryptowe-1-migrate` |
| SQL database | `rachunki-db` on `grandduchy-server` |

The API shares the existing B1 App Service plan. SQL belongs to the shared
`GrandDuchyResourceGroup-PolandCentral` resource group. See the [parameters](dev.bicepparam)
and [hosting parameters](hosting.dev.bicepparam) for exact resource settings.
The SQL free limit pauses the database on exhaustion rather than allowing paid
overage; its configured idle auto-pause delay is 60 minutes.

## Database access

The migration identity and GitHub federation were provisioned on 2026-11-07.
The migration job uses GitHub-hosted `ubuntu-24.04` and Azure SQL's public endpoint.
The server must have public network access enabled in **Selected networks** mode.

1. As the Microsoft Entra database administrator, connect to **`rachunki-db`**
   and run [grant-database-access.sql](sql/grant-database-access.sql). This gives
   the migrator schema-change and data permissions in `dbo` and the API CRUD access.
2. Deploy [migration-firewall.bicep](migration-firewall.bicep) once from the repo
   root as an administrator who can create custom roles and assign them on the
   SQL server. The role grants firewall rule creation and deletion on
   `grandduchy-server`. The full subscription deployment includes this module.

   ```sh
   migration_principal_id=$(az identity show \
     --resource-group rg-projekt-skryptowe-1-dev \
     --name id-projekt-skryptowe-1-migrate \
     --query principalId --output tsv)
   az deployment group what-if \
     --resource-group GrandDuchyResourceGroup-PolandCentral \
     --template-file infra/migration-firewall.bicep \
     --parameters sqlServerName=grandduchy-server migrationPrincipalId="$migration_principal_id"
   az deployment group create \
     --resource-group GrandDuchyResourceGroup-PolandCentral \
     --template-file infra/migration-firewall.bicep \
     --parameters sqlServerName=grandduchy-server migrationPrincipalId="$migration_principal_id"
   ```

3. Set `AZURE_SQL_MIGRATION_CLIENT_ID` in GitHub **Settings → Secrets and variables
   → Actions → Variables** to the migration identity's public client ID. Retrieve
   it with Azure CLI.

   ```sh
   az identity show \
     --resource-group rg-projekt-skryptowe-1-dev \
     --name id-projekt-skryptowe-1-migrate \
     --query clientId --output tsv
   ```

4. Start **Application CI/CD** on `main` from the Actions tab.

The job signs in using OIDC, gets the runner's public IPv4 from `api.ipify.org`
and adds a server firewall rule for that one address. It waits for an
authenticated SQL connection using the Azure CLI credential, runs
`alembic upgrade head` and reference seeding from the validated backend ZIP,
then removes the rule even if migration or seeding fails. Both application
deployments require a successful migration job, including firewall cleanup.
Demo seeding is local. Migrations and seeding run as explicit commands.

If the runner is forcibly terminated or the cleanup step fails, check the
server's firewall rules. Substitute the workflow run ID and attempt number in
the deletion command.

```sh
az sql server firewall-rule delete \
  --resource-group GrandDuchyResourceGroup-PolandCentral \
  --server grandduchy-server \
  --name 'rachunki-gha-RUN_ID-RUN_ATTEMPT'
```

## API runtime settings

The Python App Service connects to `rachunki-db` using its system-assigned managed
identity (`APP_ENV=azure`, `DB_HOST`, `DB_NAME`, `DB_AUTHENTICATION=ActiveDirectoryDefault`,
`COOKIE_SECURE=true`) and requires a strong `JWT_SECRET_KEY` in its App Service
environment variables (`appSettings`). Never commit `JWT_SECRET_KEY` to `.bicepparam`
or repository files.

Generate a secret locally (e.g. `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`)
and configure it in Azure App Service environment variables before deploying the API:

```sh
az webapp config appsettings set \
  --resource-group rg-projekt-skryptowe-1-dev \
  --name projekt-skryptowe-1-api-baarsik \
  --settings JWT_SECRET_KEY='<generated-secret>'
```

Normal GitHub Actions code deployments (`Azure/webapps-deploy`) preserve App Service
environment variables. When running Bicep deployments (`hosting.bicep` or `main.bicep`),
pass `--parameters jwtSecretKey='<generated-secret>'` (or enter it at the Azure CLI
prompt) so the `@secure()` template parameter preserves the secret in `appSettings`.

## Frontend deployment token

The user must manually copy the Static Web App's **Manage deployment token**
value from the Azure portal into the GitHub secret
`AZURE_STATIC_WEB_APPS_API_TOKEN`. Database authentication uses identities rather
than a password. Keep secrets and connection strings out of source and documentation.

## Infrastructure changes

Use Azure CLI with Bicep installed. From the repository root, sign in and confirm
the subscription referenced in [hosting.dev.bicepparam](hosting.dev.bicepparam).
Review what-if before applying: deploying a template can reapply existing app
settings. Initial provisioning also requires permission to create role assignments;
the CI identities do not have that permission.

For hosting changes without applying the SQL module:

```sh
az deployment group what-if \
  --resource-group rg-projekt-skryptowe-1-dev \
  --parameters infra/hosting.dev.bicepparam
az deployment group create \
  --resource-group rg-projekt-skryptowe-1-dev \
  --parameters infra/hosting.dev.bicepparam
```

For initial provisioning or changes that also include the database:

```sh
az deployment sub what-if \
  --location polandcentral \
  --parameters infra/dev.bicepparam
az deployment sub create \
  --location polandcentral \
  --parameters infra/dev.bicepparam
```

