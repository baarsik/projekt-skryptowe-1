param sqlServerName string
param migrationPrincipalId string

resource server 'Microsoft.Sql/servers@2023-08-01' existing = {
  name: sqlServerName
}

resource firewallRole 'Microsoft.Authorization/roleDefinitions@2022-04-01' = {
  name: guid(server.id, 'rachunki-migration-firewall')
  properties: {
    roleName: 'Rachunki migration firewall (${sqlServerName})'
    description: 'Manage temporary IP firewall rules for Rachunki database deployments.'
    type: 'CustomRole'
    assignableScopes: [
      resourceGroup().id
    ]
    permissions: [
      {
        actions: [
          'Microsoft.Sql/servers/firewallRules/write'
          'Microsoft.Sql/servers/firewallRules/delete'
        ]
      }
    ]
  }
}

resource firewallAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(server.id, migrationPrincipalId, firewallRole.id)
  scope: server
  properties: {
    roleDefinitionId: firewallRole.id
    principalId: migrationPrincipalId
    principalType: 'ServicePrincipal'
  }
}
