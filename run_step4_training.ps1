Write-Host "=================================================================" -ForegroundColor Green
Write-Host "🍎🥦 Smart Agriculture - Step 4: Fruit & Veg Disease/Rotten Model" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Green

python train_step4_fvd.py --batch_size 64 --freeze_epochs 2 --finetune_epochs 8
