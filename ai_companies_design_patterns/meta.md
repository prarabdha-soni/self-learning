# Meta System Design Patterns

## Company Overview
- **Founded**: 2004 (Facebook) → Meta (2021)
- **Focus**: Open Source Models, Recommendation Systems, Infrastructure
- **Key Products**: Llama, LLaMA-2, PyTorch, AI Infrastructure

## Architecture Highlights

### 1. Llama Architecture (Open Source)

**Design Philosophy**: High-quality models accessible to all

**Key Components**:
```
Input Sequence
  ↓
[Token Embedding] - Vocabulary size ~32K
  ↓
[RoPE Position Embeddings] - Rotary embeddings
  ↓
[Transformer Blocks] - With improvements
  - Parallel Attention + FFN (pre-normalization)
  - Grouped Query Attention (GQA)
  - SwiGLU activation instead of ReLU
  ↓
[RMSNorm] - Layer normalization variant
  ↓
[Output Layer]
```

**Efficiency Improvements**:
- Grouped Query Attention: Reduces KV cache size
- Flash Attention: 3-4x faster attention
- Rope: Better extrapolation to longer sequences

### 2. LLaMA-2 Training at Scale

**Training Infrastructure**:
```
Hardware: Meta's custom GPU clusters
- 16x H100 GPUs per node
- Optimized collective communication

Data Pipeline:
- 2 trillion tokens (up from 1.4T in LLaMA1)
- Mixed sources: Code, Books, Web, Academic
- Deduplication + Quality filtering

Parallelism Strategy:
- Data parallelism: Distribute batches across GPUs
- Tensor parallelism: Distribute model across GPUs
- Pipeline parallelism: Different layers on different GPUs
```

**Process**:
```
1. Pre-training (Causal LM)
   - Next token prediction
   - Optimization: AdamW with weight decay

2. Instruction Tuning
   - SFT (Supervised Fine-Tuning)
   - High-quality instruction-response pairs

3. RLHF Alignment
   - Reward model training
   - PPO optimization
   - Human preference data
```

### 3. Recommendation Systems (Meta's Original Focus)

**Two-Stage Ranking Architecture**:

```
User Query
  ↓
[Retrieval Stage]
- Sparse retrieval (LSH, ANN)
- Candidate generation (100-1000 items)
  ↓
[Ranking Stage]
- Dense features from embeddings
- Neural network scoring
- Re-ranking (top 10-50)
  ↓
Personalized Feed
```

**Embedding Systems**:
- Sparse embeddings: Language/keyword based
- Dense embeddings: Learned representations
- Cross-modal embeddings: Text-image alignment

### 4. PyTorch Framework Design

**Philosophy**: Research-friendly, production-ready

**Key Patterns**:
```
1. Dynamic Computation Graphs
   - Define networks on-the-fly
   - Better debugging than static graphs

2. Eager Execution
   - Immediate result evaluation
   - Easier to understand behavior

3. Distributed Training
   - torch.distributed.launch
   - DistributedDataParallel
   - Easy multi-GPU/multi-node

4. Production Deployment
   - TorchScript for C++ deployment
   - ONNX export for interoperability
```

### 5. Large-Scale Training Infrastructure

**Challenges & Solutions**:

```
Challenge: Communication overhead
Solution: Gradient compression + overlapping computation

Challenge: GPU memory limitations
Solution: 
- Gradient checkpointing
- Mixed precision training (fp16/fp32)
- Activation recomputation

Challenge: Stragglers in distributed training
Solution:
- Asynchronous gradient updates
- Backup GPU allocation
- Adaptive timeout management
```

### 6. Inference Optimization at Scale

**System Design**:
```
Request → Load Balancer
       ↓
[Inference Clusters]
- Model sharded across GPUs
- Batching queue (dynamic batching)
- Cache management
       ↓
Response
```

**Optimization Techniques**:
- Kernel fusion: Combine operations
- Graph optimization: Remove redundant ops
- Attention caching: Pre-compute and reuse
- Batch optimization: Group requests by size

### 7. Open Source Strategy

**Impact**: Llama released openly (after initial closed period)

**Business Model**:
```
1. Release models (Llama, LLaMA-2)
2. Gain community adoption
3. Build ecosystem
4. Offer enterprise support
5. Integration with Meta platforms
```

**Community Tools**:
- Hugging Face integration
- Ollama support
- LangChain bindings
- Fine-tuning templates

## Key Innovations

1. **Llama Models** - High-quality open source (2023)
2. **Grouped Query Attention** - Efficient inference
3. **PyTorch** - Dominant ML framework
4. **Flash Attention** - Faster attention (collaboration with Tri Dao)
5. **Recommendation Ranking** - Two-stage pipeline

## Scaling Insights

**Model Sizes** (Llama-2):
- 7B: Mobile/embedded devices
- 13B: Consumer laptops
- 70B: Enterprise GPU servers

**Throughput Targets**:
```
7B model on single A100:
- Prefill: 1000+ tokens/second
- Generation: 50-100 tokens/second
```

## Lessons Learned

1. **Open source accelerates adoption**: Community-driven development
2. **Efficient attention matters**: GQA, Flash Attention are game-changers
3. **Framework design impacts users**: PyTorch's dynamic graphs won
4. **Scaling laws are predictable**: Use to plan capacity
5. **Recommendation systems transfer**: Lessons apply to ranking LLM outputs

## Public Resources

- [Llama 2 Paper](https://arxiv.org/abs/2307.09288)
- [PyTorch Documentation](https://pytorch.org/docs)
- [Llama GitHub](https://github.com/facebookresearch/llama)
- [Meta AI Research](https://ai.meta.com)

## Engineering Takeaways

- **Pattern**: Two-stage ranking (retrieval + ranking)
- **Principle**: Open source builds moat through community
- **Strategy**: Infrastructure investment (custom GPUs, frameworks)
- **Tool**: PyTorch ecosystem for productivity
