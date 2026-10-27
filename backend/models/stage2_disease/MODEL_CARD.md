# Model Card: Stage 2 Crop-Specific Disease Heads Suite

- **Architecture**: torchvision ResNet-50 (fc replaced with Dropout 0.3 + Linear)
- **Trained Heads**:
  1. Tomato (10 classes): Test Accuracy 99.75%, Calibrated ECE 7.21%
  2. Potato (3 classes): Test Accuracy 99.69%, Calibrated ECE 4.03%
  3. Pepper (2 classes): Test Accuracy 99.73%, Calibrated ECE 3.11%
  4. Cotton (4 classes): Test Accuracy 98.49%, Calibrated ECE 4.42%
  5. Sugarcane (3 classes): Test Accuracy 96.72%, Calibrated ECE 7.36%
- **Calibration**: Post-hoc Temperature Scaling ($T = \exp(	ext{log\_temp}) > 0$) optimized via L-BFGS on validation holdout.
- **Safety**: Outputs are gated by margin ($p_1 - p_2 \ge 0.12$) and entropy thresholds.
