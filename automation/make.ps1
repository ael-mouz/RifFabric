param(
    [ValidateSet('help', 'up', 'ssh', 'halt', 'provision', 'auto-p1', 'package', 'check', 'status')]
    [string]$Target = 'help'
)

$ErrorActionPreference = 'Stop'

function Invoke-Checked {
    param([string]$Program, [string[]]$CommandArgs)
    & $Program @CommandArgs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    switch ($Target) {
        'help' {
            Write-Output 'Windows launcher: no GNU Make installation required.'
            Write-Output 'make up        Start the environment for manual practice'
            Write-Output 'make ssh       Open Ubuntu; sources: /home/vagrant/BGP/P1'
            Write-Output 'make halt      Shut down the VM'
            Write-Output 'make provision Reinstall tools and refresh basic files'
            Write-Output 'make auto-p1   Restore the saved completed P1 explicitly'
            Write-Output 'make package   Repackage optional automation (Python 3 required)'
            Write-Output 'make check     Validate Vagrant and check VM services'
            Write-Output 'make status    Show VM status'
        }
        'up' { Invoke-Checked -Program vagrant -CommandArgs @('up') }
        'ssh' { Invoke-Checked -Program vagrant -CommandArgs @('ssh') }
        'halt' { Invoke-Checked -Program vagrant -CommandArgs @('halt') }
        'provision' { Invoke-Checked -Program vagrant -CommandArgs @('provision') }
        'auto-p1' {
            Invoke-Checked -Program vagrant -CommandArgs @('up')
            Invoke-Checked -Program vagrant -CommandArgs @('provision', '--provision-with', 'p1-payload,p1-restore')
        }
        'package' {
            if (Get-Command py -ErrorAction SilentlyContinue) {
                Invoke-Checked -Program py -CommandArgs @('-3', 'automation/p1/package.py')
            } else {
                Invoke-Checked -Program python -CommandArgs @('automation/p1/package.py')
            }
        }
        'check' {
            Invoke-Checked -Program vagrant -CommandArgs @('validate')
            Invoke-Checked -Program vagrant -CommandArgs @('ssh', '-c', 'systemctl is-active gns3 docker')
        }
        'status' { Invoke-Checked -Program vagrant -CommandArgs @('status') }
    }
} finally {
    Pop-Location
}
