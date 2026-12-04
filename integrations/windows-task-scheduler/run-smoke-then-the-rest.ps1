<#
Runs the tests tagged smoke first, and the rest only when every smoke test passed. Exits with
the exit code of the last catcli it ran, which is what Task Scheduler shows as Last Run
Result: 0 when every test ran and passed, 10 when a test did not pass.
-i runs only the tests with the tag, -e all the others.
#>
param(
    [string]$CatCli = 'C:\Program Files\CAT CLI\catcli.exe',
    [string]$Examples = 'C:\cat-examples'
)

$project = Join-Path $Examples 'integrations\windows-task-scheduler\pipeline-tests.cat.yaml'

& $CatCli run -p $project -i smoke -l Error
if ($LASTEXITCODE -eq 0) {
    & $CatCli run -p $project -e smoke -l Error
}
exit $LASTEXITCODE
