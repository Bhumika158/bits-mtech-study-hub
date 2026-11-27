# Session 11 — Transfer Learning, Fine-Tuning, PEFT and Domain Adaptation

BITS Pilani | SS ZG662 | Dr. Minati Rath | 17 October 2026

## Reading guide and source boundaries

**Visual study guide:** Mermaid illustrations are embedded next to their concepts. They are supplementary diagrams derived from the explanations and worked examples below, not original classroom screenshots or measured experiment results. Numeric tables and text remain available if the preview does not render Mermaid.

Sources: `Session11_TransferLearning.pptx` (23 slides) and `Introduction to Artificial Intelligence Systems (S1-26_SSZG662) (1).docx` (34 transcript pages, recording 1:39:54). **[Taught]** means discussed in the transcript; **[PPT]** means supported by slides; **[Supplement]** means independently added explanation, calculation or illustrative code, not the instructor's exact notebook. The original 31-cell notebook is now available; see the integrated practical walkthrough below. No saved execution outputs are present. The preceding [Session 10 reference](SESSION-10-Representation-Learning.md) is now available. This chapter can be read independently using the prerequisite refresher below.

## 0. Start here — what problem are we solving in this lecture?

In Session 10 we learned how a CNN transforms pixels into feature maps and finally a vector of learned features. Imagine spending weeks training such a network to recognize everyday objects. Now a factory asks us to detect scratches on metal parts. Must we discard everything we learned and start over?

No: the edges, textures and shapes learned by the earlier network may be useful for the factory too. But its existing output labels (dog, cat, vehicle and so on) do not describe the new task. We must distinguish the reusable feature extractor from the task-specific classifier, then determine how much of the original knowledge should change.

The lecture's notebook gives a controlled teaching experiment: take ImageNet-pretrained ResNet-18, replace its 1,000-class head with a ten-class CIFAR-10 head, compare four ways of adapting the model, then change image brightness to demonstrate domain shift. The sequence of questions is:

1. Can we reuse the pretrained features without modifying them?
2. If not, which layers should we permit to learn?
3. Can a small trainable update replace the need to update a huge weight matrix?
4. If the deployment environment changes, how should we adapt and evaluate the model?

Do not memorize the methods as unrelated acronyms. Each method solves a particular resource, data or generalization problem.

## 1. Why transfer learning? [Taught; slides 3–5; transcript pp. 1–11]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Large ImageNet source dataset"] --> B["Train ResNet-18"]
 B --> C["Learned backbone + 1,000-class head"]
 C --> D["Retain pretrained backbone"]
 D --> E["Replace head with 10-class classifier"]
 E --> F["Train / adapt on CIFAR-10"]
 F --> G["Evaluate target performance"]
```


**Question:** A manufacturing company wants to classify product images as defective or acceptable. It has limited labeled data and computing resources. Can it reuse a network originally trained on photographs of animals and vehicles?

**Answer:** Yes, provided the learned features are useful. The original class labels need not match the target labels. A network that recognizes fish has learned edges, curves, textures and shapes that may also describe manufactured parts. Replace the old classification head, and decide how much of the original feature extractor to adapt. Validate on actual factory images; transfer is not guaranteed.

**Concrete example [Supplement]:** Imagine an image encoder produces three illustrative feature values: edge strength, curved-shape evidence and texture evidence. A source classifier might combine them to distinguish cats and cars. A target classifier could combine the same features differently to distinguish scratched and smooth parts. If those features already capture scratches, only the mapping to the new classes needs learning. If the original encoder ignores tiny surface defects, updating the mapping alone cannot recover information that was discarded. Then adapting the encoder or using a more suitable source model may be necessary. Real feature dimensions are learned and not necessarily individually interpretable.

Training from scratch begins with newly initialized weights and requires learning both general visual patterns and the task-specific mapping. Transfer learning starts from learned weights. It can reduce data requirements, optimization time and adaptation costs. It does not eliminate the need for representative target data, labels where applicable, or evaluation.

| Term | Meaning | Lecture experiment |
|---|---|---|
| Source domain | Original data distribution | ImageNet photographs |
| Source task | Original prediction objective | ImageNet 1,000-class classification |
| Target domain | Intended application's data distribution | CIFAR-10 images |
| Target task | Desired prediction objective | CIFAR-10 ten-class classification |
| Backbone | Network that computes reusable features | ResNet-18 without original final classifier |
| Head | Task-specific output mapping | New ten-output linear layer |
| Pretrained weights | Numerical parameters learned previously | ImageNet-trained ResNet-18 weights |

Architecture is the arrangement of operations and layers; parameters are their learned numerical values. Reusing the architecture with random initialization is not the same as transferring pretrained knowledge. Full fine-tuning starts with pretrained weights, not random weights.

**Negative transfer [Supplement]:** If source features are irrelevant or misleading, starting from them may hurt target performance. Compare against suitable baselines rather than assuming that a larger source model is better.

## 2. CNN and ResNet-18 prerequisite refresher [Taught; transcript pp. 2–6, 9–14; Supplement for technical details]

**Prerequisite bridge:** A pretrained model is not a database of labeled images. Its learned knowledge is distributed across numerical weights. During a forward pass those weights transform a new image, regardless of whether they are frozen. Session 10 explains how convolution, pooling and flattening construct these representations. Here we focus on which weights change when we learn a new task.

An RGB image is a grid of three color channels. Convolution applies a small learned kernel to local regions, sharing the kernel across spatial positions. A filter can respond to horizontal edges, vertical edges, textures or other patterns. Batch normalization stabilizes activations using normalization and learned scale/offset; ReLU computes max(0,x); pooling reduces spatial resolution or aggregates spatial information. Stacking layers expands the kinds of patterns a model can represent.

**Worked question [Supplement]:** For a 2×2 patch [[1,2],[3,4]] and kernel [[1,0],[0,-1]], find the convolution-style cross-correlation output with no bias. Multiply corresponding entries and sum: 1×1 + 2×0 + 3×0 + 4×(-1) = -3. ReLU gives 0. In a pretrained CNN, the kernel values stay fixed during feature extraction, but the output changes with each input. This is not a single multiplication by all model parameters.

**Why residual connections are introduced:** Adding many layers should increase representational capacity, but training a deep stack can become difficult. A residual block allows a direct shortcut in addition to the learned transformation. Instead of forcing every block to reconstruct all useful incoming information, it can learn a correction.

[Supplement] For a scalar x=3, suppose the desired output is 3.5. The ordinary transformation must produce 3.5; the residual formulation can learn F(x)=0.5 and add x, yielding 3.5. If F(x)=0, the shortcut can preserve the input (ignoring subsequent activation). This is intuition, not a claim that actual residual blocks always learn small updates.

### 2.1 Residual connections

**Visual walkthrough [Supplement]**

```mermaid
flowchart LR
 X["Input x = 3"] --> F["Learned residual F(x) = 0.5"]
 X --> S["Shortcut x = 3"]
 F --> A["Add"]
 S --> A
 A --> Y["Output 3.5 before activation"]
```


A residual block learns a transformation F(x) and adds a shortcut x: y = F(x) + x, usually followed by activation. If shapes differ, a projection can align them. The shortcut helps information and gradients travel through deep networks. ResNet means Residual Network. The standard 18-layer naming counts the main 17 convolutional layers plus the final fully connected layer; it is not a count of every operation, normalization, activation or shortcut projection.

### 2.2 Architecture and dimensions [Supplement: standard TorchVision ResNet-18]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 I["RGB: 3 × 224 × 224"] --> C["Conv1 + BN + ReLU: 64 × 112 × 112"]
 C --> P["Max pool: 64 × 56 × 56"]
 P --> L1["layer1: 64 × 56 × 56"]
 L1 --> L2["layer2: 128 × 28 × 28"]
 L2 --> L3["layer3: 256 × 14 × 14"]
 L3 --> L4["layer4: 512 × 7 × 7"]
 L4 --> G["Global average pool: 512 × 1 × 1"]
 G --> F["Flatten: 512 features"]
 F --> O["Original head: 1,000 logits"]
 F --> N["Replacement head: 10 logits"]
```


For a 224×224 RGB input, the standard architecture has the following approximate shape progression (batch dimension omitted):

| Stage | Output C×H×W | Role |
|---|---|---|
| Input | 3×224×224 | RGB image |
| conv1, BN, ReLU | 64×112×112 | Initial 7×7 convolution, stride 2, padding 3 |
| maxpool | 64×56×56 | Spatial downsampling |
| layer1 | 64×56×56 | Two residual blocks |
| layer2 | 128×28×28 | Two residual blocks |
| layer3 | 256×14×14 | Two residual blocks |
| layer4 | 512×7×7 | Two residual blocks |
| Adaptive average pool | 512×1×1 | One value per channel |
| Flatten | 512 | Feature vector |
| Original fc | 1000 | ImageNet class logits |
| Replacement fc | 10 | CIFAR-10 class logits |

```text
Image -> early features -> intermediate patterns -> high-level features
      -> average pool -> 512-dimensional vector -> task-specific classifier
```

The professor used visual stage numbering that differs from Python module naming. `layer4` is the final residual stage, not the fourth individual convolution. It contains two residual blocks. Standard ResNet-18 does use padding; the transcript's verbal no-padding statement should not be taken as the standard implementation specification.

Early layers often capture general edges and textures; later layers often capture more task-specific combinations. This is a useful heuristic, not a universal rule. It motivates freezing early stages and adapting later stages when source and target differ.

**Worked architecture trace [Supplement]:** The final residual stage yields 512 channels, each containing a 7×7 grid. Global average pooling takes the mean of the 49 values within each channel, producing one value per channel. For example, a toy channel [[2,4],[6,8]] averages to 5. Repeating across 512 channels gives 512 scalar features. Flattening changes [512,1,1] into [512], not into the original pixel count. A batch of 64 therefore reaches the classifier as [64,512], and the ten-class head produces [64,10] logits.

## 3. ImageNet versus CIFAR-10 [Taught; slide 7; transcript pp. 3–8, 16–18]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["CIFAR-10: 60,000 images"] --> B["Official training pool: 50,000"]
 A --> C["Official test pool: 10,000"]
 B --> D["Train: 2,500"]
 B --> E["Validation: 500"]
 C --> F["Test: 1,000"]
 D --> G["Resize, random flip, tensor, normalize"]
 E --> H["Resize, tensor, normalize"]
 F --> H
 D -. "independent sampling may overlap" .-> E
```


| Property | ImageNet source | CIFAR-10 target |
|---|---|---|
| Classes | 1,000 for the pretrained classifier | 10 |
| Input | Standard pretrained transform commonly uses 224×224 RGB | Native 32×32 RGB |
| Dataset | Large-scale source corpus | 60,000 images, 6,000 per class |
| Standard split | Not the target experiment split | 50,000 training, 10,000 test |

CIFAR-10 classes: airplane, automobile, bird, cat, deer, dog, frog, horse, ship, truck. The lecture transcript repeatedly misrecognizes CIFAR as Cipher/Cypher. It also gives inconsistent ImageNet sample counts; do not memorize those figures from the transcript. The supplied notebook uses TorchVision CIFAR10 and the preprocessing documented below; installed package versions are not recorded.

The teaching experiment uses only 2,500 training, 500 validation and 1,000 test examples, not all 60,000. Training and validation must be separate; the test set must remain held out until comparison. Use the same splits and initial model state across methods. The original notebook confirms seed 42, batch size 64, resize to 224×224, ImageNet normalization and training-only random horizontal flip. Its independently sampled training and validation subsets may overlap; see sections 16–17.

**Why resize and normalize?** CIFAR-10 images are originally 32×32 RGB. The notebook resizes them to 224×224 so the experiment uses a familiar ImageNet input resolution. Upsampling does not create new genuine image detail. ToTensor converts pixel values to channel-first floats in [0,1]; Normalize transforms each channel as (x−mean)/std using the source training convention. This helps make inputs compatible with pretrained weights. Training also randomly flips images; validation and test do not, to make evaluation consistent.

**Why three datasets?** Training data supplies gradients, validation estimates generalization and supports choices, test estimates final performance after choices are fixed. A test image should not secretly be used for training. The notebook's independent train/validation sampling can overlap; section 17 explains the correction rather than silently changing the instructor's original code.

### Worked question: changing the classifier [Taught + Supplement calculation]

**Visual walkthrough [Supplement]**

```mermaid
flowchart LR
 A["512 features"] --> B["Original head: 512 × 1,000 + 1,000 = 513,000"]
 A --> C["New head: 512 × 10 + 10 = 5,130"]
 B --> D["Remove source classifier"]
 C --> E["Train target classifier"]
```


**Given:** a 512-dimensional feature vector and 10 target classes. **Find:** trainable parameters in the new linear head, including bias.

Each output requires 512 weights and one bias. Thus 10×512+10 = **5,130**. The original 1,000-class head has 512,000+1,000 = 513,000 parameters. Standard TorchVision ResNet-18 has 11,689,512 parameters with its original head; after replacement, 11,689,512−513,000+5,130 = **11,181,642**. Trainable proportion for head-only training = 5,130/11,181,642×100 ≈ **0.0459%**. The lecture reports about 0.04%; the transcript also inconsistently refers to 17 million parameters. The standard model calculation is a supplementary correction, not a verified notebook printout.

**Interpretation of the parameter calculation:** Each of ten classes needs one score. A linear layer computes that score as a weighted sum of 512 features plus one bias. The weights form a matrix with ten rows and 512 columns. Thus 10×512 counts weights and +10 counts biases. The remaining backbone still has over eleven million parameters even if it is frozen. The trainable percentage answers a training-cost question, not how much of the model executes during inference.

## 4. Three baseline strategies [Taught; slides 6–9; transcript pp. 11–13, 17–27]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Same pretrained starting state"] --> B["Feature extraction"]
 A --> C["Partial fine-tuning"]
 A --> D["Full fine-tuning"]
 B --> B1["Frozen backbone; train FC<br/>5,130 trainable"]
 C --> C1["Frozen earlier stages; train layer4 + FC<br/>8,398,858 trainable"]
 D --> D1["Train all parameters<br/>11,181,642 trainable"]
 B1 --> E["Compare on validation / held-out test"]
 C1 --> E
 D1 --> E
```


```text
                    early stages     final stage    new head
Fixed extraction    FROZEN           FROZEN         TRAIN
Partial fine-tune   FROZEN           TRAIN          TRAIN
Full fine-tune      TRAIN            TRAIN          TRAIN
```

**Context:** We want to compare three increasingly flexible ways of learning the same target classification problem. In every case, start with pretrained source weights and a new target head. Freezing a parameter means the optimizer does not update its value; it does not mean that its layer is skipped. An unfrozen layer still performs the same forward operation, but its weights can now change in response to target loss.

### 4.1 Fixed feature extraction (Experiment A)

Load source weights, replace original fc, freeze the backbone, train the new classifier with labeled target data. Frozen weights are still used in the forward pass. The head learns how to map the existing features to the ten target labels. The backbone's parameters do not learn new features. This is useful as an inexpensive baseline, especially when existing features transfer well.

**When does head-only fail? [Supplement]** Suppose a frozen encoder outputs essentially identical feature vectors for a scratched and an unscratched part. A deterministic classifier cannot distinguish two identical inputs, regardless of how long we train the head. We need richer features. First inspect preprocessing and image resolution; then consider adapting part of the backbone. This is the motivation for partial tuning, not simply a preference for more parameters.

### 4.2 Partial fine-tuning (Experiment B)

Start with the same pretrained initialization and new head. Unfreeze the final residual stage `layer4` and the classifier while leaving earlier stages frozen. Now target loss can change high-level feature representations. This gives more capacity than head-only training but costs more memory and compute. The professor discussed using other stage choices as experiments; the choice should be driven by validation rather than arbitrary parameter counts.

**Why unfreeze a stage rather than arbitrary individual weights?** A residual stage transforms an entire collection of feature channels. Unfreezing its coherent blocks allows related kernels and transformations to adapt together. Early layers often retain transferable edges and textures, while later layers may be more task-specific. This is a heuristic requiring validation, not a guarantee.

### 4.3 Full fine-tuning

All parameters are trainable, beginning from pretrained values. This enables extensive adaptation but increases compute, memory and overfitting risk; it can also damage useful learned representations. It is not mandatory simply because domains differ. Evaluate partial and full adaptation against the baseline.

**Question:** A student asks why we train only the final layer instead of choosing the last 100 arbitrary weights. **Answer:** Layers and blocks perform coherent feature transformations; a new head is necessary to map to the target label space. Unfreezing a complete later stage lets related feature parameters adapt together. The number of trainable parameters is a consequence of that architectural choice. Choose additional stages using validation performance and resource limits.

**Decision example [Supplement, hypothetical numbers]:** A factory evaluates head-only, partial and full tuning on the same validation set. Defect recall is 70%, 91% and 92%, respectively. Partial tuning meets a 90% recall requirement within the compute budget, whereas full tuning exceeds it. Prefer partial tuning in this scenario, provided false alarms and other constraints also pass. These numbers illustrate decision-making, not classroom results.

### 4.4 Python reconstruction [Supplement; not original notebook]

```python
import copy
import torch
from torch import nn
from torchvision import models

weights = models.ResNet18_Weights.DEFAULT
base = models.resnet18(weights=weights)
base.fc = nn.Linear(base.fc.in_features, 10)
initial_state = copy.deepcopy(base.state_dict())

def make_variant(mode):
    model = copy.deepcopy(base)
    model.load_state_dict(initial_state)
    for name, param in model.named_parameters():
        if mode == 'feature':
            param.requires_grad = name.startswith('fc.')
        elif mode == 'partial':
            param.requires_grad = (name.startswith('layer4.')
                                   or name.startswith('fc.'))
        elif mode == 'full':
            param.requires_grad = True
        else:
            raise ValueError(mode)
    return model

def counts(model):
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable, 100 * trainable / total
```

`named_parameters()` yields names and tensors; `requires_grad` controls gradient tracking for parameters; `startswith` matches a module-name prefix. The OR condition includes both the final residual stage and fc. Removing the fc condition would freeze the new head and is not equivalent. `numel()` counts scalar elements. A deep copy prevents one experiment's updates from contaminating another's starting state.

Expected standard counts (analytical, not observed notebook runs): feature 5,130; partial 8,398,858 (8,393,728 final-stage parameters plus 5,130); full 11,181,642. Total remains unchanged across these three variants. Verify by running `counts` on the actual architecture.

**Important PyTorch nuance [Supplement]:** `requires_grad=False` does not freeze BatchNorm running mean/variance buffers. Calling `model.train()` can still update them. For strict fixed features, put frozen backbone BatchNorm modules in evaluation mode after calling train; do not put the entire network in eval if train-mode behavior is needed for the head. Evaluation uses `model.eval()` and `torch.no_grad()`. These settings do not replace each other.

**Bridge to optimization:** The three strategies differ in which parameters may change, but all use the same basic training loop. To understand the notebook, we need to understand what a batch, loss, gradient and optimizer actually do.

## 5. What actually happens during training? [Supplement linked to transcript pp. 17–27]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Batch: 64 × 3 × 224 × 224"] --> B["Forward pass"]
 B --> C["Logits: 64 × 10"]
 D["Labels: 64 class indices"] --> E["Cross-entropy: scalar loss"]
 C --> E
 E --> F["Backward: gradients"]
 F --> G["AdamW updates trainable parameters"]
 G --> H["Clear gradients for next batch"]
 H --> A
```


**Worked miniature classification step [Supplement]:** Suppose one image belongs to class 0 and the model returns two logits [2,1]. Softmax would assign approximately [0.731,0.269]. Cross-entropy for the correct class is −ln(0.731)≈0.313. If the correct label were class 1 instead, the same prediction would incur loss −ln(0.269)≈1.313. Loss tells the optimizer how badly the prediction disagrees with the supplied target. Backpropagation computes derivatives of this loss with respect to trainable weights. The optimizer uses those derivatives to update weights. A PyTorch CrossEntropyLoss call performs the necessary log-softmax internally; do not feed it already-softmaxed probabilities.

**Notebook batch trace:** 64 images enter as [64,3,224,224]; integer targets are [64]; logits are [64,10]; loss is a scalar. argmax(dim=1) chooses one predicted class per image. With 2,500 training samples and batch size 64 there are 39 full batches and a final batch of 4, giving 40 optimizer steps per epoch and 80 in two epochs. Validation is forward-only and does not add optimizer steps.

Forward pass produces logits; cross-entropy compares logits with class labels; backpropagation computes gradients; optimizer updates trainable parameters. A frozen parameter participates in inference but is excluded from optimizer updates. For plain SGD, w_new = w_old − learning_rate × gradient.

**Worked question:** Given w=0.5, gradient=0.2 and learning rate 0.001, compute the new trainable weight. Solution: 0.5−0.001×0.2 = **0.4998**. If frozen, it stays 0.5. This is a simplified SGD example; the actual notebook uses AdamW with weight decay 1e-4.

An epoch is one pass over the training dataset. A batch is a subset processed in one training step. With 2,500 examples and batch size 32 (illustrative; actual notebook batch size is 64), a full epoch has ceil(2500/32)=79 batches if the last incomplete batch is kept. Two epochs have 158 steps.

```python
# Illustrative training loop; assumes prepared loader, model and device.
model = make_variant('feature').to(device)
optimizer = torch.optim.AdamW(
    (p for p in model.parameters() if p.requires_grad), lr=1e-3)
criterion = nn.CrossEntropyLoss()
for epoch in range(2):
    model.train()
    # Strict fixed-feature experiment: keep backbone BN buffers fixed.
    for module in model.modules():
        if isinstance(module, nn.BatchNorm2d):
            module.eval()
    for images, labels in train_loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()
        logits = model(images)
        loss = criterion(logits, labels)
        loss.backward()
        optimizer.step()
```

This snippet is explanatory and not a complete runnable notebook: dataset, device, transforms and evaluation loader are intentionally unspecified. CrossEntropyLoss expects raw logits and integer class indices in this single-label task; no softmax before loss. For partial fine-tuning, freeze BN buffers only in frozen stages if that is the chosen experiment policy. Use proper validation and checkpoint selection.

**Why clear gradients?** PyTorch accumulates gradients by default. optimizer.zero_grad() clears previous batch gradients; loss.backward() calculates current gradients; optimizer.step() applies an update. Omitting zero_grad without intentional gradient accumulation changes the training behavior. The actual notebook uses AdamW, which maintains adaptive optimizer state and applies weight decay; the preceding SGD arithmetic is a conceptual simplification.

## 6. Learning rate and overfitting [Taught; slide 10; transcript p. 27]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Illustrative weight 0.5; gradient 0.2"] --> B["LR .001 → 0.4998"]
 A --> C["LR .0001 → 0.49998"]
 A --> D["LR .00001 → 0.499998"]
 B --> E["Larger change"]
 D --> F["Smaller change"]
 E --> G["Select using validation, not magnitude alone"]
 C --> G
 F --> G
```


**Context:** The new classifier starts with random weights, while the backbone already contains useful learned parameters. Updating both with equally aggressive steps can damage the existing representation. The learning rate controls the magnitude of optimization steps, though AdamW's actual update also depends on adaptive moments and weight decay.

**Question [Supplement]:** For the same illustrative SGD gradient 0.2 and weight 0.5, compare rates 0.001, 0.0001 and 0.00001. Updates have magnitudes 0.0002, 0.00002, 0.000002. The new weights are 0.4998, 0.49998 and 0.499998. Smaller is not always better: too small a step may prevent useful adaptation within the available epochs.

Lecture settings: feature extraction 10^-3, partial fine-tuning 10^-4, full fine-tuning 10^-5; two epochs for teaching comparison. A randomly initialized head may need larger updates, while pretrained features can be damaged by large updates. Too small a rate can prevent adequate adaptation. Separate learning rates for head and backbone are a possible improvement.

Overfitting means learning training-specific patterns that do not generalize. For example, 98% training accuracy and 65% validation accuracy is a warning, not proof of the exact cause. Early stopping monitors validation and stops when improvement stalls; simply setting two epochs is not the same as validation-driven early stopping. Weight decay penalizes or shrinks large weights depending on optimizer formulation. Data augmentation introduces label-preserving variation; selective unfreezing limits the number of adapted weights. The notebook confirms RandomHorizontalFlip is applied to training only.

**How to recognize overfitting rather than merely define it:** Suppose training accuracy rises from 70% to 98% while validation falls from 78% to 65%. The model is learning training-specific patterns that do not transfer well to the validation examples. Check leakage, representative splits, regularization and learning rate. Early stopping chooses a checkpoint based on validation behavior; fixed two-epoch training is simply a budget limit. The notebook performs the latter.

## 7. Adaptation cost and reported results [Taught; slides 11–12, 21; transcript pp. 16–22, 27–31]

The professor reported a completed fixed-feature experiment, approximately 0.69 accuracy after two epochs, with 5,130 trainable parameters. She mentioned first-epoch loss around 1.89 and training accuracy around 0.38, later training accuracy around 0.68 and improved validation accuracy. Other spoken metrics are garbled, and the exact split for the 0.69 figure remains unverified because the notebook contains no saved outputs. A roughly 170-minute runtime was mentioned but its exact scope is unclear. Her expectation that longer training might reach 80–90% is not an observed result or guarantee.

| Variant | Trainable scope | Result status |
|---|---|---|
| Feature extraction | Head | Approx. 0.69 reported verbally |
| Partial fine-tuning | Final stage + head | No reliable completed result available |
| Full fine-tuning | Entire model | Run interrupted |
| LoRA | Low-rank matrices on classifier | No verified result |
| Shifted images / adaptation | Frozen backbone, adapted head | Not run successfully in class |

The professor mentioned example resource reductions (48 GB to 8 GB GPU memory, 60 to 15 minutes, 500 MB to around 1–2 MB checkpoint) while discussing PEFT; no measurement context or notebook evidence establishes them as results of this experiment. Treat as illustrative, not benchmark claims.

**Why trainable count matters but is not the entire cost:** A trainable FP32 weight occupies four bytes, and its gradient typically occupies another four bytes. AdamW normally keeps two moment tensors as well. For one million trainable FP32 weights, these four arrays alone would occupy roughly 16 MB decimal, ignoring other state, activations and runtime overhead. Freezing weights can remove gradient and optimizer-state requirements for those weights, but the base weights and forward computation remain. This is why we need PEFT and why we cannot infer actual GPU memory from parameter count alone.

Training cost includes forward/backward compute, gradients, optimizer state, activations, hardware and elapsed time. Inference cost includes base-model forward computation, latency and memory. Fewer trainable weights do not automatically reduce inference cost proportionally. Full model weights still have to be stored or loaded. On a CPU or limited Colab runtime, smaller samples or epochs can help experimentation but change the scope of evidence. The lecture recommends Colab or VS Code and mentions torch, torchvision, scikit-learn, matplotlib and pandas. GPU helps; TPU requires compatible runtime/code, not merely selecting a TPU in a menu.

## 8. PEFT — Parameter-Efficient Fine-Tuning [Taught; slides 11–12; transcript pp. 28–30]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Shared frozen base: 1 GB"] --> B["Task adapter 1: 10 MB"]
 A --> C["Task adapter 2: 10 MB"]
 A --> D["Three further adapters: 30 MB"]
 B --> E["Shared storage: 1,050 MB"]
 C --> E
 D --> E
 F["Alternative: five independent full copies"] --> G["5,000 MB"]
 E --> H["Illustrative saving: 79%"]
 G --> H
```


**Problem:** An organization has a large pretrained model and many tasks. Updating and storing a full model copy for every task is expensive.

PEFT trains a small subset of weights or adds compact trainable components, usually keeping the main pretrained weights frozen. It reduces trainable parameter storage and often gradient/optimizer requirements. It can support one shared base with multiple task-specific adapters. It is not identical to ordinary partial fine-tuning: partial tuning directly changes selected original weights; LoRA learns a structured update instead. PEFT is a family, not a synonym for LoRA. Added components can increase total stored parameter count even while reducing trainable count.

**Worked storage question [Supplement]:** A 1 GB base and five 10 MB task adapters require roughly 1,050 MB with a shared base (decimal units), versus 5,000 MB for five independent 1 GB model copies. Saving 3,950 MB = 79%, ignoring metadata and runtime replicas. An adapter alone is not a standalone model; it requires the correct base version.

**Transition to LoRA:** PEFT is a family of approaches; it answers the resource question of how to adapt without updating every original parameter. LoRA answers a more specific mathematical question: can the required change to a large weight matrix be expressed using two smaller matrices? The next section starts with ordinary matrix multiplication before deriving the savings.

## 9. LoRA — Low-Rank Adaptation [Taught; slides 13–15; transcript pp. 28–31]

### 9.0 What does an n × n weight matrix mean? [Supplement]

Consider a linear layer with n input features and n output features. Every output can depend on every input, so each output needs n weights. There are n outputs, therefore n×n=n² weights, excluding biases.

For example, if n=3, the weight matrix is:

```text
       input 1  input 2  input 3
out 1    w11      w12      w13
out 2    w21      w22      w23
out 3    w31      w32      w33
```

For input x=(x1,x2,x3), output 1 is w11*x1+w12*x2+w13*x3. Full fine-tuning can change all nine weights. For n=1000, that same structure has one million weights. More generally, n inputs and m outputs give an m×n matrix.

**The problem LoRA solves:** Rather than independently learning a change for every entry of W0, keep W0 fixed and learn an update constrained to have low rank. A first maps n input features to r intermediate coordinates; B maps those r coordinates to m output coordinates. These are trainable matrices, not chunks cut out of the original W0. Their product has the same m×n shape as W0, so addition is legal.

```text
x (n×1) ── W0 (m×n) ────────────────→ base output (m×1)
   └────── A (r×n) → B (m×r) ──────→ update (m×1)
                                      add both outputs
```

What does rank mean? Matrix rank is the number of linearly independent directions a matrix can represent. Because A compresses to r intermediate coordinates, BA can have rank no greater than r. This restricts the update, not the rank of W0 or the entire adapted W. A small rank can be sufficient if the target adaptation needs relatively few independent directions, but this is an empirical assumption.

The slide notation is preserved:

$$W = W_0 + \Delta W,\qquad \Delta W = BA$$

For W0 of shape m×n, A is r×n and B is m×r. W0 is frozen; only A and B learn. Rank r is a hyperparameter. The product BA has shape m×n but rank at most r. This constrains the adaptation to a lower-dimensional family of updates. It is not splitting the existing weight matrix into independent smaller blocks or deleting the original weights. Common implementations scale BA by alpha/r; the slide omits scaling to explain the principle.

**Derive the parameter formula before substituting numbers:** A has r rows and n columns, so rn entries. B has m rows and r columns, so mr entries. Together they have rn+mr=r(n+m). For a square n×n layer this becomes 2nr, NOT 2n². Full fine-tuning updates n² entries. The trainable fraction is 2r/n for the square case (ignoring bias). Savings require the factor parameter count to be smaller than the dense count; low rank on a tiny matrix need not save anything.

### 9.1 Original PPT numerical question (slide 14)

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Original W0: 1,000 × 1,000"] --> B["Full tuning: 1,000,000 weights"]
 A --> C["Freeze W0"]
 C --> D["A: 8 × 1,000 = 8,000"]
 C --> E["B: 1,000 × 8 = 8,000"]
 D --> F["BA: 1,000 × 1,000 update"]
 E --> F
 F --> G["Train 16,000 factors = 1.6%"]
 G --> H["Frozen W0 still used"]
```


**Given:** 1000×1000 weight matrix, LoRA rank r=8. **Find:** trainable weights under full tuning and LoRA, and percentage.

Full: 1000×1000=1,000,000. A: 8×1000=8,000. B: 1000×8=8,000. Total LoRA=**16,000**. Fraction=16,000/1,000,000=0.016=**1.6%**. Reduction=98.4%; full matrix has 62.5 times as many weights to train. Bias excluded as in PPT. The transcript says 1600 once; use 16,000 as shown and calculated in the slide.

### 9.2 Small matrix dry run [Supplement]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 X["x = 1,1"] --> W["W0 × x = 3,7"]
 X --> A["A × x = 3"]
 A --> B["B × 3 = 6,−3"]
 W --> C["Add base and update"]
 B --> C
 C --> Y["Output = 9,4"]
```


**Question:** Given W0=[[1,2],[3,4]], A=[[1,2]], B=[[2],[-1]], compute adapted weight and output for x=[1,1] (no bias, scaling=1).

BA=[[2,4],[-1,-2]]. W=[[3,6],[2,2]]. Original W0x=[3,7]; update BAx=[6,-3]; sum=[9,4]. Direct Wx gives [9,4], verifying equivalence. W0 is not overwritten during adapter training. This tiny example illustrates the mechanism, not parameter savings (rank one on 2×2 happens to use four factor weights).

**Step-by-step interpretation of the previous 2×2 example:** First multiply A by x: 1×1+2×1=3. This is one intermediate coordinate (rank 1). Multiply by B: [2×3,−1×3]=[6,−3]. Add that correction to the original output [3,7] to obtain [9,4]. The original weight matrix still contributes. If scaling alpha/r were 2 instead of 1, the update would be [12,−6] and the output [15,1]. This is the same mechanism used in the notebook, with larger dimensions.

### 9.3 Illustrative PyTorch wrapper [Supplement, simplified illustration; original code in section 16]

```python
class LoRALinear(nn.Module):
    def __init__(self, base_layer, rank=4, alpha=4):
        super().__init__()
        self.base = base_layer
        for p in self.base.parameters():
            p.requires_grad = False
        self.A = nn.Parameter(torch.empty(rank, base_layer.in_features))
        self.B = nn.Parameter(torch.zeros(base_layer.out_features, rank))
        nn.init.kaiming_uniform_(self.A, a=5**0.5)
        self.scale = alpha / rank

    def forward(self, x):
        return self.base(x) + self.scale * ((x @ self.A.T) @ self.B.T)
```

Base layer computes original output. A projects input features into r dimensions, B maps back into output dimension. B starts at zero so the initial update is zero. Gradients update the factors; optimizer should include only trainable parameters. Freeze the rest of the backbone before replacing the classifier with this wrapper. The notebook applies LoRA to the final classifier, unlike many LLM applications which target internal attention or other linear projections. The notebook uses rank 4, alpha 8, scale 2, and explicitly reinitializes its classifier before freezing it. A frozen randomly initialized target head is not equivalent to adapting a previously trained head; this is confirmed by original cell 17.

For 512→10 classifier, LoRA factors have r(512+10)=522r weights. With r=4 (actual notebook configuration), 2,088 factors versus 5,120 dense weights (or 5,130 including bias). With r=8, 4,176; savings on a small head can be modest. The original model and frozen head remain. Inference may compute both paths or merge the scaled update into W0 for a compatible linear layer. LoRA is not mandatory for full tuning and is not itself full fine-tuning of all original parameters. Rank and target modules should be selected empirically.

### 9.4 Notebook-specific LoRA walkthrough [Supplement based on original cell 17]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 X["Batch × 512 features"] --> BASE["Frozen base FC: 512 → 10<br/>5,130 frozen parameters"]
 X --> A["A: 4 × 512<br/>2,048 trainable"]
 A --> B["B: 10 × 4<br/>40 trainable"]
 B --> S["Scale: alpha/r = 8/4 = 2"]
 S --> ADD["Add Batch × 10 outputs"]
 BASE --> ADD
 ADD --> Y["Batch × 10 logits<br/>2,088 trainable adapter parameters"]
```


The classroom experiment applies LoRA to the final CIFAR-10 classifier, not to the entire network. Input x has shape [batch,512]. The frozen base layer yields [batch,10]. lora_A is [4,512], so x @ lora_A.T yields [batch,4]. lora_B is [10,4], so the second multiplication yields [batch,10]. The scaling factor is alpha/r=8/4=2. Both outputs now have the same shape and can be added.

The two factors contain 2,048+40=2,088 trainable parameters. Their product would be a 10×512 update with 5,120 entries, but we do not independently train those entries. The base head (5,130 including bias) and backbone remain. Total parameter count is 11,181,642+2,088=11,183,730.

**Why initialize B to zero?** At the start, BA=0 regardless of A, so the adapter adds no initial change. A is random so B can receive a nonzero gradient; initially A's gradient through the adapter is zero until B changes. This preserves the base output at initialization, but in this notebook the base target head is freshly randomized, so it does not preserve a trained CIFAR-10 classifier. The comparison caveat matters.

## 10. Domain shift [Taught; slides 16–17; transcript pp. 15–16, 31–32]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Same underlying test images and labels"] --> B["Clean images"]
 A --> C["Darkened images: factor 0.45"]
 B --> M["Same feature-extraction model"]
 C --> M
 M --> E["Compare clean and shifted metrics"]
 E --> F["Investigate sensitivity; no saved results"]
```


**Question:** A model trained on daytime images is deployed at night and performs poorly. Is its original clean-test accuracy sufficient evidence of readiness? No. Domain shift means deployment data differs from training data. Lighting, camera changes, rainfall, seasons, aging leaves, operating conditions, customer behavior and collection procedures are examples. Detect and investigate causes before deciding to adapt.

**Context and ask:** The clean-image test validates the model for the observed clean distribution. A new factory camera may preserve the same true classes while changing what the model sees. We should isolate the changed condition to understand whether it affects performance. Darkening the same examples while keeping labels is the notebook's controlled demonstration. It does not simulate every possible real camera shift.

[Supplement] Covariate shift changes P(X), label shift changes class proportions P(Y), concept shift changes P(Y|X). These distinctions can overlap in practice; measuring input drift alone does not establish a change in performance. Connect to Session 9 monitoring and feedback principles.

The lecture notebook darkens the same test images and keeps labels, comparing `clean_metrics` and `shifted_metrics`. This controls the underlying examples and isolates brightness more effectively than comparing unrelated datasets. The professor explicitly says this is a teaching demonstration, not a production-quality benchmark. No actual shifted accuracy was established in the supplied sources.

**Numerical dry run of darkening [Supplement based on cell 20]:** A red-channel raw pixel is 0.8. With source mean .485 and std .229, normalized value is (0.8−.485)/.229≈1.376. Recover raw value by multiplying by std and adding mean. Darken by factor .45: .8×.45=.36. Normalize again: (.36−.485)/.229≈−.546. Simply multiplying 1.376 by .45 would produce .619, not the correctly darkened normalized value. That is why the notebook explicitly reverses normalization before changing brightness.

## 11. Domain adaptation [Taught; slides 18–19; transcript pp. 31–32]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Target distribution differs"] --> B{"Target labels available?"}
 B -->|"Labeled target data"| C["Supervised adaptation"]
 B -->|"No target labels"| D["Unsupervised adaptation with labeled source"]
 B -->|"Few labels + unlabeled data"| E["Semi-supervised adaptation"]
 C --> F["Independent target evaluation"]
 D --> F
 E --> F
```


**How the problem differs from transfer learning generally:** Transfer learning reuses source knowledge for a target task, which may have different labels. Domain adaptation focuses on a mismatch in source and target data distributions, often while preserving the task (for example, classifying the same ten objects under different lighting). Label availability determines which adaptation strategies are feasible.

| Method | Target data | Mechanism |
|---|---|---|
| Supervised | Labeled target examples | Fine-tune using target labels |
| Unsupervised | Unlabeled target, labeled source | Align domains or use unlabeled target signals |
| Semi-supervised | Few labeled target plus unlabeled target | Combine supervised and unlabeled objectives |

Feature alignment reduces differences in source/target representations; domain-adversarial learning encourages features that predict the task but hide domain identity; pseudo-labeling uses model predictions as provisional labels, risking error reinforcement. These are conceptual explanations, not notebook implementations.

### 11.1 Notebook experiment design

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["1,000 darkened examples"] --> B["First 200: labeled adaptation"]
 A --> C["Remaining 800: evaluation"]
 B --> D["Train head, freeze backbone"]
 C --> E["Before adaptation metrics"]
 D --> F["Adapted model"]
 F --> G["After adaptation metrics on same 800"]
 C --> G
 C -. "also used as validation: limitation" .-> D
```


1. Evaluate the original feature-extraction model on clean and darkened versions of the held-out examples.
2. Select a small labeled darkened adaptation subset, disjoint from final evaluation at the original-image level.
3. Freeze backbone, update classifier on target examples.
4. Evaluate before and after adaptation on the same separate target evaluation subset.
5. Check whether clean-domain performance is retained, if required by the business.

The actual experiment is **supervised** domain adaptation, not unsupervised. No assumption that adaptation always improves accuracy is justified. If the original test set is reused as an adaptation pool, reserve an untouched final subset before fitting and do not use its metrics to tune choices. For repeated production evaluation, use chronological splits and keep related images or product batches together to avoid leakage.

**Notebook experiment trace:** The original 1,000 test examples are darkened. The first 200 become labeled adaptation data; the remaining 800 are used for before/after evaluation. Head-only adaptation uses four batches per epoch (64+64+64+8) and learning rate .0005. The experiment reuses the 800 as per-epoch validation, so this is not a fully independent final evaluation protocol. Section 17 explains a stronger split. No before/after numerical results are saved.

## 12. Evaluation metrics [Taught; slide 20; Supplement worked solution]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["100 products"] --> B["20 defective"]
 A --> C["80 acceptable"]
 B --> D["15 TP"]
 B --> E["5 FN"]
 C --> F["10 FP"]
 C --> G["70 TN"]
 D --> H["Recall: 75%"]
 E --> H
 D --> I["Precision: 60%"]
 F --> I
 D --> J["Accuracy: 85%"]
 G --> J
 H --> K["F1: 66.67%"]
 I --> K
```


**Context:** An adaptation method is not useful merely because it trains fewer parameters. We need to ask whether its predictions are good enough for the application. In a factory, incorrectly accepting a defective part and incorrectly rejecting a good part have different costs. The confusion matrix separates these cases.

**How to read it:** Treat defective as the positive class. TP is a detected defect; FN is a missed defect; FP is a good part flagged as defective; TN is a correctly accepted part. Accuracy answers how often we are right overall. Precision answers how trustworthy defect alerts are. Recall answers how many actual defects we catch. F1 balances precision and recall through their harmonic mean. For multiclass CIFAR-10, repeat the calculation treating each class as positive versus all other classes, then macro-average class metrics.

Accuracy=(TP+TN)/(TP+TN+FP+FN); Precision=TP/(TP+FP); Recall=TP/(TP+FN); F1=2×Precision×Recall/(Precision+Recall). A confusion matrix counts predicted versus actual classes. For multi-class tasks, compute class-level metrics one-vs-rest; macro F1 averages class F1 equally, weighted F1 weights by support, micro F1 aggregates counts first. In single-label multiclass classification micro F1 equals accuracy when all classes are included. The slides explicitly request macro F1 for comparisons; spoken micro/macro references are unclear.

**Worked question:** 100 product images, 20 actually defective; 15 correctly detected, 5 missed, 10 acceptable products incorrectly flagged, 70 correctly accepted. Find accuracy, precision, recall, F1.

| Actual / predicted | Defective | Acceptable |
|---|---:|---:|
| Defective | TP=15 | FN=5 |
| Acceptable | FP=10 | TN=70 |

Accuracy=85/100=85%; precision=15/25=60%; recall=15/20=75%; F1=30/(30+10+5)=66.67%. Verify counts sum to 100. For defect detection, missed defects may be expensive, so optimize recall subject to acceptable false alarms and latency, not accuracy alone.

**Fair comparison protocol:** same source initialization, train/validation/test split, preprocessing and hardware reporting; tune hyperparameters using validation only; select on validation; report held-out accuracy, macro F1, class recall, trainable count, training time, peak memory and inference latency. Repeat seeds where feasible. Two epochs per approach may not give each strategy its best performance; disclose this limitation. No fabricated comparison table of accuracies.

**Macro-F1 worked question [Supplement]:** Suppose three classes have F1 scores .9, .6 and .3, with supports 80,15,5. Macro F1=(.9+.6+.3)/3=.6. Weighted F1=(80×.9+15×.6+5×.3)/100=.825. Macro averaging exposes poor minority-class performance that a support-weighted measure can hide. These are hypothetical per-class metrics, not recorded CIFAR-10 results.

## 13. Enterprise case study [PPT slide 22; class manufacturing discussion pp. 7–11, 13, 23]

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Existing factory defect model"] --> B["Factory A: many labels"]
 A --> C["Factory B: few labels, many unlabeled images"]
 A --> D["Factory C: different camera"]
 B --> E["Compare fixed / partial / full tuning"]
 C --> F["Consider supervised or semi-supervised adaptation"]
 D --> G["Investigate camera and preprocessing"]
 E --> H["Evaluate recall, false negatives, latency and cost"]
 F --> H
 G --> H
```


**Question:** A manufacturing defect model works in its original factory but must be deployed to A (large labeled dataset), B (small labeled dataset, many unlabeled images), C (new camera). How do you select an adaptation strategy?

**Model answer:** Establish per-factory baseline, collect representative data and inspect camera, lighting, product type and labeling differences. A: compare head-only, partial and full tuning on held-out labeled data; select by defect recall, cost and latency. B: start with supervised adaptation on labeled examples, consider semi-supervised or unsupervised alignment/pseudo-labeling with validation. C: investigate camera calibration, preprocessing and image quality first; test augmentation or target adaptation using independent camera-specific evaluation. Consider PEFT when adaptation cost and storage constrain deployment. Keep per-factory and original-domain performance visible; monitor drift, false negatives and operational cost. Do not choose a method solely by its name or parameter count.

## 14. Additional classroom discussions and exam practice

The professor discussed selecting pretrained architectures according to modality: CNNs for image tasks, graph neural networks for node/edge relationships, vision transformers for images, text transformers for NLP, Whisper as an audio/speech example (pp. 14–15). [Correction] Standard ResNet-101 is an image CNN, not a graph neural network; the transcript mixes these topics. Choose models by task, domain, licensing and availability of usable weights; mentioning ChatGPT does not establish access to its weights for local tuning. The lecture's organizational NLP example motivates reuse of language knowledge rather than learning English from scratch.

### Q1. When should additional layers be unfrozen?

**Ask:** A frozen feature extractor underperforms on target data. What evidence justifies unfreezing more layers? **Answer:** Check data quality, label mapping, preprocessing, head training and validation errors first. If representations fail to separate target classes, compare unfreezing the last stage with a smaller learning rate. Expand only if validation recall/F1 improves enough to justify cost and risk. Keep independent test data untouched.

### Q2. What exactly does LoRA reduce and what does it not reduce?

**Answer:** It reduces trainable update dimensions from mn to r(m+n) for an adapted matrix, and can reduce optimizer state and per-task checkpoint size. It does not remove frozen base weights or guarantee proportional reductions in inference compute, latency, activation memory or total training time.

### Q3. How to evaluate without leakage over time?

**Answer:** Train on historical examples, tune on later validation data, test on a still later untouched period. Group duplicates and related products/transactions, fit preprocessing on training only, respect label availability times and monitor future drift. Do not randomly split correlated examples across sets or repeatedly select models on the final test set.

### Q4. Fine-tuning or RAG for an enterprise language model? [Mentioned but deferred; Supplement]

RAG (retrieval-augmented generation) retrieves relevant external documents at inference, useful for frequently changing facts and source grounding; fine-tuning changes model behavior or task competence through parameter updates. They can be combined. Neither guarantees correct or authorized answers. The professor explicitly did not focus on RAG in this class; do not treat this as a taught RAG implementation.

### Q5. Can 99% accuracy justify deployment?

No. Determine class imbalance, defect recall, false-negative cost, factory-specific shift and latency. A model can miss rare defects despite high aggregate accuracy. See Session 9's prediction versus business outcome distinction.

### Exam writing strategy

The professor explicitly discourages lengthy generic definitions (transcript p. 34). For a scenario question, identify target task and constraints, choose a method, explain what changes and stays frozen, specify evaluation and justify trade-offs. Write concise applied answers rather than copying the full chapter. A programming-oriented second assignment was proposed, not established as a final assignment requirement in the recording.

### Additional numerical and application-oriented revision [Supplement]

**Q6.** A linear layer has 768 input features and 1,024 outputs. LoRA rank is 8. Find dense and adapter weight counts, excluding biases. **Answer:** dense=1024×768=786,432. A=8×768=6,144; B=1024×8=8,192. Adapter=14,336, about 1.823% of dense count. The frozen base remains.

**Q7.** A company has 100 labeled target images and a strong related pretrained model. Should it immediately full fine-tune? **Answer:** establish a head-only baseline, inspect validation errors and data quality, then compare partial tuning/PEFT if representations are insufficient. Full tuning has greater capacity but higher overfitting and resource risk.

**Q8.** Clean accuracy is 90%, darkened accuracy is 65% on the same 1,000 examples (hypothetical). What is the difference? **Answer:** 25 percentage points or 250 fewer correct predictions. This suggests sensitivity to brightness under the controlled transformation, not proof of all deployment failures. Investigate preprocessing, augmentation and target adaptation on independent evaluation data.

**Q9.** Why does a model with only 2,088 trainable LoRA parameters still execute the ResNet backbone? **Answer:** freezing changes optimization, not the forward architecture. The adapter corrects the base classifier output using features that still need to be computed by the backbone.

## 15. Coverage audit and missing references

| Slides | Topic | Status |
|---|---|---|
| 1–3 | Course and session scope | Covered |
| 4–5 | Motivation, source/target | Taught |
| 6–9 | Feature extraction, experiment setup, freezing, partial/full | Taught, code walked through |
| 10–12 | Learning rates, overfitting, cost, PEFT | Taught |
| 13–15 | LoRA equations, parameter example, notebook | Taught conceptually; original notebook now available |
| 16–19 | Domain shift, darkening, adaptation | Explained; execution incomplete; unsupervised method conceptual |
| 20–21 | Metrics and strategy comparison | Explained; completed comparison unavailable |
| 22–23 | Factories case and takeaways | Case in PPT, related manufacturing example taught; closing takeaways referenced |

### Required next inputs

- **Received:** Session 11 original notebook, all 31 cells; saved outputs are still unavailable.
- **Received:** [Session 10 transcript and master reference](SESSION-10-Representation-Learning.md). Original CNN/ViT screen examples or notebook remain optional.
- **Recommended:** Professor's mid-semester model answers (announced near class end) and course handout, for applied exam style and coverage.
- Optional: any LoRA numerical video/reference linked in the notebook or LMS. The transcript refers to videos but provides no identifiable URLs.

### Quick revision

Transfer learning reuses learned source features. Feature extraction trains a new head only; partial tuning changes selected pretrained layers; full tuning changes all pretrained weights. LoRA freezes W0 and trains low-rank BA. Domain shift is a change in deployment distribution; adaptation must be justified by target evidence. Use separate validation/test sets, realistic metrics and business constraints. Frozen weights remain necessary at inference.

**Status:** Theory and notebook source integrated. Static review only; no training results generated.

## 16. Original notebook — complete practical walkthrough [Notebook source]

The following code cells are transcribed directly from the supplied teaching notebook, not reconstructed from speech. Cell numbers below use zero-based indexing. No execution outputs were saved. The notebook has 31 cells, including 13 code cells. Use the accompanying original notebook for execution. The explanations and engineering corrections below are supplementary.

### Reading sequence and setup

**Question:** How do we compare adaptation strategies fairly on a modest computer? Use the same pretrained initialization, fixed target task, matched evaluation examples, and record trainable counts and metrics. The notebook uses CUDA if detected, otherwise CPU; selecting a TPU in Colab alone will not activate TPU execution in this code. The imports include PyTorch, TorchVision, NumPy, pandas, matplotlib and scikit-learn. A seed of 42 helps repeatability but does not guarantee identical GPU results. Internet access is needed initially for pretrained weights and CIFAR-10 downloads. In Colab upload the notebook, select a GPU runtime where available and execute imports through the model initialization before attempting individual experiments.

### Original code and explanation by cell

#### Cell 2 — original code

```python
# If needed, uncomment and run:
# %pip install torch torchvision scikit-learn matplotlib pandas

import copy
import random
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Subset, Dataset
from torchvision import datasets, transforms, models
from torchvision.models import ResNet18_Weights

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, ConfusionMatrixDisplay, classification_report
)

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Device:", DEVICE)
```

The device variable determines where tensors and model weights reside. The seed sets Python, NumPy and Torch random generators. The commented pip command installs dependencies only if needed. CUDA detection is not TPU or Apple MPS detection.

#### Cell 4 — original code

```python
BATCH_SIZE = 64
N_TRAIN = 2500
N_VAL = 500
N_TEST = 1000

# ImageNet normalization is required for the pretrained ResNet weights.
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])
eval_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])

train_aug = datasets.CIFAR10(root="./data", train=True, download=True, transform=train_transform)
train_eval = datasets.CIFAR10(root="./data", train=True, download=True, transform=eval_transform)
test_set = datasets.CIFAR10(root="./data", train=False, download=True, transform=eval_transform)

# Deterministic subsets
g = torch.Generator().manual_seed(SEED)
train_indices = torch.randperm(len(train_aug), generator=g)[:N_TRAIN].tolist()
val_indices = torch.randperm(len(train_eval), generator=torch.Generator().manual_seed(SEED+1))[:N_VAL].tolist()
test_indices = torch.randperm(len(test_set), generator=torch.Generator().manual_seed(SEED+2))[:N_TEST].tolist()

train_ds = Subset(train_aug, train_indices)
val_ds = Subset(train_eval, val_indices)
test_ds = Subset(test_set, test_indices)

train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True, num_workers=0)
val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=0)
test_loader = DataLoader(test_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

classes = train_aug.classes
print(classes)
print(f"Train={len(train_ds)}, validation={len(val_ds)}, test={len(test_ds)}")
```

Training images are resized from 32×32 to 224×224, randomly flipped, converted to channel-first tensors in [0,1], then normalized by ImageNet channel means and standard deviations. Validation and test omit random flipping. A batch has shape [B,3,224,224], labels [B]. There are 2,500 training, 500 validation, 1,000 test samples. Batch size 64 gives 40 training steps per epoch (39 full batches plus 4 images), 80 steps for two epochs. **Important flaw:** train_aug and train_eval refer to the same original 50,000 images, but independent permutations may overlap. Expected overlap is 2,500×500/50,000=25 images; exact overlap is not measured. Use one permutation with disjoint slices (see section 17).

#### Cell 6 — original code

```python
def set_seed(seed=SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

def train_model(model, train_loader, val_loader, epochs=2, lr=1e-3):
    model = model.to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad],
        lr=lr, weight_decay=1e-4
    )
    history = []
    start = time.time()

    for epoch in range(epochs):
        model.train()
        running_loss, correct, total = 0.0, 0, 0
        for x, y in train_loader:
            x, y = x.to(DEVICE), y.to(DEVICE)
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * x.size(0)
            correct += (logits.argmax(1) == y).sum().item()
            total += y.size(0)

        val_metrics = evaluate(model, val_loader)
        history.append({
            "epoch": epoch + 1,
            "train_loss": running_loss / total,
            "train_accuracy": correct / total,
            "val_accuracy": val_metrics["accuracy"],
            "val_f1_macro": val_metrics["f1_macro"]
        })
        print(f"Epoch {epoch+1}/{epochs} | "
              f"loss={running_loss/total:.4f} | "
              f"train_acc={correct/total:.3f} | "
              f"val_acc={val_metrics['accuracy']:.3f}")

    elapsed = time.time() - start
    return model, pd.DataFrame(history), elapsed

@torch.no_grad()
def predict_all(model, loader):
    model.eval()
    ys, preds = [], []
    for x, y in loader:
        logits = model(x.to(DEVICE))
        preds.extend(logits.argmax(1).cpu().numpy())
        ys.extend(y.numpy())
    return np.array(ys), np.array(preds)

def evaluate(model, loader, label=""):
    y_true, y_pred = predict_all(model, loader)
    result = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision_macro": precision_score(y_true, y_pred, average="macro", zero_division=0),
        "recall_macro": recall_score(y_true, y_pred, average="macro", zero_division=0),
        "f1_macro": f1_score(y_true, y_pred, average="macro", zero_division=0)
    }
    if label:
        print(label, result)
    return result

def count_parameters(model):
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return {"total_parameters": total, "trainable_parameters": trainable,
            "trainable_percent": 100 * trainable / total}
```

train_model moves model to DEVICE, constructs cross-entropy and AdamW over only trainable parameters, using weight decay 1e-4. Each batch clears old gradients, computes logits, calculates loss, backpropagates and updates parameters. Accumulate sample-weighted loss rather than averaging unequal batch means. Validation is run every epoch. No checkpoint selection or validation-driven early stopping is implemented; elapsed time includes validation. predict_all uses eval mode and no_grad, argmax over ten logits, and collects CPU arrays. evaluate returns accuracy and macro precision, recall and F1, not micro metrics. count_parameters uses numel, counting scalar parameters rather than layers; buffers such as BatchNorm running statistics are not included.

#### Cell 8 — original code

```python
def make_pretrained_resnet():
    weights = ResNet18_Weights.DEFAULT
    model = models.resnet18(weights=weights)
    model.fc = nn.Linear(model.fc.in_features, len(classes))
    return model

# Save an initial set of weights so each experiment starts from the same pretrained backbone.
base_model = make_pretrained_resnet()
initial_state = copy.deepcopy(base_model.state_dict())
print(count_parameters(base_model))
```

ResNet18_Weights.DEFAULT loads pretrained ImageNet weights. The old 512→1000 head is replaced with a new randomly initialized 512→10 linear layer. A deep copy of state_dict captures both parameters and buffers, allowing methods A/B/full to begin from identical state. Standard model total is 11,181,642 parameters after replacement.

#### Cell 10 — original code

```python
feature_model = make_pretrained_resnet()
feature_model.load_state_dict(initial_state)

for name, param in feature_model.named_parameters():
    param.requires_grad = name.startswith("fc.")

print("Feature extraction parameter counts:", count_parameters(feature_model))

feature_model, feature_history, feature_time = train_model(
    feature_model, train_loader, val_loader, epochs=2, lr=1e-3
)
feature_test = evaluate(feature_model, test_loader, "Feature extraction test metrics")
```

Only names beginning with fc. retain requires_grad=True; all backbone weights are frozen. The head has 512×10 weights plus 10 biases = 5,130 trainable parameters (~0.0459%). Two epochs at 0.001. Caveat: model.train() still updates BatchNorm running buffers; the fixed-representation claim needs qualification. The lecture reported roughly 69% accuracy but this file contains no saved metrics.

#### Cell 13 — original code

```python
partial_model = make_pretrained_resnet()
partial_model.load_state_dict(initial_state)

for param in partial_model.parameters():
    param.requires_grad = False

for name, param in partial_model.named_parameters():
    if name.startswith("layer4.") or name.startswith("fc."):
        param.requires_grad = True

print("Partial fine-tuning parameter counts:", count_parameters(partial_model))

partial_model, partial_history, partial_time = train_model(
    partial_model, train_loader, val_loader, epochs=2, lr=1e-4
)
partial_test = evaluate(partial_model, test_loader, "Partial fine-tuning test metrics")
```

First freeze every parameter, then unfreeze names starting with layer4. OR fc. In standard TorchVision ResNet-18, layer4 is the fourth and final residual stage (two BasicBlocks), not every layer after the fourth convolution. Its 8,393,728 parameters plus 5,130 head parameters give 8,398,858 trainable parameters. Verify using count_parameters when running. Two epochs at 0.0001. Earlier frozen BatchNorm buffers can still change.

#### Cell 15 — original code

```python
full_model = make_pretrained_resnet()
full_model.load_state_dict(initial_state)

for param in full_model.parameters():
    param.requires_grad = True

print("Full fine-tuning parameter counts:", count_parameters(full_model))

# This experiment is more computationally expensive; reduce epochs or subset size if needed.
full_model, full_history, full_time = train_model(
    full_model, train_loader, val_loader, epochs=2, lr=1e-5
)
full_test = evaluate(full_model, test_loader, "Full fine-tuning test metrics")
```

All parameters are trainable, including pretrained layers; this is full fine-tuning, not training from scratch. Two epochs at 0.00001. The professor reported runtime interruptions; results must not be assumed. Because previous model objects stay live, GPU memory may accumulate across experiments.

#### Cell 17 — original code

```python
class LoRALinear(nn.Module):
    def __init__(self, base_layer: nn.Linear, rank=4, alpha=8):
        super().__init__()
        self.base = base_layer
        for p in self.base.parameters():
            p.requires_grad = False

        in_features = base_layer.in_features
        out_features = base_layer.out_features
        self.rank = rank
        self.scale = alpha / rank

        # Low-rank factors: A maps input -> rank; B maps rank -> output.
        self.lora_A = nn.Parameter(torch.randn(rank, in_features) * 0.01)
        self.lora_B = nn.Parameter(torch.zeros(out_features, rank))

    def forward(self, x):
        base_output = self.base(x)
        low_rank_update = (x @ self.lora_A.T) @ self.lora_B.T
        return base_output + self.scale * low_rank_update

class ResNetWithLoRA(nn.Module):
    def __init__(self, resnet, rank=4, alpha=8):
        super().__init__()
        self.backbone = resnet
        # Freeze all backbone parameters first.
        for p in self.backbone.parameters():
            p.requires_grad = False

        # Replace the classifier with a frozen base linear layer plus LoRA update.
        original_fc = self.backbone.fc
        self.backbone.fc = LoRALinear(original_fc, rank=rank, alpha=alpha)

    def forward(self, x):
        return self.backbone(x)

lora_backbone = make_pretrained_resnet()
lora_backbone.load_state_dict(initial_state)

# Initialize a fresh classifier for CIFAR-10, then freeze its base weights.
lora_backbone.fc = nn.Linear(lora_backbone.fc.in_features, len(classes))
lora_model = ResNetWithLoRA(lora_backbone, rank=4, alpha=8)

print("LoRA parameter counts:", count_parameters(lora_model))
lora_model, lora_history, lora_time = train_model(
    lora_model, train_loader, val_loader, epochs=2, lr=1e-3
)
lora_test = evaluate(lora_model, test_loader, "LoRA test metrics")
```

The original classifier is frozen (including bias); rank=4 and alpha=8 imply scale=2. A has shape [4,512], B [10,4]. For input [BATCH,512], x @ A.T gives [BATCH,4], then @ B.T gives [BATCH,10]. Add scaled update to base logits. A starts small random and B starts zero so the initial update is zero; initially B can learn while A's gradient is zero until B changes. Trainable factors = 4×512 + 10×4 = 2,088; total = 11,181,642 + 2,088 = 11,183,730. The code explicitly replaces the head again after loading initial_state, so LoRA does NOT share the same starting head as experiment A/B/full; its base head is randomly initialized, not an already trained classifier. This is a demonstration of low-rank adaptation of a small head, not representative of LLM-wide LoRA.

#### Cell 20 — original code

```python
class DarkenedDataset(Dataset):
    def __init__(self, base_dataset, factor=0.45):
        self.base_dataset = base_dataset
        self.factor = factor

    def __len__(self):
        return len(self.base_dataset)

    def __getitem__(self, idx):
        x, y = self.base_dataset[idx]
        # Inputs are normalized, so denormalize, darken, then normalize again.
        mean = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
        std = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)
        x_raw = (x * std + mean).clamp(0, 1)
        x_dark = (x_raw * self.factor).clamp(0, 1)
        x_norm = (x_dark - mean) / std
        return x_norm, y

shifted_test_ds = DarkenedDataset(test_ds, factor=0.45)
shifted_test_loader = DataLoader(shifted_test_ds, batch_size=BATCH_SIZE, shuffle=False)

print("Clean-domain performance:")
clean_metrics = evaluate(feature_model, test_loader)
print("Shifted-domain performance:")
shifted_metrics = evaluate(feature_model, shifted_test_loader)
```

DarkenedDataset wraps a dataset and preserves its labels. It reverses normalization, multiplies raw brightness by 0.45, clips to [0,1] and normalizes again. This is important: multiplying already normalized tensors would not represent the same physical darkening. Example red channel raw 0.8 becomes 0.36, normalized to (0.36−0.485)/0.229≈−0.546. Clean and shifted tests use the same underlying images. Evaluate feature_model on both. The code prints headings but does not print clean_metrics or shifted_metrics because evaluate is called without a label; explicitly display both dictionaries.

#### Cell 23 — original code

```python
# Create a small labeled target adaptation set from the shifted test images.
# In a real evaluation, keep a separate untouched target test set.
N_TARGET_ADAPT = min(200, len(shifted_test_ds))
target_adapt_indices = list(range(N_TARGET_ADAPT))
target_adapt_ds = Subset(shifted_test_ds, target_adapt_indices)
target_adapt_loader = DataLoader(target_adapt_ds, batch_size=BATCH_SIZE, shuffle=True)

# Use a separate target evaluation subset not used in adaptation.
target_eval_indices = list(range(N_TARGET_ADAPT, len(shifted_test_ds)))
target_eval_ds = Subset(shifted_test_ds, target_eval_indices)
target_eval_loader = DataLoader(target_eval_ds, batch_size=BATCH_SIZE, shuffle=False)

adapted_model = copy.deepcopy(feature_model)
# Keep the backbone frozen and update the classifier on labeled target examples.
for name, param in adapted_model.named_parameters():
    param.requires_grad = name.startswith("fc.")

print("Before target adaptation:")
before_adapt = evaluate(adapted_model, target_eval_loader)

adapted_model, adapt_history, adapt_time = train_model(
    adapted_model, target_adapt_loader, target_eval_loader, epochs=2, lr=5e-4
)

print("After target adaptation:")
after_adapt = evaluate(adapted_model, target_eval_loader)
```

The first 200 shifted test images become labeled target adaptation samples, and the remaining 800 become the target evaluation subset. Start from a deep copy of the trained feature model, train the head only for two epochs at 0.0005. This is supervised adaptation because labels are used. It evaluates the same 800 before/after, but also uses those 800 for per-epoch validation; they are not a pristine final test if used for decisions. The adaptation set also came from the earlier source test pool. For rigorous assessment use separate source train/val/test and target adapt/val/test by image identity. The headings alone do not display before_adapt or after_adapt dictionaries; display them explicitly.

#### Cell 26 — original code

```python
results = pd.DataFrame([
    {"method": "Feature extraction", **feature_test, "train_seconds": feature_time,
     "trainable_parameters": count_parameters(feature_model)["trainable_parameters"]},
    {"method": "Partial fine-tuning", **partial_test, "train_seconds": partial_time,
     "trainable_parameters": count_parameters(partial_model)["trainable_parameters"]},
    {"method": "Full fine-tuning", **full_test, "train_seconds": full_time,
     "trainable_parameters": count_parameters(full_model)["trainable_parameters"]},
    {"method": "LoRA on classifier", **lora_test, "train_seconds": lora_time,
     "trainable_parameters": count_parameters(lora_model)["trainable_parameters"]},
])
results
```

A DataFrame combines feature, partial, full and LoRA test metrics, elapsed seconds and trainable counts. All four runs must finish before this cell works. A skipped run leaves an undefined variable. Compare metrics using the same evaluation samples, but remember initialization and split caveats.

#### Cell 27 — original code

```python
ax = results.set_index("method")["accuracy"].plot(kind="bar", rot=20)
ax.set_ylabel("Test accuracy")
ax.set_title("Accuracy comparison (same test subset)")
plt.tight_layout()
plt.show()

ax = results.set_index("method")["trainable_parameters"].plot(kind="bar", rot=20)
ax.set_ylabel("Trainable parameter count")
ax.set_title("Trainable parameters by adaptation strategy")
plt.tight_layout()
plt.show()
```

Two bar charts compare accuracy and trainable counts; neither gives a guaranteed ranking of methods. Training cost should additionally include memory, hardware and elapsed time. Parameter efficiency does not imply proportional inference savings.

#### Cell 29 — original code

```python
y_true, y_pred = predict_all(feature_model, test_loader)
print(classification_report(y_true, y_pred, target_names=classes, zero_division=0))

cm = confusion_matrix(y_true, y_pred)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=classes)
fig, ax = plt.subplots(figsize=(9, 9))
disp.plot(ax=ax, xticks_rotation=45, colorbar=False)
plt.title("Feature extraction: test confusion matrix")
plt.tight_layout()
plt.show()
```

The classification report describes each class; confusion matrix rows are actual classes and columns predicted classes. In small subsets classes could be missing; explicitly pass labels=range(len(classes)) to both metric functions for consistent dimensions. The notebook generates a 9×9-inch plot, not a nine-class matrix.

### Discussion questions (original notebook) — worked answers

1. **Why might feature extraction outperform full fine-tuning with very little target data?** Frozen features encode reusable patterns and reduce degrees of freedom; full tuning may memorize scarce examples or destroy useful representations. Compare disjoint validation results, not training accuracy.
2. **What evidence justifies unfreezing additional layers?** Persistent validation underperformance with head-only tuning, adequate labeled samples, domain-specific errors, and controlled trials demonstrating improvement within latency/memory budgets.
3. **Why does LoRA reduce trainable parameters, and what does it not reduce?** A rank-r update needs r(m+n) rather than mn trainable weights. The frozen matrix still participates in inference, and activations and other layers still consume resources.
4. **Why is a clean test score insufficient at another factory?** Lighting, cameras and product distributions change. Test on independently collected target samples and report defect recall by factory.
5. **Supervised versus unsupervised domain adaptation?** Supervised uses target labels; unsupervised uses unlabeled target observations and labeled source data, e.g. alignment or pseudo-labels. Semi-supervised combines some target labels with unlabeled target data.
6. **Which metric when missing a defect costs more than inspecting a good product?** Defect recall and false-negative cost, subject to false-positive inspection capacity. Example: 90 of 100 defects detected gives 90% recall; 10 missed defects remain even if overall accuracy is high.
7. **Leakage-free evaluation over time?** Split by time and entity/group before preprocessing or adaptation; train on past, select using later validation, retain future test untouched. Avoid duplicate identities across splits, monitor delayed labels and drift.
8. **Fine-tuning or RAG for frequently changing internal documents?** RAG retrieves updated documents at inference without retraining for every factual change; tuning can improve response behavior or task skill. Apply access controls and evaluate retrieval quality and grounded answers. The professor did not teach RAG implementation in this lecture.

## 17. Engineering corrections [Supplement; not changes to instructor notebook]

### A. Disjoint training and validation

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["One permutation of original training pool"] --> B["First 2,500 indices: train"]
 A --> C["Next 500 indices: validation"]
 B --> D["Verify empty intersection"]
 C --> D
 E["Separate official test pool"] --> F["Untouched final test"]
```


Replace independent permutations with a single permutation:
```python
indices = torch.randperm(len(train_aug), generator=torch.Generator().manual_seed(SEED)).tolist()
train_indices = indices[:N_TRAIN]
val_indices = indices[N_TRAIN:N_TRAIN + N_VAL]
assert not set(train_indices) & set(val_indices)
```
Rebuild the datasets and loaders. Keep the two transforms separate, but use disjoint underlying indices. Test remains from official test split.

### B. Truly fixed BatchNorm behavior

After model.train() in each epoch, selectively call eval() on frozen BatchNorm modules. In partial tuning allow layer4 BatchNorm to train. For head-only and classifier LoRA, all backbone BatchNorm modules should be in eval mode. This changes running buffers, not the requires_grad flags. Verify before/after state_dict for frozen weights AND buffers.

```python
for module in model.modules():
    if isinstance(module, nn.BatchNorm2d):
        if all(not p.requires_grad for p in module.parameters()):
            module.eval()
```

### C. Comparable initialization and valid evaluation

**Visual walkthrough [Supplement]**

```mermaid
flowchart TD
 A["Same initial weights and controlled splits"] --> B["Train candidate on adaptation training"]
 B --> C["Tune on separate validation"]
 C --> D["Lock candidate and settings"]
 D --> E["Evaluate on untouched target test"]
 E --> F["Report metrics and resource costs"]
```


Do not recreate lora_backbone.fc after loading initial_state if the intended comparison is matched initial classifier. Reset seeds before each run and use seeded DataLoader generators for reproducibility. For target adaptation allocate disjoint target training, validation and final test pools from the start. Avoid selecting models on final target test. If clean and dark versions of the same image occur, group by original image identity. Compare before/after on exactly the same untouched target test set. Display metric dictionaries explicitly and record actual hardware, elapsed time, versions and peak memory.

### D. Evidence and coverage

The original notebook is included unchanged; fixes are suggested here, not silently applied. All 12 notebook sections and all code cells have been covered. No notebook output is saved and no end-to-end training was run for this review. Session 10 transcript is now integrated; a completed output export is optional if actual lecture metrics are needed.


Prerequisite update: [Session 10 — Representation Learning](SESSION-10-Representation-Learning.md) now covers the preceding lecture in depth, including convolution and pooling dry runs, ViT, NLP and projection layers.
