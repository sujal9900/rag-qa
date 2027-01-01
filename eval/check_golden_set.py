[
  {
    "id": "ghs-01",
    "type": "concept",
    "question": "What part of a CNN does Gaussian-Hermite Sampling replace?",
    "answer": "The downsampling (pooling) layers; in the experiments every pooling layer of the ResNets is replaced with a GHS layer.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        3,
        17
      ]
    },
    "evidence": "replacing all pooling layers"
  },
  {
    "id": "ghs-02",
    "type": "concept",
    "question": "Why does downsampling break shift invariance in CNNs?",
    "answer": "Aliasing from improper sampling during downsampling, and non-equivalent sampling grids from strided convolutions and pooling.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        4,
        7
      ],
      "aps_truly_shift_invariant_cnn.pdf": [
        1,
        3
      ]
    },
    "evidence": "non-equivalent sampling patterns"
  },
  {
    "id": "ghs-03",
    "type": "number_from_table",
    "question": "What classification accuracy did GHS reach on CIFAR-100 with ResNet-18, and how did APS compare?",
    "answer": "GHS 77.92% versus APS 77.12%; both reached 100% consistency.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        18,
        19
      ]
    },
    "evidence": "77.92"
  },
  {
    "id": "ghs-04",
    "type": "number",
    "question": "In the cameraman shift test, what absolute difference did each downsampling method get?",
    "answer": "Max-pooling 2.77, LPF 0.70, APS 0.48, GHS 0.00.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        18
      ]
    },
    "evidence": "max-pooling (2.77)"
  },
  {
    "id": "ghs-05",
    "type": "number_from_table",
    "question": "How slow is GHS compared with max pooling?",
    "answer": "About 2.71 ms versus 0.27 ms over 100 batches (roughly 10x slower), and slightly slower than APS (2.56 ms).",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        19,
        20
      ]
    },
    "evidence": "2.71"
  },
  {
    "id": "ghs-06",
    "type": "concept",
    "question": "What is the main limitation of GHS according to its authors?",
    "answer": "Computational cost on large feature maps, caused by higher-order Gaussian-Hermite polynomials with expensive factorial terms.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        21
      ]
    },
    "evidence": "factorial"
  },
  {
    "id": "ghs-07",
    "type": "equation_hard",
    "question": "How is the Gaussian scale sigma chosen in the GHS experiments?",
    "answer": "sigma = 0.9 * N^(-0.52) when N >= 1, and 1.0 when N = 0.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        16
      ]
    },
    "evidence": "0.52"
  },
  {
    "id": "php-01",
    "type": "concept",
    "question": "What is Polar Harmonic Pooling and where does it sit in a point-cloud network?",
    "answer": "A symmetric global pooling layer based on polar harmonic transforms; it replaces max pooling between the permutation-equivariant backbone and the classification or regression head of PointNet / PointNet++.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        1,
        2
      ]
    },
    "evidence": "Polar Harmonic Pooling"
  },
  {
    "id": "php-02",
    "type": "concept",
    "question": "Why does PHP sort the feature map before applying the transform?",
    "answer": "Sorting each feature column across points imposes a consistent order, so the pooled result does not depend on point order (permutation invariance).",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        5
      ]
    },
    "evidence": "column-wise sorting"
  },
  {
    "id": "php-03",
    "type": "number",
    "question": "How many parameters does the classification head need with max pooling versus PHP?",
    "answer": "666,408 with max pooling versus 43,752 with PHP, a reduction of over 93%.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        9
      ]
    },
    "evidence": "43,752"
  },
  {
    "id": "php-04",
    "type": "number",
    "question": "What PCET order does PHP use, and how large is the resulting feature vector?",
    "answer": "Order 16, giving a flattened global feature vector of size 256.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        6
      ]
    },
    "evidence": "p = 16"
  },
  {
    "id": "php-05",
    "type": "number_from_table",
    "question": "What RMSE did PHP achieve on the SGCBP biomass dataset with PointNet++?",
    "answer": "85.8, down from 90.7 with max pooling (F-PSWE: 89.2).",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        8
      ]
    },
    "evidence": "85.8"
  },
  {
    "id": "aps-01",
    "type": "concept",
    "question": "How does adaptive polyphase sampling choose which pixels to keep when downsampling?",
    "answer": "Instead of always taking the same fixed grid, it computes all polyphase components and keeps the one with the highest lp norm (p = 2), so an image and its shift give the same output.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        2,
        4
      ]
    },
    "evidence": "highest lp norm"
  },
  {
    "id": "aps-02",
    "type": "concept",
    "question": "Why does blurring (anti-aliasing) alone not give perfect shift invariance?",
    "answer": "After blurring, the downsampled outputs of an image and its shift are similar but not identical, and non-linearities like ReLU threshold those small differences differently, so invariance is lost.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        2,
        3,
        4
      ]
    },
    "evidence": "thresholded differently by ReLU"
  },
  {
    "id": "aps-03",
    "type": "number_from_table",
    "question": "On ImageNet with ResNet-18, what consistency and accuracy did APS reach compared with the baseline?",
    "answer": "APS: 100% consistency and 67.05% accuracy; baseline: 80.39% consistency and 64.88% accuracy.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        7
      ]
    },
    "evidence": "80.39"
  },
  {
    "id": "aps-04",
    "type": "concept",
    "question": "Why do the APS experiments use circular padding?",
    "answer": "To separate the two causes of lost shift invariance, downsampling and boundary effects, without the cost of heavy zero padding.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        5
      ]
    },
    "evidence": "circular padded convolutions"
  },
  {
    "id": "aps-05",
    "type": "number",
    "question": "According to Azulay and Weiss as cited in the APS paper, how likely is a CNN's output to change after a one-pixel shift?",
    "answer": "About 30% probability.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        1
      ]
    },
    "evidence": "probability of 30%"
  },
  {
    "id": "bow-01",
    "type": "concept",
    "question": "What does BoW pooling produce as the global representation of a point cloud?",
    "answer": "A histogram over a dictionary of K clustering centers (primitives), showing how the primitives make up the overall shape.",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        1,
        3
      ]
    },
    "evidence": "histogram"
  },
  {
    "id": "bow-02",
    "type": "concept",
    "question": "What is the truncated linear unit (TLU) in BoW pooling for?",
    "answer": "It assigns each point only to its top-L nearest centers, suppressing unimportant local descriptors so a small number of key points dominate the global representation.",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        2,
        4
      ]
    },
    "evidence": "truncated linear unit"
  },
  {
    "id": "bow-03",
    "type": "number_from_table",
    "question": "What ModelNet40 overall accuracy does DGCNN reach with BoW pooling?",
    "answer": "93.4%, compared with 92.9% for the original DGCNN.",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        5
      ]
    },
    "evidence": "DGCNN (+BoW) 91.0 93.4"
  },
  {
    "id": "bow-04",
    "type": "number_from_table",
    "question": "Which dictionary size worked best for BoW pooling?",
    "answer": "1024 elements: 93.44% overall accuracy with 1.28M parameters, the same parameter count as the original network.",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        7
      ]
    },
    "evidence": "1.28M"
  },
  {
    "id": "bow-05",
    "type": "number_from_table",
    "question": "In the mixing dictionary update strategy, which value of T worked best?",
    "answer": "T = 50 (better than 30 or 70).",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        6
      ]
    },
    "evidence": "mixing(T = 50)"
  },
  {
    "id": "ii-01",
    "type": "concept",
    "question": "What is Invariant Integration and what does it replace in a network?",
    "answer": "An algorithm that builds a complete invariant feature space by averaging over all transformations of a group (the group average); it replaces the global spatial pooling layer after group-equivariant convolutions.",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        2,
        3,
        4
      ]
    },
    "evidence": "complete feature space"
  },
  {
    "id": "ii-02",
    "type": "concept",
    "question": "Why can't standard invariant integration be applied directly to scale transformations, and what is used instead?",
    "answer": "Discrete scales are not circular or invertible, so they form only a semi-group. Instead, two homogeneous functions of the same order are divided, e.g. translation-II divided by the mean of the feature map.",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        5
      ]
    },
    "evidence": "semi-group"
  },
  {
    "id": "ii-03",
    "type": "number_from_table",
    "question": "What test error does the triple-stream network reach on STL-10?",
    "answer": "5.90% (plus or minus 0.05).",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        8
      ]
    },
    "evidence": "5.90"
  },
  {
    "id": "ii-04",
    "type": "concept",
    "question": "Why does the invariant-integration paper use several streams instead of one network covering all transformations?",
    "answer": "Combining groups in one network makes the representation grow multiplicatively, O(N*M); one stream per transformation grows only as O(N+M).",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        2,
        6
      ]
    },
    "evidence": "multiplicatively"
  },
  {
    "id": "ii-05",
    "type": "number",
    "question": "How much GPU time did the main results of the invariant-integration paper take?",
    "answer": "About 10,350 GPU hours on NVIDIA GTX 1080 Ti cards.",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        18
      ]
    },
    "evidence": "10350"
  },
  {
    "id": "cross-01",
    "type": "multi_document",
    "question": "Which datasets are used to evaluate GHS and PHP?",
    "answer": "GHS: CIFAR-10, CIFAR-100 and MNIST-rot (plus the cameraman image). PHP: ModelNet40, ModelNet10 and SGCBP.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        16
      ],
      "php_polar_harmonic_pooling.pdf": [
        6,
        7
      ]
    },
    "evidence": "MNIST-rot"
  },
  {
    "id": "cross-02",
    "type": "multi_document",
    "question": "Which methods achieve 100% classification consistency under shifts, and how does each do it?",
    "answer": "APS, by adaptively picking the polyphase component with the highest norm, and GHS, by computing Gaussian-Hermite moments centred on the maximum response.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        1,
        6
      ],
      "ghs_shift_invariant_cnn.pdf": [
        2,
        18
      ]
    },
    "evidence": "100%"
  },
  {
    "id": "cross-03",
    "type": "multi_document",
    "question": "Which papers propose replacements for max pooling in point-cloud networks?",
    "answer": "Polar Harmonic Pooling (PHP) and BoW pooling.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        1
      ],
      "bow_pooling_point_clouds.pdf": [
        1
      ]
    },
    "evidence": "max pooling"
  },
  {
    "id": "cross-04",
    "type": "disambiguation",
    "question": "What classification consistency does a baseline ResNet-18 have on CIFAR-10 under shifts?",
    "answer": "90.88%. The same number appears in both the APS paper and the GHS paper, so a good answer cites one or both correctly.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        6
      ],
      "ghs_shift_invariant_cnn.pdf": [
        18
      ]
    },
    "evidence": "90.88"
  },
  {
    "id": "cross-05",
    "type": "multi_document",
    "question": "What is the difference between invariance and equivariance?",
    "answer": "Invariant: the output stays the same when the input is transformed. Equivariant: the output changes in a predictable way, e.g. a shifted input gives a shifted output.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        4
      ],
      "aps_truly_shift_invariant_cnn.pdf": [
        3
      ],
      "ii_guaranteed_invariances.pdf": [
        1,
        3
      ]
    },
    "evidence": "equivariant"
  },
  {
    "id": "trap-01",
    "type": "trap",
    "question": "What accuracy does GHS achieve on ImageNet?",
    "answer": "NOT IN DOCUMENTS. GHS is not evaluated on ImageNet (APS is, which makes this tempting).",
    "sources": {},
    "evidence": null
  },
  {
    "id": "trap-02",
    "type": "trap",
    "question": "What GPU was used to train PointNet with PHP?",
    "answer": "NOT IN DOCUMENTS. Other papers name GPUs (NVIDIA T4 in GHS, GTX 1080 Ti in the II paper), which are tempting wrong answers.",
    "sources": {},
    "evidence": null
  },
  {
    "id": "trap-03",
    "type": "trap",
    "question": "Which grant funded the Gaussian-Hermite Sampling paper?",
    "answer": "NOT IN DOCUMENTS. The PHP, APS and BoW papers have funding acknowledgements; the GHS paper does not.",
    "sources": {},
    "evidence": null
  },
  {
    "id": "trap-04",
    "type": "trap",
    "question": "What accuracy does BoW pooling reach on ScanObjectNN?",
    "answer": "NOT IN DOCUMENTS. BoW pooling is evaluated on ModelNet40, SHREC15, ShapeNet part and S3DIS only.",
    "sources": {},
    "evidence": null
  },
  {
    "id": "trap-05",
    "type": "trap",
    "question": "What learning rate did the APS paper use for ImageNet training?",
    "answer": "NOT IN DOCUMENTS. The APS paper puts training details in its supplementary material; the GHS paper's learning rate of 0.1 is a tempting wrong answer.",
    "sources": {},
    "evidence": null
  },
  {
    "id": "user-01",
    "type": "equation_hard",
    "question": "In Scale-Invariant Integration (Scale-II) with monomials, how do Rath and Condurache ensure the dividend and divisor share the same homogeneous order?",
    "answer": "They normalize the divisor's exponents with (sum of b1,i) / (sum of b2,i), so both monomials have the same order.",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        5
      ]
    },
    "evidence": "between dividend and divisor"
  },
  {
    "id": "user-02",
    "type": "multi_part",
    "question": "In the STL-10 ablation studies, what test error was recorded for (a) a triple-stream architecture using three standard convolutional streams, and (b) a standard Wide-ResNet trained with random 90 degree rotations and scale augmentations s in [0.25, 1]?",
    "answer": "(a) 10.29%. (b) 21.80%, versus 12.08% without those augmentations.",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        9
      ]
    },
    "evidence": "10.29%",
    "parts": [
      "10.29%",
      "21.80%"
    ]
  },
  {
    "id": "user-03",
    "type": "multi_part",
    "question": "In Polar Harmonic Pooling (PHP), what normalization denominator D maps the M x N Cartesian grid to [-1, 1], and what is the time complexity of the PHP layer?",
    "answer": "D = sqrt(M^2 + N^2). Complexity O(B * P^2 * D * N), where this second D is the feature dimension, not the denominator.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        4,
        9
      ]
    },
    "evidence": "ensures normalization",
    "parts": [
      "ensures normalization",
      "complexity of the proposed PHP layer"
    ]
  },
  {
    "id": "user-04",
    "type": "multi_part",
    "question": "When replacing standard max pooling with PHP in the classification/regression head, what are the exact parameter counts before and after replacement, and what PCET order p was used in the experiments?",
    "answer": "666,408 before, 43,752 after; PCET order p = 16.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        6,
        9
      ]
    },
    "evidence": "666,408",
    "parts": [
      "666,408",
      "p = 16"
    ]
  },
  {
    "id": "user-05",
    "type": "number_from_table",
    "question": "In BoW pooling's mixing dictionary update strategy on ModelNet40 with DGCNN, which EM update interval T achieved the best overall accuracy, and what was that exact accuracy?",
    "answer": "T = 50, with 93.44% overall accuracy.",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        6
      ]
    },
    "evidence": "mixing(T = 50) 91.01 93.44"
  },
  {
    "id": "user-06",
    "type": "equation_hard",
    "question": "In the BoW pooling appendix robustness test on incomplete 3D shapes, what range of missing-part volumes was dropped from the normalized unit-sphere point clouds, and what percentage range of missing points did that correspond to?",
    "answer": "Volumes from 0.2^3 to 0.4^3 (cubed, not 0.23 to 0.43), which is 1.0% to 11.2% of the points.",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        8
      ]
    },
    "evidence": "1.0% to 11.2%"
  },
  {
    "id": "user-07",
    "type": "multi_part",
    "question": "In Gaussian-Hermite Sampling (GHS), what formula defines the scale parameter sigma for N >= 1 and N = 0, and what absolute difference (AD) did GHS achieve on the 32 x 32 cameraman shift-invariance test compared to APS?",
    "answer": "sigma = 0.9 * N^(-0.52) for N >= 1 and 1.0 for N = 0. AD: GHS 0.00, APS 0.48.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        16,
        18
      ]
    },
    "evidence": "GHS (0.00)",
    "parts": [
      "0.52 if",
      "GHS (0.00)"
    ]
  },
  {
    "id": "user-08",
    "type": "multi_part",
    "question": "Over 100 batches (batch size 32, 3 x 32 x 32 images) on an NVIDIA T4 GPU, what was the measured runtime of GHS versus APS, and what mathematical operation in higher-order Gaussian-Hermite polynomials causes GHS's main computational overhead?",
    "answer": "GHS 2.71 ms, APS 2.56 ms. The overhead comes from evaluating factorial terms.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        20,
        21
      ]
    },
    "evidence": "2.71",
    "parts": [
      "2.71",
      "factorial terms"
    ]
  },
  {
    "id": "para-01",
    "type": "paraphrase",
    "question": "Why does moving a picture slightly change what the network predicts?",
    "answer": "Strided downsampling reads a fixed grid of pixels, so a small shift puts different pixels on that grid.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        1,
        2,
        3
      ],
      "ghs_shift_invariant_cnn.pdf": [
        4,
        7
      ]
    },
    "evidence": "downsampling"
  },
  {
    "id": "para-02",
    "type": "paraphrase",
    "question": "If I shuffle the dots of a 3D scan, how does the harmonic method still give the same output?",
    "answer": "It sorts each feature column first, so the original order of the points no longer matters.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        5
      ]
    },
    "evidence": "column-wise sorting"
  },
  {
    "id": "para-03",
    "type": "paraphrase",
    "question": "How much smaller does the last part of the network get with the harmonic method?",
    "answer": "From 666,408 to 43,752 learnable parameters, over 93% fewer.",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        9
      ]
    },
    "evidence": "43,752"
  },
  {
    "id": "para-04",
    "type": "paraphrase",
    "question": "Does a freshly initialised network already ignore small movements, or must it learn that?",
    "answer": "With APS or GHS it already does, before any training.",
    "sources": {
      "aps_truly_shift_invariant_cnn.pdf": [
        1,
        2,
        7,
        8
      ],
      "ghs_shift_invariant_cnn.pdf": [
        3
      ]
    },
    "evidence": "before training"
  },
  {
    "id": "para-05",
    "type": "paraphrase",
    "question": "What goes wrong if you keep only the biggest value of each feature?",
    "answer": "Max pooling throws away everything but the maximum, losing information that could help classification.",
    "sources": {
      "bow_pooling_point_clouds.pdf": [
        1
      ],
      "ii_guaranteed_invariances.pdf": [
        2,
        3
      ]
    },
    "evidence": "max pooling"
  },
  {
    "id": "para-06",
    "type": "paraphrase",
    "question": "How good is the harmonic method at guessing how much a field of crops weighs?",
    "answer": "On the SGCBP biomass data RMSE falls from 100.2 to 93.57 (PointNet) and from 90.7 to 85.8 (PointNet++).",
    "sources": {
      "php_polar_harmonic_pooling.pdf": [
        7,
        8
      ]
    },
    "evidence": "RMSE"
  },
  {
    "id": "para-07",
    "type": "paraphrase",
    "question": "How can a network recognise the same thing whether it is near the camera or far away?",
    "answer": "By building in scale invariance, e.g. Scale-Invariant Integration on top of a scale-equivariant CNN.",
    "sources": {
      "ii_guaranteed_invariances.pdf": [
        5
      ]
    },
    "evidence": "camera-to-object distances"
  },
  {
    "id": "para-08",
    "type": "paraphrase",
    "question": "Is the Gaussian approach too heavy to run in practice?",
    "answer": "It is about 10x slower than max pooling but only slightly slower than APS; cost grows for large feature maps.",
    "sources": {
      "ghs_shift_invariant_cnn.pdf": [
        19,
        20,
        21
      ]
    },
    "evidence": "overhead"
  }
]