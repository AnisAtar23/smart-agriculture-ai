Write-Host "================================================================" -ForegroundColor Green
Write-Host "🌿 Smart Agriculture - Step 5: PlantDoc In-The-Wild Field Model" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Green

python train_step5_plantdoc.py --batch_size 32 --freeze_epochs 2 --finetune_epochs 10
