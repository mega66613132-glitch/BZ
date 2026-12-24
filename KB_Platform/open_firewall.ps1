# Run elevated only when LAN access is needed. Restrict to Private profile and LocalSubnet.
$ErrorActionPreference = 'Stop'
New-NetFirewallRule -DisplayName 'RAGFlow TCP 8080 (Private LocalSubnet)' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8080 -Profile Private -RemoteAddress LocalSubnet
Write-Host 'Rule added. Remove with: Remove-NetFirewallRule -DisplayName "RAGFlow TCP 8080 (Private LocalSubnet)"'
