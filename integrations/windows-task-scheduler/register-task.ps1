<#
Registers a scheduled task that runs the insurance sample project every night, or, with
-SmokeThenTheRest, the tests tagged smoke first and the rest only when they passed.

Run it once, in an elevated PowerShell (see the README for the execution policy). The task runs as the account in -Credential, whether
or not that account is logged on; that account needs the license key (catcli instance
--setLicenseKey, run as that account) and read access to the folder of this repository.

  .\register-task.ps1 -Credential (Get-Credential)
  .\register-task.ps1 -Credential (Get-Credential) -SmokeThenTheRest -At 03:00

Remove the task again with: Unregister-ScheduledTask -TaskName 'CAT tests' -Confirm:$false
#>
param(
    [Parameter(Mandatory)][pscredential]$Credential,
    [string]$Examples = 'C:\cat-examples',
    [string]$CatCli = 'C:\Program Files\CAT CLI\catcli.exe',
    [string]$At = '02:15',
    [string]$TaskName = 'CAT tests',
    [switch]$SmokeThenTheRest
)

if ($SmokeThenTheRest) {
    # one action can only start one program, so a small script runs the two steps; the
    # execution policy of Windows would otherwise refuse an unsigned script, so the task
    # sets Bypass for its own PowerShell process only
    $script = Join-Path $Examples 'integrations\windows-task-scheduler\run-smoke-then-the-rest.ps1'
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' `
        -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$script`" -CatCli `"$CatCli`" -Examples `"$Examples`"" `
        -WorkingDirectory $Examples
}
else {
    $project = Join-Path $Examples 'sample-projects\insurance\tests\insurance.cat.yaml'
    $action = New-ScheduledTaskAction -Execute $CatCli `
        -Argument "run -p `"$project`" -l Error" `
        -WorkingDirectory (Split-Path $project)
}

$trigger = New-ScheduledTaskTrigger -Daily -At $At
# stop a run that hangs; one hour is a ceiling for these tests, not an estimate
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 1)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -User $Credential.UserName -Password $Credential.GetNetworkCredential().Password
