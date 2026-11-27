# Model cards

All models: **research use only**; not for clinical use; no regulatory clearance. Numbers are copied from `results/` files (cite those files, not this summary, as the source of truth). See `docs/results_summary.md` for the consolidated tables with confidence intervals.

---

## 1. `views_mobilenet_v3s` — fetal standard-plane view recognition (default)

| Item | Detail |
|---|---|
| Task | 6-way plane classification (Fetal abdomen, brain, femur, thorax, Maternal cervix, Other) + 3-way brain sub-plane (Trans-thalamic / Trans-cerebellum / Trans-ventricular) head |
| Architecture | MobileNetV3-small (torchvision), ImageNet initialisation, first conv collapsed to 1 channel, dropout 0.2, two linear heads; ≈1.5 M parameters |
| Input | grayscale, FOV-masked, cropped to FOV bbox, padded square, 128×128, [0,1] |
| Training data | FETAL_PLANES_DB official training patients minus 15% validation patients (CC BY 4.0). 6,131 training / 998 validation images |
| Training | AdamW, OneCycle LR 2e-3, 12 epochs, batch 64, class-weighted CE (inverse sqrt frequency) + label smoothing 0.05, sub-plane loss weight 0.5 (masked to brain images), ultrasound-aware augmentation |
| Calibration | temperature scaling on validation (plane T and sub-plane T stored in checkpoint) |
| Reliability | energy score and Mahalanobis distance (class means + shared covariance of training features); thresholds = 95th percentile of validation scores (`models/views_mobilenet_v3s.reliability.json`); confidence floor 0.6 |
| Evaluation | official patient-level test split (5,271 images, unseen patients); per device and operator; external African dataset (450 images, 5 countries); OOD sets; controlled degradations |
| Results | `results/views/views_mobilenet_v3s/metrics.json`, `reliability_ood_robustness.json` |
| Known weaknesses | TT/TC/TV discrimination (especially trans-ventricular); "Other" class recall; performance drop under geographic/device shift; may exploit residual device-specific layout cues |
| Not intended for | diagnosis, clinical plane selection, measurement, non-obstetric exams (cardiac input is expected to trigger abstention) |

## 2. Comparison models

| Run | Purpose |
|---|---|
| `baseline_handcrafted` | intensity histogram + LBP + GLCM + HOG → logistic regression: tests whether deep models are needed |
| `views_smallcnn` | compact CNN from scratch (96 px, width 24): tests value of ImageNet pre-training |
| `views_resnet18` | larger pretrained backbone (112 px): tests capacity — same plane accuracy as MobileNetV3 (0.938) but better TT/TC/TV sub-planes (0.839 vs 0.797) and external data (0.882 vs 0.868): the weakest component appears capacity-limited |
| `views_mobilenet_v3s_no_aloka` | same as default but no Aloka images in training/validation: device-shift experiment |

## 3. `seg_hc18_unet` — fetal skull segmentation and ellipse biometry

| Item | Detail |
|---|---|
| Task | binary segmentation of the fetal skull ellipse (HC18 convention: annotated ellipse filled) → ellipse fit → HC, BPD (outer–outer), OFD, axis end-points |
| Architecture | U-Net, 4 levels, base 16 channels, dropout 0.1 at bottleneck (enables MC-dropout) |
| Input | grayscale resized to 256×176 |
| Data | HC18 training set (CC BY 4.0), subject-level 70/15/15 split (subjects from file-name prefix) |
| Training | AdamW, OneCycle 2e-3, BCE + soft Dice, 30 epochs, augmentation (rotation, scale, flips, gain/gamma, speckle) |
| Evaluation | Dice, IoU, HD95 (mm), HC absolute error vs HC18 reference HC (mm), MC-dropout uncertainty vs error |
| Results | `results/seg/metrics.json`, per-case `results/seg/hc18_test_cases.csv` |
| Caveats | HC18 reference HC is itself an annotation-derived value; ellipse geometry differs from clinical caliper conventions (BPD outer–inner); physical units require KNOWN pixel spacing |

## 4. `simnet` ensemble — simulator perception (3 members)

| Item | Detail |
|---|---|
| Task | from a *synthetic* B-mode image: 5-DoF pose correction to the nearest TT target pose (step units) with heteroscedastic variance, P(adequate), broad view score, oracle action (11-way) |
| Data | 19,200 rendered images from 64 synthetic training subjects (seeds 0–63); half rendered with randomised imaging settings; validation = held-out training subjects |
| Training | member 0: 6 epochs; members 1–2: 4 epochs (the first run hit a compute time limit; training was made resumable) — a heterogeneous ensemble |
| Key property | lateral-slide and rock direction identifiable (sign accuracy 0.88 / 1.00 on held-out subjects); elevational slide, rotation, tilt at chance (≈0.50); adequacy AUROC 0.936 |
| Use | navigation policies (regression, sequential Kalman fusion, behaviour cloning, learned hill climbing) in simulation only |
| Results | `models/simnet/simnet_training.json`, `results/nav/*.json` |
| Hard limitation | trained on synthetic images; outputs are meaningless on real ultrasound. The UI only uses it in simulation mode. |
