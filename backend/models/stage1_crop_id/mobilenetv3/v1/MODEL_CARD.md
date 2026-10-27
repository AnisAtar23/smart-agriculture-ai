# Model Card: Stage 1 Multi-Crop Identification Backbone

- **Model Identifier**: `stage1_crop_id/mobilenetv3/v1`
- **Architecture**: MobileNetV3-Large (Custom linear head, 1024 hidden, dropout 0.2)
- **Parameters**: 4.2M
- **Task**: 12-Class Crop Species Identification + Non-Plant OOD Detection
- **Supported Classes**: Tomato, Potato, Pepper, Rice, Banana, Corn, Grape, Mango, Orange, Apple, other_crop, non_plant_ood
- **Training Dataset**: Group-split aggregation of PlantVillage, FVD, Rice Leaf, and real non-plant photography
- **Test Accuracy**: 99.59%
- **Test Macro-F1**: 0.9955
- **Intended Use**: Frontline crop validation before disease classification.
