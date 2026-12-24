Write-Host "==========================================================" -ForegroundColor Green
Write-Host "🌾 Smart Agriculture - Step 3: Rice Leaf Disease Model" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Green

python train_step3_rice.py --batch_size 64 --freeze_epochs 2 --finetune_epochs 8
