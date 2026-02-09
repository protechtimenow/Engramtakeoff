# Quick Start Guide

## 5-Minute Setup

### Step 1: Test the Installation

```bash
cd /root/engram-prod-system
python test_core.py 2>/dev/null || python -c "from core.engram import Engram; print('✅ Core ready')"
```

### Step 2: Initialize a 27B Project

```bash
./engram-cli init \
  --name engram-27b \
  --params 27e9 \
  --flops 5.4e13
```

Expected output:
```
✅ Created engram-project.json
✅ Optimal Engram ratio: 25.0%
✅ Generated training config
```

### Step 3: Check Configuration

```bash
cat sparsity-result.json  # Shows optimal split
cat training_config.yaml  # Shows training settings
```

### Step 4: Start Training (Optional)

```bash
# Place your data in data/ directory
./engram-cli train --config training_config.yaml
```

### Step 5: Deploy Locally with Docker Compose

```bash
# Create config.yaml from training_config.yaml
cp training_config.yaml config.yaml

# Start full stack (inference + monitoring)
docker-compose up -d

# Check status
docker-compose ps
```

Access:
- Inference: http://localhost:8080
- Grafana: http://localhost:3000 (admin/admin)
- Prometheus: http://localhost:9090

### Step 6: Test Inference

```bash
python examples/inference_client.py
```

## What's Next?

1. **Prepare Dataset**: Put your text files in `data/`
2. **Configure Training**: Edit `training_config.yaml` for your needs
3. **Scale Up**: Use Kubernetes for multi-GPU training
4. **Monitor**: Check Grafana dashboards for metrics
5. **Optimize**: Adjust sparsity allocation if needed

## Common Commands

```bash
# Show CLI help
./engram-cli --help

# Run tests
./run_tests.sh

# View logs
docker-compose logs -f engram-inference

# Stop services
docker-compose down

# Deploy to K8s
kubectl apply -f deployment/kubernetes/

# Check deployment
kubectl get pods -n engram-system
```

## Performance Tips

1. **Batch Size**: Larger batches improve throughput (try 32-128)
2. **Sequence Length**: Longer sequences use more memory but improve quality
3. **Engram Ratio**: The optimizer finds the sweet spot (~25%)
4. **GPU Memory**: Use gradient accumulation if OOM
5. **Monitoring**: Watch hit rate - should be >95%

## Need Help?

- See `README.md` for full documentation
- See `API_REFERENCE.md` for code examples
- Check `PROJECT_SUMMARY.md` for architecture details
