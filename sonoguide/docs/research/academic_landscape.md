# SonoGuide: academic landscape for ultrasound acquisition guidance

*Compiled 2026-11-27. Every reference below was checked against a primary or index source (arXiv, PubMed, publisher or proceedings page, institutional repository, or the project's own site). The URL used for checking is given with each reference. Where a detail could not be confirmed it is marked **[unverified]**. Abstract-level claims (accuracy figures and so on) are quoted as the authors report them and have not been reproduced.*

---

## 1. Why this matters for SonoGuide

SonoGuide is a research platform for AI acquisition guidance: it tells an operator how to move the probe, recognises anatomy and views, and scores image quality. The published literature splits into six strands, and each strand corresponds to a SonoGuide subsystem:

| Strand | SonoGuide subsystem | Key refs |
|---|---|---|
| Probe-movement guidance (supervised and imitation) | Guidance policy | [1]–[5], [12]–[14] |
| RL navigation and visual servoing | Guidance policy, simulator-in-the-loop training | [8]–[11], [21]–[23] |
| 2D-to-3D localisation and plane finding | State estimation ("where is the probe?") | [6], [7], [19], [20] |
| Standard-plane detection and quality assessment | View recognition and quality scoring | [15]–[18] |
| Foundation models | Backbone or feature extractor | [24]–[30] |
| Simulation | Training data and RL environments | [31]–[39] |
| Open-source infrastructure | Tracking I/O, visualisation, training | [40]–[49] |

---

## 2. Probe-movement guidance (human-in-the-loop)

**Oxford PULSE programme.** PULSE (Perception Ultrasound by Learning Sonographic Experience) was an ERC Advanced Grant (ERC-2015-AdG-694581) led by J. Alison Noble. It ran from 2016 to 2022 and was shared between Oxford Engineering Science and the Nuffield Department of Women's & Reproductive Health [5]. It recorded synchronised scan video, sonographer gaze and probe motion during routine obstetric scans [4]. That multimodal dataset fed a line of guidance work:

- **US-GuideNet** [1] learns from 464 clinical scans by 17 sonographers. It predicts either the move toward the standard plane ("goal prediction") or the next expert move ("action prediction").
- **Multimodal-GuideNet** [2] jointly predicts gaze and probe motion with multitask learning.
- **Pose-GuideNet** [3] gives fetal-head scanning guidance from pose estimation. *Only the arXiv title and the Oxford affiliation were verified; the full author list and venue are [unverified].*
- **Sonomate** [29] is a visually grounded video-language model for fetal ultrasound (Nature Biomedical Engineering, 2026). Oxford describes it as a research prototype.

*Takeaway for SonoGuide:* the best-documented route to guidance runs from tracked expert demonstrations to imitation learning. Synchronised probe pose and video is the data asset to prioritise.

**Cardiac guidance (Caption Health lineage).** Narang et al. [12] ran a prospective two-site study (n=240). Eight nurses with no prior echo experience used AI prescriptive guidance, and their scans were judged diagnostic for LV size, LV function and pericardial effusion in 98.8% of patients and for RV size in 92.5%. The underlying product is FDA-authorised (see regulatory.md). The authors present it as extending access, not replacing sonographers.

**Recent learning-based cardiac guidance.** EchoWorld [13] uses a motion-aware world model for echo probe guidance; the venue is reported as CVPR 2025 by search results and is [unverified] from the proceedings. UltraSeP [14] uses sequence-aware pre-training for probe-movement guidance on a 1.67M-sample expert dataset, as reported by the authors.

## 3. Reinforcement learning, robotic navigation and visual servoing

- **Milletari et al.** [8] used DQN to guide users to the parasternal long-axis view. The RL environment was built from spatially tracked video frames. This environment design is directly reusable by SonoGuide.
- **Jarosik & Lewandowski** [9] (IEEE IUS 2019 digest) trained a deep-RL agent in a phantom setting to optimise focal depth and scan plane. It is an early proof of concept.
- **Hase et al.** [10] (IROS 2020) navigated to the sacrum with DQN plus a learned stopping classifier. Data came from 34 volunteers, and the authors report an 82.91% success rate in unseen simulated environments.
- **Li K. et al.** [11] (ICRA 2021) controlled the 6-DoF pose of a virtual probe toward standard planes using a confidence-map-based image-quality reward. Success was 92% intra-patient but 46% inter-patient, which shows the generalisation gap.
- **Chatelain, Krupa & Navab** [23] (IEEE T-RO 2017) used confidence-driven visual servoing of a robot-held probe, driven by ultrasound confidence maps [18].
- **Reviews:** Jiang et al. [21] (robotic US imaging, Medical Image Analysis 2023) and Bi et al. [22] (ML in robotic US, Annual Review of Control, Robotics, and Autonomous Systems 2024) are the standard entry points.

*Takeaway:* RL agents trained in sweep-based or volume-based simulators work within a patient but generalise poorly across patients ([11]). Simulator realism and domain randomisation are the bottleneck.

## 4. Localising 2D frames in 3D, and sensorless tracking

- **Li Y. et al.** [7] (MICCAI 2018) built an iterative transformation network that moves a plane through a 3D fetal volume toward the standard plane. Code is public on GitHub (yuanwei1989/plane-detection).
- **Yeung et al.** [6] (Medical Image Analysis 2021) map 2D fetal-brain frames into a 3D atlas. Training samples slices from 3D volumes, so few human labels are needed.
- **Prevost et al.** [19] (Medical Image Analysis 2018) estimate inter-frame probe motion with a CNN, optionally fused with an IMU, giving freehand 3D ultrasound without an external tracker.
- **TUS-REC2024** [20] was the first public benchmark for trackerless freehand 3D reconstruction (MICCAI 2024). It uses forearm data from 100 volunteers, and the organisers state that a 2025 edition followed. *Note: the organisers state that TUS-REC2025 data is restricted to challenge use.*

*Takeaway:* SonoGuide can use an IMU plus image-based motion estimation as a low-cost pose prior, with TUS-REC as the benchmark.

## 5. Standard-plane detection and image-quality assessment

- **SonoNet** [15] (IEEE TMI 2017) does real-time detection of 13 fetal standard views with weakly supervised localisation. Pretrained weights are distributed by the authors (biomedia.doc.ic.ac.uk); the weights licence is [unverified].
- **Abdi et al.** [16] (IEEE TMI 2017) are among the earliest to score echo quality with a CNN (apical four-chamber).
- **Lin et al.** [17] (arXiv 1912.05260) assess quality of fetal standard planes with multi-task learning. *Title and arXiv ID verified; authors and venue [unverified].*
- **Karamalis et al.** [18] (Medical Image Analysis 2012) compute per-pixel ultrasound confidence maps by random walks. A MONAI transform implements the method. The authors' own code is marked research and non-commercial only.
- *Not verified:* the frequently cited "FUIQA" fetal quality-assessment paper (Wu et al., IEEE Trans. Cybernetics 2017) could not be confirmed in this pass, so it is excluded.

## 6. Ultrasound and echo foundation models

| Model | What it is | Verified source | Code/licence note |
|---|---|---|---|
| USFM [24] | Self-supervised (spatial-frequency masked modelling) on 3M-US: more than 2M images, 12 organs | Med Image Anal 2024;96:103202 | OpenMEDLab; licence [unverified] |
| UltraFedFM [25] | Federated pre-training across 16 institutions in 9 countries, about 1M images, 19 organs | arXiv 2411.16380; npj Digit Med 2025 (8:714 per search) | [unverified] |
| EchoCLIP [26] | Video-text contrastive model on about 1M echo video–report pairs | Nat Med 2024;30:1481–1488 | Cedars-Sinai academic licence (non-commercial), checked in repo |
| EchoPrime [27] | Multi-view, video-based vision–language echo model, about 12M video–report pairs | Nature 2026;650:970–977; arXiv 2410.09704 | Cedars-Sinai academic licence, checked in repo |
| PanEcho [28] | Multitask transthoracic echo (TTE) interpretation, 39 tasks, including POCUS validation | JAMA 2025;334:306–318 | Code released (CarDS-Yale/PanEcho); licence [unverified]; Yale says not cleared |
| Sonomate [29] | Fetal-ultrasound video–language assistant | Nat Biomed Eng 2026 | Research prototype |
| EchoNet-Dynamic [30] | Video model for beat-to-beat EF estimation | Nature 2020;580:252–256 | Repo contains both an MIT `LICENSE` and a custom `LICENSE.txt`; resolve before use |

*Takeaway:* echo foundation models are mature, but their licences are mostly academic-only. They suit research backbones for view recognition and quality scoring, not a product.

## 7. Ultrasound simulation

| Approach | Reference | Notes |
|---|---|---|
| Linear-acoustics field simulation | Field II [31], [32] | "Copyrighted freeware" and "citationware": free to use and redistribute unmodified. Use in commercial products needs written consent (field-ii.dk copyright page) |
| Full-wave k-space pseudo-spectral | k-Wave [33] | MATLAB toolbox LGPL-3.0 (ucl-bug/k-wave README); `k-wave-python` LGPL-3.0 |
| CT-based ray-tracing simulation | Wein et al. [34] | Real-time US simulated from CT, used for CT–US registration; MICCAI 2007 Young Scientist Award |
| Mesh-based GPU ray tracing | Bürger et al. [35] | Deformable meshes; reproduces shadowing, refraction and range distortion |
| Volumetric convolutional ray tracing | Salehi et al. [36] | Patient-specific, from segmented MRI; appearance optimisation |
| Monte Carlo path tracing from segmentations | Amadou et al. [37] | Synthetic data from more than 1,000 patients improved TTE view classification |
| Differentiable, task-optimised simulation | LOTUS [38] | Differentiable ray-casting from CT label maps; MIT licence (checked in repo) |
| Learned or implicit simulators | Ultra-NeRF [39] | View-dependent neural rendering of US from tracked sweeps |

*Takeaway:* for an RL or guidance environment, segmentation-driven ray tracing ([36]–[38]) is the practical sweet spot. Field II and k-Wave suit physics validation, not real-time interaction.

## 8. Open-source tools

| Tool | What it does | Licence (checked) | Relevance to SonoGuide |
|---|---|---|---|
| PLUS Toolkit [40] | Acquires and synchronises tracked US, calibrates the probe, reconstructs volumes, streams over OpenIGTLink | BSD-style with Plus-specific extensions (PlusLib `License.txt`) | Core tracked-data capture and calibration |
| 3D Slicer [41] | Medical image computing and visualisation platform | BSD-style with Slicer contribution terms (`License.txt`) | Visualisation, annotation, prototyping UI |
| SlicerIGT [42] | Slicer extension for navigation: transforms, tracking, live US | BSD-3-Clause (`LICENSE.txt`) | Live guidance overlays, recording |
| SlicerUltrasound | Slicer extension for ultrasound workflows | MIT (repo `LICENSE`) | Ultrasound annotation and processing; extension scope [unverified] |
| OpenIGTLink [43] | Network protocol for images, transforms and commands | BSD-style (Insight Software Consortium) | Real-time I/O between scanner, tracker and AI |
| pyigtl | Python OpenIGTLink client | MIT (PyPI) | Python bridge to PLUS and Slicer |
| MONAI [44] | PyTorch medical deep-learning framework | Apache-2.0 | Training pipeline, transforms (including US confidence map) |
| MONAI Label [45] | AI-assisted interactive labelling with Slicer and OHIF front ends | Apache-2.0 | Labelling frames, views and anatomy |
| MONAI Deploy App SDK | Packaging inference apps | Apache-2.0 | Reproducible deployable inference |
| nnU-Net [46] | Self-configuring segmentation | Apache-2.0 (nnunetv2) | Anatomy segmentation baselines |
| ITK / SimpleITK [47] | Registration, segmentation, image I/O | Apache-2.0 | Registration, resampling |
| k-wave-python | Python port of k-Wave | LGPL-3.0 | Physics simulation |
| PyMUST [48] | Python port of the MUST toolbox: simulation and beamforming | LGPL-3.0 (PyPI) | RF-level simulation and beamforming |
| vbeam [49] | Differentiable JAX beamformer | Apache-2.0 (PyPI) | Differentiable imaging pipeline |
| Field II | Matlab field simulation | Freeware/citationware; commercial use needs consent | Physics reference |

*Licence caution:* LGPL-3.0 components (k-Wave, PyMUST) are fine for research but need dynamic-linking and attribution care if redistributed. Model weights with academic-only licences (EchoCLIP, EchoPrime, SonoNet weights [unverified]) must not be shipped in anything commercial.

## 9. Gaps SonoGuide could address (research framing only)

1. Inter-patient generalisation of guidance policies ([11] shows a 92% to 46% drop).
2. Shared, licence-clean, tracked probe-motion datasets outside obstetrics and cardiac.
3. Benchmarks that measure novice outcomes under guidance, not only offline action accuracy ([12] is the clinical exemplar).
4. Simulators calibrated against real tracked sweeps (the [36]–[39] line) for policy pre-training.

---

## References

1. Droste R, Drukker L, Papageorghiou AT, Noble JA. Automatic probe movement guidance for freehand obstetric ultrasound. MICCAI 2020, LNCS 12263:583–592. doi:10.1007/978-3-030-59716-0_56. https://arxiv.org/abs/2007.04480
2. Men Q, Teng C, Drukker L, Papageorghiou AT, Noble JA. Multimodal-GuideNet: gaze-probe bidirectional guidance in obstetric ultrasound scanning. MICCAI 2022, LNCS 13437:94–103. doi:10.1007/978-3-031-16449-1_10. https://arxiv.org/abs/2207.12833
3. Pose-GuideNet: Automatic scanning guidance for fetal head ultrasound from pose estimation. arXiv:2408.09931 (Institute of Biomedical Engineering, Oxford). Authors and venue [unverified]. https://arxiv.org/abs/2408.09931
4. Drukker L, et al. Transforming obstetric ultrasound into data science using eye tracking, voice recording, transducer motion and ultrasound video. 2021. Journal details [unverified]. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8266837/
5. PULSE: Perception Ultrasound by Learning Sonographic Experience. ERC-2015-AdG-694581 (project). https://eng.ox.ac.uk/pulse/ ; https://cordis.europa.eu/project/id/694581
6. Yeung PH, Aliasi M, Papageorghiou AT, Haak M, Xie W, Namburete AIL. Learning to map 2D ultrasound images into 3D space with minimal human annotation. Med Image Anal 2021;70:101998. https://ora.ox.ac.uk/objects/uuid:fce88a5f-64a3-47d7-9c60-f492601abfee
7. Li Y, et al. Standard plane detection in 3D fetal ultrasound using an iterative transformation network. MICCAI 2018, LNCS 11070:392–400. doi:10.1007/978-3-030-00928-1_45. https://arxiv.org/abs/1806.07486
8. Milletari F, Birodkar V, Sofka M. Straight to the point: reinforcement learning for user guidance in ultrasound. SUSI/PIPPI 2019, LNCS 11798:3–10. doi:10.1007/978-3-030-32875-7_1. https://arxiv.org/abs/1903.00586
9. Jarosik P, Lewandowski M. Automatic ultrasound guidance based on deep reinforcement learning. IEEE IUS 2019 (Program Digest). https://ewh.ieee.org/conf/ius/2019/media/files/0932.pdf
10. Hase H, Azampour MF, et al. Ultrasound-guided robotic navigation with deep reinforcement learning. IEEE/RSJ IROS 2020:5534–5541. https://arxiv.org/abs/2003.13321
11. Li K, Wang J, Xu Y, Qin H, Liu D, Liu L, Meng MQ-H. Autonomous navigation of an ultrasound probe towards standard scan planes with deep reinforcement learning. IEEE ICRA 2021:8302–8308. https://arxiv.org/abs/2103.00718
12. Narang A, Bae R, Hong H, Thomas Y, et al. Utility of a deep-learning algorithm to guide novices to acquire echocardiograms for limited diagnostic use. JAMA Cardiol 2021;6(6):624–632. doi:10.1001/jamacardio.2021.0185. PMID 33599681. https://pmc.ncbi.nlm.nih.gov/articles/PMC8204203
13. EchoWorld: Learning motion-aware world models for echocardiography probe guidance. arXiv:2504.13065 (2025). Venue reported as CVPR 2025 [unverified]. https://arxiv.org/abs/2504.13065
14. UltraSeP: Sequence-aware pre-training for echocardiography probe movement guidance. arXiv:2408.15026. https://arxiv.org/abs/2408.15026
15. Baumgartner CF, Kamnitsas K, Matthew J, Fletcher TP, Smith S, Koch LM, Kainz B, Rueckert D. SonoNet: real-time detection and localisation of fetal standard scan planes in freehand ultrasound. IEEE TMI 2017;36(11):2204–2215. doi:10.1109/TMI.2017.2712367. PMID 28708546. https://arxiv.org/abs/1612.05601
16. Abdi AH, et al. (incl. Abolmaesumi P). Automatic quality assessment of echocardiograms using convolutional neural networks: feasibility on the apical four-chamber view. IEEE TMI 2017;36(6):1221–1230. https://researchr.org/publication/AbdiLTANJHFGSRA17
17. Automatic quality assessment for 2D fetal sonographic standard plane based on multi-task learning. arXiv:1912.05260. Authors and venue [unverified]. https://arxiv.org/abs/1912.05260
18. Karamalis A, Wein W, Klein T, Navab N. Ultrasound confidence maps using random walks. Med Image Anal 2012;16(6):1101–1112. doi:10.1016/j.media.2012.07.005. https://campar.in.tum.de/Main/AthanasiosKaramalisCode
19. Prevost R, Salehi M, Jagoda S, Kumar N, et al. 3D freehand ultrasound without external tracking using deep learning. Med Image Anal 2018;48:187–202. doi:10.1016/j.media.2018.06.003. PMID 29936399. https://pubmed.ncbi.nlm.nih.gov/29936399/
20. Li Q, et al. (incl. Barratt DC, Clarkson MJ, Vercauteren T, Hu Y). TUS-REC2024: A challenge to reconstruct 3D freehand ultrasound without external tracker. arXiv:2506.21765 (2025). https://arxiv.org/abs/2506.21765 ; challenge: https://github-pages.ucl.ac.uk/tus-rec-challenge/TUS-REC2024
21. Jiang Z, et al. Robotic ultrasound imaging: state-of-the-art and future perspectives. Med Image Anal 2023 (accepted per arXiv v2; volume/pages [unverified]). https://arxiv.org/abs/2307.05545
22. Bi Y, Jiang Z, Duelmer F, Huang D, Navab N. Machine learning in robotic ultrasound imaging: challenges and perspectives. Annu Rev Control Robot Auton Syst 2024;7:335–357. doi:10.1146/annurev-control-091523-100042. https://arxiv.org/abs/2401.02376
23. Chatelain P, Krupa A, Navab N. Confidence-driven control of an ultrasound probe. IEEE Trans Robotics 2017;33(6):1410–1424. doi:10.1109/TRO.2017.2723618. https://hal.archives-ouvertes.fr/hal-01551431
24. Jiao J, Zhou J, Li X, Xia M, et al., Guo Y. USFM: a universal ultrasound foundation model generalized to tasks and organs towards label efficient image analysis. Med Image Anal 2024;96:103202. doi:10.1016/j.media.2024.103202. https://arxiv.org/abs/2401.00153
25. UltraFedFM: From pretraining to privacy: federated ultrasound foundation model with self-supervised learning. arXiv:2411.16380; npj Digit Med 2025;8:714 (journal details per search, [unverified] from the publisher page). https://arxiv.org/abs/2411.16380
26. Christensen M, Vukadinovic M, Yuan N, Ouyang D. Vision–language foundation model for echocardiogram interpretation. Nat Med 2024;30:1481–1488. doi:10.1038/s41591-024-02959-y. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11108770/
27. Vukadinovic M, Chiu IM, Tang X, et al. Comprehensive echocardiogram evaluation with view primed vision language AI (EchoPrime). Nature 2026;650:970–977. doi:10.1038/s41586-025-09850-x. PMID 41219498. Preprint: https://arxiv.org/abs/2410.09704
28. Holste G, Oikonomou EK, Tokodi M, Kovács A, Wang Z, Khera R. Complete AI-enabled echocardiography interpretation with multitask deep learning (PanEcho). JAMA 2025;334(4):306–318. doi:10.1001/jama.2025.8731. PMID 40549400. https://github.com/CarDS-Yale/PanEcho
29. Guo X, et al. A visually grounded language model for fetal ultrasound understanding (Sonomate). Nat Biomed Eng 2026. doi:10.1038/s41551-025-01578-3. https://openaccess.sgul.ac.uk/id/eprint/118201
30. Ouyang D, He B, Ghorbani A, Yuan N, et al. Video-based AI for beat-to-beat assessment of cardiac function. Nature 2020;580:252–256. doi:10.1038/s41586-020-2145-8. PMID 32269341.
31. Jensen JA. Field: a program for simulating ultrasound systems. Med Biol Eng Comput 1996;34(suppl 1). Required citation per https://field-ii.dk/ (copyright page); page numbers [unverified].
32. Jensen JA, Svendsen NB. Calculation of pressure fields from arbitrarily shaped, apodized, and excited ultrasound transducers. IEEE Trans Ultrason Ferroelec Freq Contr 1992. Required citation per field-ii.dk; full title from general knowledge [unverified].
33. Treeby BE, Cox BT. k-Wave: MATLAB toolbox for the simulation and reconstruction of photoacoustic wave fields. J Biomed Opt 2010;15(2):021314. doi:10.1117/1.3360308. https://www.k-wave.org/
34. Wein W, Khamene A, Clevert D-A, Kutter O, Navab N. Simulation and fully automatic multimodal registration of medical ultrasound. MICCAI 2007, LNCS 4791:136–143. https://campar.in.tum.de/pub/wein2007ctusreg/wein2007ctusreg.pdf ; journal extension: Med Image Anal 2008;12:577–585. https://campar.in.tum.de/pub/wein2008ctusfusion/wein2008ctusfusion.pdf
35. Bürger B, Bettinghausen S, Rädle M, Hesser J. Real-time GPU-based ultrasound simulation using deformable mesh models. IEEE TMI 2013;32(3):609–618. doi:10.1109/TMI.2012.2234474. PMID 23268382.
36. Salehi M, Ahmadi S-A, Prevost R, Navab N, Wein W. Patient-specific 3D ultrasound simulation based on convolutional ray-tracing and appearance optimization. MICCAI 2015, LNCS 9350:510–518. doi:10.1007/978-3-319-24571-3_61. https://campar.in.tum.de/pub/salehi2015miccai/salehi2015miccai.pdf
37. Amadou AA, et al. Cardiac ultrasound simulation for autonomous ultrasound navigation. Front Cardiovasc Med 2024;11. doi:10.3389/fcvm.2024.1384421. https://arxiv.org/abs/2402.06463
38. Velikova Y, Azampour MF, Simson W, Gonzalez Duque V, Navab N. LOTUS: Learning to optimize task-based US representations. MICCAI 2023. https://arxiv.org/abs/2307.16021 ; code (MIT): https://github.com/danivelikova/lotus
39. Wysocki M, Azampour MF, Eilers C, Busam B, Salehi M, Navab N. Ultra-NeRF: neural radiance fields for ultrasound imaging. MIDL, PMLR 227:382–401 (2024). https://proceedings.mlr.press/v227/wysocki24a.html
40. Lasso A, Heffter T, Rankin A, Pinter C, Ungi T, Fichtinger G. PLUS: open-source toolkit for ultrasound-guided intervention systems. IEEE Trans Biomed Eng 2014;61(10):2527–2537. doi:10.1109/TBME.2014.2322864. PMID 24833412. https://plustoolkit.github.io/
41. Fedorov A, Beichel R, Kalpathy-Cramer J, Finet J, et al., Kikinis R. 3D Slicer as an image computing platform for the Quantitative Imaging Network. Magn Reson Imaging 2012;30(9):1323–1341. doi:10.1016/j.mri.2012.05.001. PMID 22770690.
42. Ungi T, Lasso A, Fichtinger G. Open-source platforms for navigated image-guided interventions. Med Image Anal 2016;33:181–186. https://labs.cs.queensu.ca/perklab/wp-content/uploads/sites/3/2024/02/Ungi2016c.pdf
43. Tokuda J, et al. OpenIGTLink: an open network protocol for image-guided therapy environment. Int J Med Robot 2009;5(4):423–434. doi:10.1002/rcs.274. https://pmc.ncbi.nlm.nih.gov/articles/PMC2811069
44. Cardoso MJ, et al. MONAI: An open-source framework for deep learning in healthcare. arXiv:2211.02701 (2022). https://arxiv.org/abs/2211.02701 ; https://github.com/Project-MONAI/MONAI
45. Diaz-Pinto A, Alle S, Nath V, et al., Cardoso MJ. MONAI Label: a framework for AI-assisted interactive labeling of 3D medical images. Med Image Anal 2024;95:103207. doi:10.1016/j.media.2024.103207. PMID 38776843.
46. Isensee F, Jaeger PF, Kohl SAA, Petersen J, Maier-Hein KH. nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation. Nat Methods 2021;18:203–211. doi:10.1038/s41592-020-01008-z. PMID 33288961.
47. McCormick M, Liu X, Jomier J, Marion C, Ibanez L. ITK: enabling reproducible research and open science. Front Neuroinform 2014;8:13. doi:10.3389/fninf.2014.00013. https://pmc.ncbi.nlm.nih.gov/articles/PMC3929840
48. Bernardino G, Garcia D. PyMUST (Python port of MUST). IEEE UFFC-JS 2024 (citation as listed on PyPI; paper details [unverified]). https://pypi.org/project/PyMUST/
49. Kvalevåg MD, et al. vbeam: a fast and differentiable beamformer. IEEE IUS 2023 (citation as listed on PyPI; details [unverified]). https://pypi.org/project/vbeam/
