Write-Host "==================================================================" -ForegroundColor Green
Write-Host "[Step 6] Smart Agriculture - Multi-Crop YOLO Disease Detector" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Green

python train_step6_yolo.py --model yolo11n.yaml --epochs 10 --batch 16 --imgsz 512
