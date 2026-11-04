$ErrorActionPreference = 'Stop'
$systemRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$backendPath = Join-Path $systemRoot 'backend'
$frontendPath = Join-Path $systemRoot 'frontend'
Write-Host 'Cai dependencies truoc: pip install -r backend/requirements.txt; cd frontend; npm ci'
$backendProcess = Start-Process -FilePath 'python' -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000') -WorkingDirectory $backendPath -WindowStyle Hidden -PassThru
$workerProcess = Start-Process -FilePath 'python' -ArgumentList @('-m', 'app.worker') -WorkingDirectory $backendPath -WindowStyle Hidden -PassThru
$frontendProcess = Start-Process -FilePath 'cmd.exe' -ArgumentList @('/c', 'npm run dev') -WorkingDirectory $frontendPath -WindowStyle Hidden -PassThru
@{backend=$backendProcess.Id;worker=$workerProcess.Id;frontend=$frontendProcess.Id} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $systemRoot '.local-processes.json')
Write-Host 'FE: http://localhost:5173 | API: http://localhost:8000/docs'
Write-Host 'Dung cac tien trinh bang PID trong .local-processes.json khi ket thuc.'
