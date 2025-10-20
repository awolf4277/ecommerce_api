# start_postman.ps1
# Launches Postman with your collection and environment ready

$Collection = "X:\Ecommerce_api\Postman\Ecommerce_API.postman_collection.json"
$Environment = "X:\Ecommerce_api\Postman\Ecommerce_API_Environment.postman_environment.json"

if (!(Test-Path $Collection)) {
    Write-Host "❌ Collection not found: $Collection" -ForegroundColor Red
    exit
}
if (!(Test-Path $Environment)) {
    Write-Host "❌ Environment not found: $Environment" -ForegroundColor Red
    exit
}

Write-Host "✅ Launching Postman..." -ForegroundColor Cyan

Start-Process explorer.exe "X:\Ecommerce_api\Postman"

# Adjust this if Postman is installed elsewhere
$PostmanPath = "C:\Users\$env:USERNAME\AppData\Local\Postman\Postman.exe"
if (Test-Path $PostmanPath) {
    Start-Process $PostmanPath
} else {
    Write-Host "⚠️ Could not find Postman at $PostmanPath. Launch manually if needed." -ForegroundColor Yellow
}

Write-Host "📦 Import these files in Postman:" -ForegroundColor Green
Write-Host "   → $Collection"
Write-Host "   → $Environment"
