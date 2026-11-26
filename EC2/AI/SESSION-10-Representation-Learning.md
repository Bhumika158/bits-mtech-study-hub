# Session 10 — Representation Learning, CNNs, Vision Transformers and AI Systems

BITS Pilani WILP | SS ZG662 | Dr. Minati Rath | 10 October 2026 | Recording 1:49:21

[Master index](README.md) · [Session 9: Learning Systems](SESSION-09-Learning-Systems.md) · [Session 11: Transfer Learning](SESSION-11-Transfer-Learning.md)

## Reading guide
Source: October 10 transcript, 30 pages, and the previously supplied Session 9 learning-mechanisms deck for the continuing discussion. No separate Session 10 PPT or code has been supplied. **[Taught]** denotes concepts explicitly discussed, **[Supplement]** denotes independent explanatory mathematics, code or examples. Screen-shared matrices and architecture graphics are not fully recoverable from speech; do not treat reconstructed numerical examples as the original. The lecture breaks around 20–22 minutes and 1:02–1:14; image discussion ends around 49 minutes. This chapter bridges the learning signals of Session 9 and model adaptation in Session 11.

## 1. Clustering and self-supervision [Taught, pp. 2–4]
### What problem is the professor addressing?
Suppose an organization has millions of unlabeled documents or images. We want to group similar observations and construct reusable numerical representations, not manually label everything for every new task.

K-means requires choosing K, assigning each vector to the nearest centroid and recalculating centroids until convergence. Changing K in standard batch K-means usually requires rerunning or initializing another fit. The professor suggests splitting an overly large cluster into smaller groups. This is local refinement, not necessarily the same solution as a globally rerun K-means. Online/incremental clustering exists; do not generalize the limitations of batch K-means to all methods.

**Question [Supplement]:** Points 1,2,3,9,10,11 are clustered into one group. Split into two with initial centers 2 and 10. What happens?
**Solution:** Distance to 2 versus 10 assigns 1,2,3 to first group and 9,10,11 to second. Updated means are 2 and 10. Assignments stabilize. One centroid at 6 has sum of squared errors 100; two centroids have SSE 4. Lower SSE alone does not prove business usefulness; increasing K always allows equal or lower optimal training SSE. Inspect stability and meaning.

Self-supervised learning derives its training targets from observations themselves: predict a masked word, a missing patch, or a future observation from past observations. No manual label per example is required. A model may later use new observations for continued training. The professor also mentions using existing labels to label future data: if model predictions are used as labels this is pseudo-labeling/self-training, not the defining mechanism of self-supervision. Continued training is also a separate concept.
**Question:** Why pretrain on an artificial task if the real goal is contract classification? **Answer:** Predicting missing text may encourage language representations that transfer to clauses and obligations. Verify transfer on held-out contract tasks; low pretraining loss alone cannot guarantee success.

## 2. Image representation [Taught, pp. 4–5]
An image is a grid of pixels. An 8-bit grayscale image has one intensity per pixel (0 black, 255 white). RGB has three channels, red, green and blue. A 28×28 grayscale image has 784 scalar values; RGB of same size has 2,352. Mathematical H×W×C ordering differs from PyTorch C×H×W, with batch N×C×H×W.
**Question:** Why not simply flatten every pixel and feed into a dense model? **Answer:** Flattening is possible, but a dense layer does not explicitly exploit neighboring pixels, may require many weights, and learns position-specific patterns. CNNs use local connectivity and shared weights to detect patterns anywhere. Shrinking an image can preserve recognizability but can lose fine detail (e.g. tiny cracks). Feature extraction is task-dependent, not lossless compression.

## 3. Convolutional neural networks (CNNs) [Taught, pp. 5–10]
A kernel/filter is a small matrix of weights slid across the image. At each location multiply corresponding pixels and weights, sum, optionally add bias. Deep learning libraries generally implement cross-correlation (no kernel reversal), conventionally called convolution. A feature map records the responses. In a learned CNN the weights are optimized by backpropagation; handcrafted Sobel kernels illustrate the principle.

### 3.1 Complete convolution dry run [Supplement]
**Question:** Given the following 4×4 image X and 3×3 vertical-edge kernel K, find output with stride 1, no padding and zero bias.
```
X = [1 2 4 6]     K = [-1 0 1]
    [2 3 5 7]         [-2 0 2]
    [3 4 6 8]         [-1 0 1]
    [4 5 7 9]
```
**Given:** H=W=4, kernel F=3, S=1, P=0.
**What is asked:** All output values, not just the first patch.
**Solution:** First patch rows 1–3, cols 1–3: (-1+0+4)+(-4+0+10)+(-3+0+6)=12.
Next patch rows 1–3 cols 2–4: (-2+6)+(-6+14)+(-4+8)=16.
Third patch rows 2–4 cols 1–3: (-2+5)+(-6+12)+(-4+7)=12.
Fourth patch rows 2–4 cols 2–4: (-3+7)+(-8+16)+(-5+9)=16.
```
Y = [12 16]
    [12 16]
```
The result highlights positive horizontal intensity changes (vertical edges). The transcript's original 3×3 multiplication demonstration reports a result of 5, then slides one pixel to another patch (p. 5). Its spoken coefficients/pixels are garbled, so the above is deliberately a new, fully specified example rather than an invented reconstruction.

### 3.2 Stride, padding and output shape [Supplement]
Stride S is how far the kernel moves. Padding P adds border cells (usually zero). For square kernel F, dilation 1:
Hout = floor((H + 2P − F)/S) + 1; Wout analogously.
**Question:** 28×28×1 input, 5×5 filters, S=1, P=0, 6 filters. Output? (28−5)+1=24; shape 24×24×6. If P=2, output 28×28×6. For S=2, P=0, output 12×12×6. Convolution does not always shrink spatial dimensions; padding and stride determine this.
**Question:** How many trainable weights including bias for 6 filters? 6×(5×5×1+1)=156. For RGB input it is 6×(5×5×3+1)=456. Shared weights are independent of number of image locations. Each filter spans all input channels and produces one output channel. Number of filters determines output depth.
**Verification:** A 5×5 filter on 28×28 image has 24 possible positions per axis without padding. Output count 576 per filter.

### 3.3 Filters and edge detection [Taught, p. 6; matrices supplementary]
Vertical edges: Sobel Gx = [[-1,0,1],[-2,0,2],[-1,0,1]]. Horizontal edges: Gy = [[-1,-2,-1],[0,0,0],[1,2,1]]. Sign reversal is also a valid convention. Gradient magnitude sqrt(Gx²+Gy²) combines directions. Smoothing with 3×3 all-ones/9 reduces local variations; sharpening e.g. [[0,-1,0],[-1,5,-1],[0,-1,0]] accentuates contrast. Edge detection transforms the information; it does not mean the original image is always recoverable. Multiple filters create multiple maps, not merely a single outline.
ReLU [Supplement] applies max(0,x) elementwise, introducing nonlinearity. Without nonlinearities stacked linear layers collapse into a linear mapping (ignoring operations such as max pooling).

## 4. Pooling, flattening and classification [Taught, pp. 6–11]
Pooling aggregates nearby features without learned weights in ordinary max/average pooling. Max keeps strongest response; average keeps local mean; minimum keeps smallest; global pooling aggregates entire spatial map per channel. Spatial reduction decreases subsequent compute and can provide tolerance to small shifts, but loses exact position.

### 4.1 Classroom pooling example (reconstructed)
**Question:** Apply 2×2 pooling with stride 2 to a 4×4 feature map. The transcript describes maxima 9,7,8,6, but the original visible matrix is missing. The following reconstructed matrix matches those maxima; it is not confirmed as the classroom input.
```
2 2 | 7 7
9 4 | 3 6
----+----
8 5 | 2 4
3 1 | 2 6
```
Top-left max(2,2,9,4)=9; top-right max(7,7,3,6)=7; bottom-left max(8,5,3,1)=8; bottom-right max(2,4,2,6)=6.
**Final answer:** [[9,7],[8,6]], shape 2×2, not 4×4 as the transcript says once.
Average pooling: [[4.25,5.75],[4.25,3.5]]. Minimum pooling: [[2,3],[1,2]]. Global max=9. Global mean=71/16=4.4375 (patch sums 17+23+17+14=71).
**Why pool AFTER convolution?** Student asks on p. 8 why not pool the original image directly. Convolution first extracts meaningful responses such as edges; pooling then retains strong responses in feature space. Pooling raw pixels can discard a small but important pattern before detection. This is a design choice, not a law; some models use strided convolution or other downsampling.

### 4.2 End-to-end architecture worked problem [Supplement]
**Given:** 28×28×1 input; conv 5×5, 6 filters, no padding; 2×2 max pool S=2; conv 5×5, 16 filters, no padding; 2×2 pool S=2; flatten; dense 120; dense 10. Find all shapes and trainable counts.
| Operation | Output H×W×C or vector | Weights + bias |
|---|---|---:|
| Input | 28×28×1 | 0 |
| Conv1 | 24×24×6 | 156 |
| ReLU | 24×24×6 | 0 |
| Pool1 | 12×12×6 | 0 |
| Conv2 | 8×8×16 | 2,416 |
| ReLU | 8×8×16 | 0 |
| Pool2 | 4×4×16 | 0 |
| Flatten | 256 | 0 |
| Dense | 120 | 30,840 |
| Classifier | 10 | 1,210 |
Total = 34,622. Conv2 =16×(25×6+1); dense =256×120+120; final=120×10+10. Flatten just reshapes, not a learned feature extractor. Dense layers combine features; deeper convolutional layers learn larger receptive fields and patterns. Output logits are real scores, softmax converts to probabilities; argmax chooses class. CrossEntropyLoss in PyTorch takes logits directly.
A classifier can train the entire CNN end-to-end, not only dense layers, unless the backbone is frozen (Session 11).

## 5. Feature stores and multimodal applications [Taught, pp. 11–14]
Image → encoder → feature tensor/vector → classification, retrieval, captioning or other downstream heads. The professor uses fruit classification and two dogs playing on a beach to demonstrate reuse. For retrieval, text query can match images; captioning produces a sequence of words; text-to-video/audio needs appropriate generative models. One representation is not automatically sufficient for every task. Classification discards details useful for localization or captioning. Different encoders may produce different features for the same source.
Feature store holds versioned reusable features for training/serving; vector index supports similarity search; data lake holds raw unstructured material. They may coexist, not synonyms. Record source ID, encoder/checkpoint version, preprocessing, dimension, timestamp, normalization, access control, and lineage. Changing model version may invalidate existing embeddings; re-embed or align, not silently mix. For batch images, storing 1 million 512-D float32 vectors requires 2,048,000,000 bytes (~2.048 GB decimal) before index and metadata. Feature caching can save inference computation for repeated tasks but introduces freshness and storage costs.

## 6. Vision Transformer (ViT) [Taught, pp. 12–14]
CNN uses sliding filters/local shared weights; ViT divides image into patches, flattens each, projects into token vectors and passes them to a transformer encoder. Professor's illustration uses nine patches. Exact patch size not recorded.
**Supplement worked question:** For 224×224 RGB and 16×16 nonoverlapping patches, how many tokens and input features? 14×14=196 patches; each 16×16×3=768 numbers. A learnable linear projection maps each to embedding dimension D (e.g. 512). With one classification token, sequence length 197; tensor [197,512]. Positional embeddings encode location; otherwise attention does not inherently know patch arrangement. Encoder self-attention combines information across patches; classifier consumes a class token or pooled features. Standard ViT classification uses encoder, not necessarily a decoder. A decoder may be used for generation, not required by the professor's high-level classification discussion.
Attention [Supplement]: Q=XWq, K=XWk, V=XWv; softmax(QKᵀ/sqrt(dk))V. Each query compares with keys to weight values. For N=196 patches the attention score matrix per head is 196×196 (plus special tokens if used). ViT can capture long-range relationships but attention cost increases with token count; CNN locality is a useful prior and can be more data-efficient. Neither architecture is universally superior.

## 7. Pretrained architectures and transfer learning [Taught, pp. 14–16]
**Problem:** Classify five household objects with scarce images and limited compute. Training a network from random weights may be expensive. Reuse pretrained architecture AND weights, replace or adapt prediction head, evaluate on new task. Initial representation can recognize general edges, textures, shapes. Transfer may fail when source features are irrelevant (negative transfer).
| Model mentioned | Supplementary architectural intuition |
|---|---|
| AlexNet | Early deep CNN with large initial kernels and dense classifier |
| VGG-16 | Stacks small convolutions; 13 conv + 3 dense weighted layers |
| ResNet | Residual/skip connections learn F(x)+x |
| Inception | Parallel operations at multiple receptive-field scales |
| MobileNet | Depthwise separable convolutions for efficiency |
| DenseNet | Feature concatenation across layers |
| EfficientNet | Coordinated scaling of depth, width and resolution |
VGG-16 classroom example: input 224×224×3, 64 filters yield 224×224×64 with appropriate padding, pooling reduces spatial dimensions, dense classifier ends in 1,000 ImageNet outputs. [Supplement standard shape trace] Conv blocks 64,128,256,512,512 channels; after each pool spatial dimensions 112,56,28,14,7 respectively; final 7×7×512 flatten=25,088; dense 4096→4096→1000. VGG-16 has 16 weighted layers, not counting pooling/ReLU as separate weighted layers. Model marketplaces distribute pretrained checkpoints; verify license, preprocessing and weights. Session 11 compares adaptation strategies in detail.

## 8. Text processing and language tasks [Taught, pp. 17–18]
NLP = Natural Language Processing (umbrella); NLU = Natural Language Understanding (intent, entities, meaning); NLG = Natural Language Generation (producing text). Pipeline may clean unwanted characters, tokenize into words/subwords/characters, normalize, build representations, then use task-specific learning. Traditional text pipelines may remove stopwords, but modern contextual transformers usually retain them: removing 'not' from 'not approved' reverses intent. Case, punctuation and domain-specific symbols can carry meaning.
**Example [Supplement]:** Contract sentence 'Supplier must deliver within 30 days.' NLU extracts party=Supplier, obligation=deliver, deadline=30 days. Retrieval finds relevant clause; risk classifier assigns risk based on policy; NLG summarizes with evidence. General representation → domain adaptation → task-specific learning. Feature stores must version encoders. Structured data preparation analogy from class: missing values, PCA and normalization. Do not automatically delete all missing observations; choose imputation/exclusion based on cause. Min-max scale x'=(x−min)/(max−min) fitted only on training; PCA finds orthogonal variance directions, not guaranteed business relevance.

## 9. Embeddings, projection layers and similarity [Taught, pp. 18–19]
An embedding is a learned numeric representation. The professor's example: image vector 2048 dimensions, text vector 768. Can't directly take dot product of unequal lengths. Project both to 512 (or another common dimension) using learned linear layers.
Column vector notation: z_img=W_img x_img+b_img, W_img 512×2048; z_txt=W_txt x_txt+b_txt, W_txt 512×768. Trainable counts including biases: image 1,049,088; text 393,728; total 1,442,816. Same dimension alone does not align semantics. Joint training with matched/mismatched image-text pairs (e.g. contrastive learning) is needed for a meaningful shared space.
**Worked question:** A=(1,2), B=(2,4), C=(2,−1). Compute cosine similarities.
cos(A,B)=(1×2+2×4)/(sqrt(5)×sqrt(20))=10/10=1. cos(A,C)=(2−2)/(sqrt(5)×sqrt(5))=0. Scale does not affect positive-direction cosine; zero vectors make cosine undefined. Negative cosine means opposing direction, not necessarily opposite human meaning. Similarity is proxy for the training objective, not universal truth.
**Worked retrieval:** Query (1,0), candidate A=(3,4), B=(4,3), C=(−1,0). Scores 0.6,0.8,−1. Rank B,A,C. Top result still needs task-level validation. Embedding geometry can reflect style, templates, language or author instead of desired contract/invoice categories.

## 10. Unsupervised stability and anomaly detection [Taught, pp. 19–21]
Assess cluster stability across seeds/time/hyperparameters, membership consistency, semantic coherence, business usefulness. Example: clusters by department rather than document type may be statistically valid but fail task. Validate with domain experts and downstream contract: who consumes output, what action follows and what is useful?
Monitor CPU, memory, latency, request rate, error rate, network traffic. Detector estimates normal pattern and flags deviation. Statistical anomaly ≠ incident. 90% CPU during batch can be normal; 90% at idle may be anomalous. Context includes time, deployment, service, workload and dependencies. A downstream SRE policy combines anomaly score with operational signals.
**Question:** A gateway's request rate doubles during a planned campaign but errors remain low. Should detector be retrained or incident declared? **Answer:** Investigate campaign context, latency/error/SLO and capacity. Anomaly may be correct but no failure; use context-aware baseline, monitor saturation and change policy only with evidence.

## 11. Reinforcement learning [Taught, pp. 21–23]
Sequential decisions: state s_t → action a_t → reward r_t and next state s_(t+1). Policy maps states to action probabilities. State features: robot location, orders, battery, nearby robots, congestion, obstacles, current task. Reward expresses objective; omitted state context can make policy unable to account for hazards. Distinguish state from action and outcome. A reward is scalar feedback, not a correct-action class label.
**Original reward schemes:** A: +10 per order, −1 per travel unit, −20 per collision. B: +10 per order, −0.1 per travel unit, −100 collision.
**Worked comparison [Supplement]:** Route X completes one order, travels 5 units, collides once. Route Y completes one order, travels 30 units, no collision. Scheme A: X=10−5−20=−15; Y=10−30=−20, so unsafe X scores better. Scheme B: X=10−0.5−100=−90.5; Y=10−3=7, safer Y scores better. Do not rely on reward alone for safety: disallow collisions through constraints and shielding where feasible.
Reward hacking: optimize average delivery time by favoring short orders, starving difficult orders. Remedy: reward redesign, fairness/time constraints, monitoring and evaluation. Credit assignment [Session 9 PPT supplement] links delayed outcomes to earlier actions; discounting G_t=r_t+gamma*r_(t+1)+... emphasizes future reward according to gamma. Example gamma=0.9, rewards −1,−1,+10: return −1−0.9+8.1=6.2.
Exploit known good action vs explore alternatives. Simulation exploration is cheaper than live experimentation; restrict action space, use approvals, offline learning. Offline dataset contains (s,a,r,s') from historical behavior. Rare/unseen actions lack reliable evidence; distribution shift and extrapolation error can produce unsupported policy decisions. Counterfactual: what would have happened under another action? Not directly observable for the same event. Safety constraints: learned policy → constraint checks → allowed action → environment. See Session 9 for explicit slide details. Formal Q-learning update not demonstrated here; do not attribute to professor.

## 12. Hybrid systems and human feedback [Taught, pp. 23–26]
Hybrid learning combines different learning mechanisms for different responsibilities. Multimodal systems process multiple modalities; not synonymous with hybrid learning. One multimodal model can accept image/text while a hybrid pipeline can use several models on one modality.
Autonomous driving example: self-supervised visual representation → supervised object/lane detection → trajectory prediction → sequential planning → explicit safety constraints (speed, traffic rules, restricted maneuvers, pedestrian safety). Each interface requires coordination; error in perception affects prediction/planning. The professor gives teaching robot lip movement and speech synchronization as another example: individually correct signals can be jointly wrong if mistimed. Measure synchronization, not just separate components.
Generative AI: two responses may both be factual, but differ in clarity, usefulness, structure, safety, intent fit. Human preference comparison: prompt → responses A/B → evaluator preference. Human feedback not ground truth; disagreement arises from expertise, risk tolerance, instructions, culture and context. Engineer evaluator selection, rubrics, calibration, sampling, agreement and QC. [Supplement] Preference data can train a reward model or direct preference objective; no specific RLHF algorithm taught here.

## 13. System-level inductive bias [Taught, pp. 26–28; constraints detailed in Session 9 deck]
Inductive bias is the assumptions that guide generalization beyond observed examples, not necessarily unfairness. Data composition, representation, architecture, objective, constraints and feedback policy all shape behavior.
| Source | Example | Risk |
|---|---|---|
| Data | Easier-to-collect group overrepresented | Underrepresented groups poorly modeled |
| Representation | Discard color or fine detail | Lose task-relevant features |
| Architecture | CNN local patterns | Miss nonlocal structure |
| Objective | Smooth trajectories | Suppress real abrupt changes |
| Constraints | Bound resource allocation | Restrict possible solutions |
| Feedback | Clicks depend on exposure | Reinforce prior rankings |
Spatial: neighboring pixels form edges, shapes, objects; local shared kernels exploit regularities. Temporal: noise pollution varies hourly/daily/weekly/seasonally; order and lag matter. Graph: social nodes/edges, customer→account→transaction, employee→team→project. Neighbor information can help prediction; graph construction and edge weights encode assumptions. [Supplement example] Node features A=2, B=4, C=8; A connected only to B. Mean of A and neighbor B=(2+4)/2=3; graph aggregation changes if C is connected too, mean=14/3. This is illustrative, not the instructor's GNN algorithm. Objective bias: prefer smooth model over variable outputs if physical continuity appropriate. Training on technical manuals vs legal contracts produces different learned representations even with identical architecture. Useful priors reduce hypothesis space and data needs but can harm mismatched tasks.

## 14. Failures, drift and closed-loop learning [Taught, pp. 29–30]
Model correctness vs system correctness: a high accuracy model may not satisfy business requirements. Accuracy alone does not establish correctness, especially for rare events. Ranking produces exposure, exposure produces clicks, clicks become data, model gives more exposure. Click does not guarantee purchase. Feedback loop Model → Environment → Behavior → Data → Model violates simple independent sampling assumptions.
| Drift (course terminology) | Example |
|---|---|
| Model | Model version/parameters changed |
| Data | Input distribution changed |
| Concept | Relationship P(y|x) changed |
| Policy | Decision threshold changed without model update |
Track data/model/policy versions, observed outcomes, label delays and operational KPIs. Diagnose root cause before retraining. 
**Question:** Recommendation CTR improves 10% but purchases decline. Is model successful? **Answer:** Ranking metric may improve while business metric declines; examine position bias, conversion, exposure and cost. Define appropriate objectives and evaluation unit; test changes with controlled evaluation.

## 15. Learning system design framework [Taught, pp. 29–30]
Before algorithm selection specify outcome, learning signal, feedback delay, decision influence, counterfactual availability, constraints, evaluation unit. Then learning objective → training/interaction data → workflow → experimentation → hyperparameter optimization → candidate generation → validation → model selection → deployment. Reproducibility: version dataset, preprocessing, config, seed, environment and artifacts. Monitoring closes loop. Session 11 applies this thinking to model adaptation experiments.

## 16. Runnable miniature examples [Supplement; independent Python reference, not instructor code]
Use NumPy locally or Colab; pip install numpy. This demonstrates numeric mechanics without downloading a large model.
```python
import numpy as np

def conv2d(x, k, stride=1, padding=0):
    x = np.pad(x, padding)
    h, w = x.shape
    kh, kw = k.shape
    out = np.zeros(((h-kh)//stride+1, (w-kw)//stride+1))
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            patch = x[i*stride:i*stride+kh, j*stride:j*stride+kw]
            out[i,j] = np.sum(patch*k)
    return out

x = np.array([[1,2,4,6],[2,3,5,7],[3,4,6,8],[4,5,7,9]])
k = np.array([[-1,0,1],[-2,0,2],[-1,0,1]])
assert np.array_equal(conv2d(x,k), [[12,16],[12,16]])

def max_pool(x, size=2, stride=2):
    h,w=x.shape
    return np.array([[x[i:i+size,j:j+size].max()
                      for j in range(0,w-size+1,stride)]
                     for i in range(0,h-size+1,stride)])
p=np.array([[2,2,7,7],[9,4,3,6],[8,5,2,4],[3,1,2,6]])
assert np.array_equal(max_pool(p), [[9,7],[8,6]])

def cosine(a,b):
    a,b=np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    den=np.linalg.norm(a)*np.linalg.norm(b)
    if den==0: raise ValueError("Zero vector")
    return np.dot(a,b)/den
assert np.isclose(cosine([1,2],[2,4]),1)
assert np.isclose(cosine([1,2],[2,-1]),0)
```
conv2d: pad borders, allocate output, visit each legal location, extract patch, multiply corresponding elements and sum. max_pool: visit 2×2 windows in steps of 2, take max. cosine: convert vectors, multiply magnitudes, guard zero, return normalized dot product. These snippets are illustrative; not a full CNN training program. No class notebook was provided for this session.

## 17. Exam practice — application rather than generic definitions
**Q1.** A factory has small scratches visible at high resolution. Should you downsample before convolution? **A:** Not indiscriminately; inspect scratch size relative to pixels, preserve resolution or use tiled/ROI inference, test defect recall and latency. Pooling after feature detection may retain stronger scratch response, but aggressive pooling still risks loss.
**Q2.** Image vector 2048 and text vector 768: how build retrieval? **A:** Separate encoders, projection heads to shared dimension, aligned training on image-text pairs, cosine index, evaluate Recall@K on held-out pairs and monitor versioning.
**Q3.** Why use pretrained MobileNet instead of VGG for edge device? **A:** Compare measured latency, memory, energy and target accuracy; MobileNet's efficient convolutions may help. Reuse weights and train head first; fine-tune if validation warrants.
**Q4.** Why does cluster count increase after retraining? **A:** Data distribution, representation changes, random seeds/hyperparameters or real new structure. Evaluate stability and business meaning, not just geometry.
**Q5.** A robot optimizes delivery time but starves difficult orders. **A:** Reward specification gaming. Include order deadlines and fairness, constrain unsafe behavior, evaluate tail latency and simulate before rollout.
**Q6.** Design hybrid driving system. **A:** Representation, supervised perception, trajectory prediction, constrained planning, monitor interface failures and safety independent of average reward.
**Q7.** Two evaluators disagree on chatbot answer. **A:** Capture graded preference and disagreement, align rubric, calibrate raters and assess inter-rater agreement. Avoid treating one rating as objective truth.
**Q8.** Identify bias in a text model trained on manuals but used on contracts. **A:** Data composition and objective affect representations; collect representative contract samples, adapt and validate on intended retrieval/classification.
**Q9.** An anomaly system alerts on a planned deployment. **A:** Model may correctly identify statistical shift; use contextual policy and SLOs to distinguish operational incident. Measure both model and business correctness.

## 18. Coverage audit and missing material
| Transcript pages | Content | Status |
|---|---|---|
| 1–3 | Quiz administration, clustering, self-supervision | Technical content covered; historical quiz logistics not current |
| 4–10 | Image representation, convolution, filters, pooling, classroom questions | Covered; original on-screen matrices missing |
| 10–14 | Flatten, feature store, multimodal tasks, ViT | Covered; diagrams/shape examples supplementary |
| 14–16 | Pretrained CNNs, VGG, AlexNet, transfer | Covered |
| 17–19 | NLP, embeddings, projection, cosine, stability | Covered |
| 20–23 | Monitoring, RL, reward design, offline learning | Covered; detailed credit assignment/counterfactual from prior PPT not clearly taught in depth |
| 23–26 | Hybrid, constraints, human feedback | Covered |
| 26–28 | Inductive bias | Covered; constraint details cross-linked to Session 9 |
| 29–30 | Failures, feedback, drift, design pipeline | Covered |
Request only if available: Session 10 screen-shared convolution/pooling matrices and CNN/ViT architecture diagrams or related Python PDFs/notebook. No actual Python walkthrough is identifiable from speech beyond mention of an available implementation. Session 9 deck supplies the continuing conceptual slides. Original numeric examples cannot be verified without screen material. Supplementary snippets reviewed by reasoning, not executed in this publication.
