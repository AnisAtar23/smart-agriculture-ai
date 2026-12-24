Write-Host "=====================================================" -ForegroundColor Green
Write-Host "🌱 Smart Agriculture - Step 2: 38-Class Disease Model" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Green

python train_step2_augmented.py --batch_size 64 --freeze_epochs 2 --finetune_epochs 10
